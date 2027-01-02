"""Offline checks for swarm accounting and read-only msgboard access."""

from decimal import Decimal
import json
from pathlib import Path
import runpy
import sys
import tempfile
import unittest
from unittest.mock import MagicMock, patch

SCRIPTS = Path(__file__).resolve().parents[1] / "skills/swarm/scripts"
summarize = runpy.run_path(str(SCRIPTS / "costs.py"))["summarize"]


class Costs(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def session(self, name, marker, *messages):
        path = self.root / f"{name}.jsonl"
        entries = [{"type": "session", "id": name},
                   {"message": {"role": "user", "content": [{"type": "text", "text": marker}]}}]
        entries.extend({"message": m} for m in messages)
        path.write_text("".join(json.dumps(e) + "\n" for e in entries))
        return path

    def response(self, gid, cost, confirmed=True):
        return dict(role="assistant", provider="openrouter", responseId=gid,
                    usage=dict(totalTokens=10, cost=dict(total=cost, totalFromProvider=confirmed)))

    def search(self, name, **receipt):
        path = self.root / f"{name}.json"
        path.write_text(json.dumps(receipt))
        return path

    def test_deduplicates_sessions_and_search_across_formats(self):
        pi = self.session("pi", "job", self.response("a", 0.00001), self.response("b", 0.003))
        copy = self.root / "copy.jsonl"
        copy.write_text(pi.read_text())
        search = self.search("raw", id="b", usage=dict(
            total_tokens=10, cost=0.003, cost_details=dict(upstream_inference_cost=0.002),
            server_tool_use_details=dict(web_search_requests=1)))
        flat = self.search("flat", id="b", cost=0.003, searches=1)
        r = summarize([pi, copy, flat, search], run="job", workers=1, searches=1)
        self.assertEqual(r["issues"], [])
        self.assertEqual(r["known_provider_usd"], Decimal("0.00301"))
        self.assertEqual(r["worker_usd"], Decimal("0.00001"))
        self.assertEqual(r["search_fee_estimate_usd"], Decimal("0.001"))
        self.assertEqual((r["known_tokens"], r["web_search_requests"]), (20, 1))

    def test_first_brief_only_and_missing_charges_are_not_zero(self):
        other = self.session("other", "unrelated", dict(role="user", content="job"),
                             self.response("x", 100))
        pi = self.session("pi", "job", self.response("a", 0.04, False),
                          self.response(None, 0), dict(self.response("c", 99), provider="other"))
        missing = self.root / "lost.json"
        r = summarize([other, pi, missing], run="job", workers=2, searches=1)
        self.assertIsNone(r["known_provider_usd"])
        self.assertEqual(r["unconfirmed_estimate_usd"], Decimal("0.04"))
        self.assertEqual(r["generations"], 1)
        for issue in ("worker sessions", "search receipts", "missing generation ID",
                      "provider costs", "unreadable"):
            self.assertIn(issue, str(r["issues"]))

    def test_failed_search_can_still_be_billed_and_incomplete(self):
        flat = self.search("partial", id="b", cost=0.001, searches=1, ok=False)
        pi = self.session("pi", "job", self.response("a", 0))
        r = summarize([flat, pi])
        self.assertEqual(r["worker_usd"], 0)
        self.assertEqual(r["known_provider_usd"], Decimal("0.001"))
        self.assertIsNone(r["search_fee_estimate_usd"])
        self.assertIn("fee breakdown", str(r["issues"]))
        self.assertIn("token counts", str(r["issues"]))

    def test_conflicting_receipts_and_bad_inputs(self):
        a = self.search("a", id="b", cost=0.002)
        b = self.search("b", id="b", cost=0.003)
        with self.assertRaisesRegex(ValueError, "conflicting cost"):
            summarize([a, b])
        with self.assertRaisesRegex(ValueError, "marker"):
            summarize([a], run="")
        a.write_text('{"private": "do not echo"')
        r = summarize([a, self.search("invalid", id="x", cost=True)])
        self.assertIsNone(r["known_provider_usd"])
        self.assertNotIn("do not echo", str(r))
        self.assertIn("invalid cost", str(r["issues"]))


class Board(unittest.TestCase):
    run_name = "run-0123456789ab"

    def setUp(self):
        with patch.dict(sys.modules, {"httpx": MagicMock(), "msgboard.client": MagicMock()}):
            board = runpy.run_path(str(SCRIPTS / "board.py"))
        self.updates, self.status = board["updates"], board["status"]
        lead = MagicMock()
        self.op = lead.return_value.__enter__.return_value
        self.updates.__globals__["lead"] = lead
        self.op.channel_id.return_value = 42

    def test_resume_uses_sequence_across_pages_even_with_gaps(self):
        self.op.read.side_effect = [
            dict(messages=[dict(seq=3, id=30)], next_cursor=3, has_more=True),
            dict(messages=[dict(seq=7, id=55)], next_cursor=7, has_more=False),
            dict(messages=[], next_cursor=7, has_more=False),
        ]
        page = self.updates(self.run_name, after=2)
        self.assertEqual([m["id"] for m in page["messages"]], [30, 55])
        self.assertEqual(page["next_cursor"], 7)
        self.assertEqual(self.updates(self.run_name, 7), dict(messages=[], next_cursor=7))
        self.assertEqual([c.kwargs["after"] for c in self.op.read.call_args_list], [2, 3, 7])
        self.op.mark_read.assert_not_called()

    def test_only_count_real_peer_replies_and_include_retired_guests(self):
        def guest(i):
            return dict(id=i, external_id=f"{self.run_name}-w{i:02d}", role="guest", disabled=True)

        def post(mid, slot, step, parent=None):
            return dict(id=mid, sender=guest(slot), request_id=f"{guest(slot)['external_id']}:{step}",
                        reply_to=parent)

        self.op.members.return_value = [guest(i) for i in range(1, 5)]
        posts = [post(100, 5, "finding"), post(102, 1, "finding"), post(103, 1, "review", 102),
                 post(104, 2, "review", 102), post(105, 3, "review", 104), post(106, 4, "review")]
        self.op.read.return_value = dict(messages=posts, has_more=False)
        self.assertEqual(self.status(self.run_name),
                         dict(workers=[1, 2, 3, 4], findings={1: 102}, reviews={2: 1}))

    def test_reject_invalid_channel_and_cursor_before_connecting(self):
        with self.assertRaises(ValueError):
            self.status("some-other-channel")
        with self.assertRaises(ValueError):
            self.updates(self.run_name, after=-1)
        self.op.channel_id.assert_not_called()

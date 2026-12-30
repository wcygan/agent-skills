import json
import runpy
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

SCRIPT = Path(__file__).resolve().parents[1] / "skills/experiment/scripts/compare.py"
compare = runpy.run_path(str(SCRIPT))["compare"]


class EvalTests(unittest.TestCase):
    def test_tied_totals_still_identify_the_regression(self):
        failed = {"passed": False, "seconds": 60, "interventions": 1}
        passed = {"passed": True, "seconds": 10, "interventions": 0}
        result = compare({
            "trials": 2,
            "tasks": {
                "retry": [
                    {"baseline": failed, "candidate": passed},
                    {"baseline": passed, "candidate": passed},
                ],
                "cancel": [
                    {"baseline": failed, "candidate": failed},
                    {"baseline": passed, "candidate": failed},
                ],
            },
        })
        self.assertEqual(result["pairs"], 4)
        self.assertEqual(result["passed"], {"baseline": 2, "candidate": 2})
        outcomes = result["trials_by_outcome"]
        self.assertEqual(outcomes["retry"]["improved"], [1])
        self.assertEqual(outcomes["retry"]["both_passed"], [2])
        self.assertEqual(outcomes["cancel"]["both_failed"], [1])
        self.assertEqual(outcomes["cancel"]["regressed"], [2])
        means = result["mean_per_attempt"]
        self.assertEqual(means["seconds"]["candidate"], 35)
        self.assertEqual(means["interventions"]["baseline"], 0.5)
        self.assertIsNone(means["cost"])

    def test_reject_incomplete_comparisons(self):
        run = {"passed": True}
        pair = {"baseline": run, "candidate": run}
        for data in [
            {"trials": 1, "tasks": {}},
            {"trials": 2, "tasks": {"retry": [pair]}},
            {"trials": 1, "tasks": {"retry": [{"baseline": run}]}},
            {"trials": 1, "tasks": {"retry": [{**pair, "candidate": {**run, "cost": 0}}]}},
        ]:
            with self.subTest(data=data), self.assertRaises(ValueError):
                compare(data)

    def test_reject_invalid_verdicts_and_metrics_even_when_both_sides_match(self):
        for bad in ({"passed": "false"}, {"seconds": False}, {"interventions": 0.5},
                    {"cost": float("nan")}, {"seconds": -1}, {"costt": 1}):
            run = {"passed": True, **bad}
            pair = {"baseline": run, "candidate": run}
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                compare({"trials": 1, "tasks": {"retry": [pair]}})

    def test_cli_example_works_and_duplicate_task_cannot_hide_a_failure(self):
        with TemporaryDirectory() as tmp:
            def run(*args):
                return subprocess.run([sys.executable, SCRIPT, *args], cwd=tmp,
                                      text=True, capture_output=True)

            help_text = run("--help").stdout
            example, _ = json.JSONDecoder().raw_decode(help_text[help_text.index("{"):])
            path = Path(tmp) / "results.json"
            path.write_text(json.dumps(example), encoding="utf-8")
            self.assertEqual(json.loads(run(path).stdout)["passed"], {"baseline": 0, "candidate": 1})
            path.write_text('{"trials":1,"tasks":{"retry":[],"retry":[]}}', encoding="utf-8")
            result = run(path)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("duplicate key", result.stderr)

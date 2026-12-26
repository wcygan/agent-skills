"""Check how client output is read and compared with the catalog."""
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import harnesses  # noqa: E402

LISTING = """<skills_instructions>
### Available skills
- confirm: Find out whether it worked. Use after a timeout. (file: r1/confirm/SKILL.md)
- isolate: (file: r1/isolate/SKILL.md)
- visualize: Use when prose is hard. (file: r1/visualize/SKILL.md)
- visualize:visualize: A bundled plugin. (file: r3/visualize/SKILL.md)
</skills_instructions>"""


class HarnessTests(unittest.TestCase):
    def test_codex_listing_keeps_plugins_apart_and_shows_hidden_descriptions(self):
        output = json.dumps([{"content": [{"text": "hello"}, {"text": LISTING}]}])
        shown = harnesses.parse_codex(output)
        self.assertEqual(shown["visualize"], "Use when prose is hard.")
        self.assertEqual(shown["isolate"], "")
        self.assertEqual(shown["confirm"], "Find out whether it worked. Use after a timeout.")

    def test_claude_context_reports_size_and_personal_skills(self):
        size, names = harnesses.parse_claude(
            "| Skills | 9.9k | 1.0% |\n\n| Skill | Source | Tokens |\n| premortem | User | ~60 |\n| pdf | claude.ai sync | ~60 |\n")
        self.assertEqual((size, names), ("9.9k", ["premortem"]))

    def test_problems_name_missing_hidden_and_shortened_skills(self):
        expected = {"a": "Do A. Use when A.", "b": "Do B. Use when B.", "c": "Do C."}
        self.assertEqual(harnesses.compare(expected, dict(expected)), [])
        missing, stale = harnesses.compare(expected, {"a": "Do A.", "b": ""})
        self.assertIn("1 skills not shown: c", missing)
        self.assertIn("a, b", stale)
        self.assertEqual(harnesses.compare(expected, dict.fromkeys(expected, ""), descriptions=False), [])

    def test_catalog_reads_every_public_skill(self):
        found = harnesses.catalog()
        self.assertEqual(found.keys(), {p.parent.name for p in (harnesses.ROOT / "skills").glob("*/SKILL.md")})
        self.assertTrue(all(found.values()))


if __name__ == "__main__":
    unittest.main()

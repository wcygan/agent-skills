"""The brief skill reads a change into facts, draws its size to one scale, and ships a page that matches its slots."""
import importlib.util
import os
import re
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as tree
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True  # keep __pycache__ out of the distributable skill
SKILL = ROOT / "skills/brief"
SCRIPT = SKILL / "scripts/change_facts.py"
SPEC = importlib.util.spec_from_file_location("change_facts", SCRIPT)
facts = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(facts)

DIFF = """diff --git a/src/upload.py b/src/upload.py
index 1111111..2222222 100644
--- a/src/upload.py
+++ b/src/upload.py
@@ -10,4 +10,5 @@ def send(part):
 context
---- a removed line that starts with dashes
+++ an added line that starts with pluses
+added
 context
 context
@@ -40 +41,2 @@
-old
+new
+newer
diff --git a/tests/test_upload.py b/tests/test_upload.py
new file mode 100644
index 0000000..3333333
--- /dev/null
+++ b/tests/test_upload.py
@@ -0,0 +1,3 @@
+one
+two
+three
\\ No newline at end of file
diff --git a/old name.txt b/docs/new name.txt
similarity index 100%
rename from old name.txt
rename to docs/new name.txt
diff --git a/gone.cfg b/gone.cfg
deleted file mode 100644
index 4444444..0000000
--- a/gone.cfg
+++ /dev/null
@@ -1,2 +0,0 @@
-a
-b
diff --git a/logo.png b/logo.png
index 5555555..6666666 100644
Binary files a/logo.png and b/logo.png differ
diff --git a/src/lib.rs b/src/lib.rs
index 9999999..aaaaaaa 100644
--- a/src/lib.rs
+++ b/src/lib.rs
@@ -5,2 +5,3 @@ impl Parser {
 context
+parse
 context
@@ -90,1 +91,3 @@ mod tests {
 context
+#[test]
+fn parses() {}
diff --git "a/caf\\303\\251.py" "b/caf\\303\\251.py"
index 7777777..8888888 100644
--- "a/caf\\303\\251.py"
+++ "b/caf\\303\\251.py"
@@ -1 +1 @@
-x
+y
"""


def entry(path, added, removed=0):
    return {"path": path, "added": added, "removed": removed, "status": "modified", "hunks": [], "kind": facts.kind_of(path)}


class ParseTests(unittest.TestCase):
    def setUp(self):
        self.files = {found["path"]: found for found in facts.parse_diff(DIFF)}

    def test_every_file_is_found_once_with_its_status(self):
        self.assertEqual({path: found["status"] for path, found in self.files.items()}, {
            "src/upload.py": "modified", "tests/test_upload.py": "added", "docs/new name.txt": "renamed",
            "gone.cfg": "removed", "logo.png": "modified", "src/lib.rs": "modified", "café.py": "modified"})
        self.assertEqual(self.files["docs/new name.txt"]["from"], "old name.txt")
        self.assertTrue(self.files["logo.png"]["binary"])

    def test_lines_inside_a_hunk_are_counted_even_when_they_look_like_headers(self):
        upload = self.files["src/upload.py"]
        self.assertEqual((upload["added"], upload["removed"]), (4, 2))
        self.assertEqual([(hunk["line"], hunk["added"], hunk["removed"]) for hunk in upload["hunks"]], [(11, 2, 1), (41, 2, 1)])
        self.assertEqual(upload["hunks"][0]["at"], "def send(part):")

    def test_added_removed_and_untouched_files_count_their_own_lines(self):
        counts = {path: (found["added"], found["removed"]) for path, found in self.files.items()}
        self.assertEqual(counts["tests/test_upload.py"], (3, 0))
        self.assertEqual(counts["gone.cfg"], (0, 2))
        self.assertEqual(counts["docs/new name.txt"], (0, 0))
        self.assertEqual(counts["logo.png"], (0, 0))

    def test_totals_and_shares_follow_the_files(self):
        size = facts.summarize(list(self.files.values()))
        self.assertEqual((size["added"], size["removed"], size["files"], size["lines"]), (11, 5, 7, 16))
        self.assertEqual({group["kind"]: group["lines"] for group in size["kinds"]}, {"code": 9, "tests": 5, "docs": 0, "config": 2, "assets": 0})
        self.assertEqual(size["claim"], "56% of the 16 changed lines are code")

    def test_a_rust_test_block_inside_a_source_file_counts_as_tests(self):
        library = self.files["src/lib.rs"]
        self.assertEqual((library["kind"], library["added"], library["tests_inside"]), ("code", 3, {"added": 2, "removed": 0}))
        rows = [(row["kind"], row["added"], row["part"]) for row in facts.pieces([library])]
        self.assertEqual(rows, [("tests", 2, " (mod tests)"), ("code", 1, "")])
        self.assertIn("src/lib.rs (mod tests)", facts.size_figure([library], facts.summarize([library])))

    def test_each_file_has_a_short_name_that_no_other_shares(self):
        self.assertEqual(self.files["src/lib.rs"]["short"], "src/lib.rs")
        self.assertEqual(self.files["tests/test_upload.py"]["short"], "test_upload.py")
        self.assertEqual(len({found["short"] for found in self.files.values()}), len(self.files))

    def test_the_numbered_diff_heads_each_line_with_its_anchor(self):
        lines = facts.numbered(DIFF).splitlines()
        self.assertEqual(len(lines), len(DIFF.splitlines()))
        self.assertIn("R10      context", lines)
        self.assertIn("L11     ---- a removed line that starts with dashes", lines)
        self.assertIn("R11     +++ an added line that starts with pluses", lines)
        self.assertIn("R12     +added", lines)
        self.assertIn("L40     -old", lines)
        self.assertIn("R42     +newer", lines)
        self.assertIn("\\ No newline at end of file", lines)
        self.assertIn("--- a/src/upload.py", lines)


class KindTests(unittest.TestCase):
    def test_a_path_names_its_kind(self):
        for path, kind in {
            "src/cache.rs": "code", "crates/uv/tests/build/cache_clean.rs": "tests", "pkg/upload_test.go": "tests",
            "web/src/App.test.tsx": "tests", "tests/fixtures/big.json": "tests", "README.md": "docs", "docs/api/index.html": "docs",
            "pyproject.toml": "config", ".github/workflows/ci.yml": "config", "Dockerfile.dev": "config", "justfile": "config",
            "uv.lock": "generated", "web/package-lock.json": "generated", "src/__snapshots__/a.snap": "generated",
            "vendor/lib/x.go": "generated", "api/user.pb.go": "generated", "site/logo.svg": "assets", "docs/shot.png": "assets",
        }.items():
            with self.subTest(path=path):
                self.assertEqual(facts.kind_of(path), kind)

    def test_one_kind_is_stated_as_all(self):
        self.assertEqual(facts.summarize([entry("a.py", 3), entry("b.py", 1, 1)])["claim"], "All 5 changed lines are code")
        self.assertEqual(facts.summarize([])["claim"], "No lines changed")


class LabelTests(unittest.TestCase):
    def test_a_name_gains_folders_until_it_is_the_only_one(self):
        named = facts.labels(["crates/uv-cache/src/lib.rs", "crates/uv-client/src/lib.rs", "crates/uv/tests/lock.rs", "src/recipe.rs", "src/main.rs"])
        self.assertEqual(named, {"crates/uv-cache/src/lib.rs": "uv-cache/src/lib.rs", "crates/uv-client/src/lib.rs": "uv-client/src/lib.rs",
                                 "crates/uv/tests/lock.rs": "lock.rs", "src/recipe.rs": "recipe.rs", "src/main.rs": "src/main.rs"})

    def test_a_long_name_is_cut_from_the_left(self):
        (label,) = facts.labels(["a/" + "x" * 60 + "/lib.rs"]).values()
        self.assertEqual(len(label), 33)
        self.assertTrue(label.startswith("…") and label.endswith("/lib.rs"))


class FigureTests(unittest.TestCase):
    def draw(self, files):
        text = facts.size_figure(files, facts.summarize(files))
        return text, tree.fromstring(text)

    def test_bars_are_to_one_scale(self):
        text, root = self.draw([entry("src/big.py", 150, 50), entry("src/half.py", 100), entry("tests/test_big.py", 50)])
        bars = sorted(float(rect.get("width")) for rect in root.iter("{http://www.w3.org/2000/svg}rect") if rect.get("height") == "13")
        self.assertEqual(bars, [67.0, 67.0, 134.0, 201.0])  # 268 units stand for the largest file's 200 lines
        self.assertIn("<title>86% of the 350 changed lines are code</title>", text)

    def test_the_figure_keeps_its_look_inside_a_styled_page(self):
        text, root = self.draw([entry("src/a.py", 9), entry("README.md", 1)])
        self.assertNotRegex(text, r'\s(class|id)="')
        self.assertNotIn("<style", text)
        for label in root.iter("{http://www.w3.org/2000/svg}text"):
            self.assertIsNone(label.get("font-size"))

    def test_small_files_fold_into_one_line_for_each_kind(self):
        text, _ = self.draw([entry(f"src/m{index}.py", 40 - index) for index in range(12)] + [entry("docs/a.md", 1)])
        self.assertIn("and 4 smaller files · 122 lines", text)
        self.assertIn("and 1 smaller file · 1 lines", text)
        self.assertEqual(text.count("ui-monospace"), 8)


class TallyTests(unittest.TestCase):
    def test_runs_and_statuses_share_four_counts(self):
        counted = facts.tally([
            {"name": "test", "status": "COMPLETED", "conclusion": "SUCCESS"},
            {"name": "lint", "status": "COMPLETED", "conclusion": "TIMED_OUT"},
            {"name": "docs", "status": "COMPLETED", "conclusion": "SKIPPED"},
            {"name": "build", "status": "IN_PROGRESS", "conclusion": ""},
            {"context": "deploy/preview", "state": "FAILURE"},
            {"context": "license", "state": "SUCCESS"},
        ])
        self.assertEqual(counted, {"passed": 2, "failed": 2, "pending": 1, "skipped": 1, "failing": ["lint (timed out)", "deploy/preview (failure)"],
                                   "skipped_names": ["docs"]})


class CommandTests(unittest.TestCase):
    def test_a_local_range_is_read_and_written(self):
        with tempfile.TemporaryDirectory() as folder:
            repo, out = Path(folder) / "repo", Path(folder) / "out"
            repo.mkdir()
            env = {**os.environ, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_SYSTEM": os.devnull, "GIT_AUTHOR_NAME": "Ada",
                   "GIT_AUTHOR_EMAIL": "ada@example.com", "GIT_COMMITTER_NAME": "Ada", "GIT_COMMITTER_EMAIL": "ada@example.com"}

            def git(*args):
                subprocess.run(["git", *args], cwd=repo, env=env, check=True, capture_output=True)

            git("init", "-b", "main")
            (repo / "app.py").write_text("one\n", encoding="utf-8")
            git("add", "-A")
            git("commit", "-m", "Start")
            git("checkout", "-b", "feature")
            (repo / "app.py").write_text("one\ntwo\n", encoding="utf-8")
            (repo / "test_app.py").write_text("check\n", encoding="utf-8")
            git("add", "-A")
            git("commit", "-m", "Add the second line")
            done = subprocess.run([sys.executable, "-B", str(SCRIPT), "main...feature", "--out", str(out)], cwd=repo, env=env, capture_output=True, text=True)
            self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
            self.assertRegex(done.stdout, r"feature against main at [0-9a-f]{7}  Add the second line")
            self.assertIn("size     +2 −0 in 2 files: 50% of the 2 changed lines are code", done.stdout)
            self.assertIn("checks   none: a local range has no CI record", done.stdout)
            self.assertEqual(sorted(path.name for path in out.iterdir()), ["diff.txt", "facts.json", "size.svg"])
            self.assertIn("R2      +two", (out / "diff.txt").read_text(encoding="utf-8"))
            self.assertRegex(done.stdout, r"base main at [0-9a-f]{7} · head feature at [0-9a-f]{7}")
            tree.parse(out / "size.svg")
            missing = subprocess.run([sys.executable, "-B", str(SCRIPT), "main...nowhere", "--out", str(out)], cwd=repo, env=env, capture_output=True, text=True)
            self.assertEqual(missing.returncode, 2)
            self.assertIn("nothing was read", missing.stdout)


class BriefPageTests(unittest.TestCase):
    PAGE = (SKILL / "assets/pull-request-brief.html").read_text(encoding="utf-8")

    def test_the_example_holds_the_slots_the_reference_names_in_order(self):
        reference = (SKILL / "references/pull-request.md").read_text(encoding="utf-8")
        table = reference.split("| Slot |", 1)[1].split("\n\n", 1)[0]
        named = re.findall(r"^\| ([A-Z][a-z ]+) \|", table, re.M)
        self.assertEqual(named[0], "Header")
        self.assertEqual(named[-1], "Footer")
        self.assertEqual(named[1:4], ["Summary", "Key points", "Figure"])
        self.assertEqual(named[-4:], ["Caveats", "Read next", "Checks", "Footer"])
        labels = re.findall(r'<span class="slot">([^<]+)</span>', self.PAGE)
        self.assertEqual([label for index, label in enumerate(labels) if labels[index - 1:index] != [label]], named[2:-2])
        self.assertEqual([label for label in set(labels) if labels.count(label) > 1], ["Figure"])

    def test_the_example_keeps_its_checks_closed_below_everything_in_view(self):
        checks = self.PAGE.index("<summary>How this brief was checked</summary>")
        self.assertLess(self.PAGE.rindex('<span class="slot">'), checks)
        self.assertLess(checks, self.PAGE.index("<footer>"))
        self.assertNotIn("<details open", self.PAGE)
        for name in ("Caveats", "Read next"):
            start = self.PAGE.index(f'<span class="slot">{name}</span>')
            items = re.findall(r"<li", self.PAGE[start:self.PAGE.index("</section>", start)])
            self.assertTrue(1 <= len(items) <= 3, name)

    def test_the_example_opens_with_a_summary_and_key_points_before_its_figure(self):
        summary = self.PAGE.index('<p class="summary">')
        key = self.PAGE.index('<span class="slot">Key points</span>')
        self.assertLess(self.PAGE.index("<h1>"), summary)
        self.assertLess(summary, key)
        self.assertLess(key, self.PAGE.index("<figure>"))
        text = re.sub(r"<[^>]+>", "", self.PAGE[summary:self.PAGE.index("</p>", summary)])
        self.assertLessEqual(len(text.split()), 50)
        points = re.findall(r"<li", self.PAGE[key:self.PAGE.index("</ul>", key)])
        self.assertTrue(1 <= len(points) <= 3)

    def test_the_skill_links_only_to_what_it_ships(self):
        for source in [SKILL / "SKILL.md", *sorted((SKILL / "references").glob("*.md"))]:
            for link in re.findall(r"\]\(([^)#\s]+)\)", source.read_text(encoding="utf-8")):
                with self.subTest(source=source.name, link=link):
                    target = (source.parent / link).resolve()
                    self.assertTrue(target.is_file() and target.is_relative_to(SKILL))

    def test_only_the_table_of_subjects_ties_the_entrypoint_to_a_subject(self):
        body = (SKILL / "SKILL.md").read_text(encoding="utf-8").split("---", 2)[2]
        subjects = body.split("## Subjects worked out so far", 1)[1].split("\n## ", 1)[0]
        self.assertIn("references/pull-request.md", subjects)
        frame = body.replace(subjects, "")
        for word in ("pull request", "change_facts", "review-changes", "prepare-pull-request", "GitHub", "diff"):
            with self.subTest(word=word):
                self.assertIsNone(re.search(rf"\b{re.escape(word)}\b", frame), f"the entrypoint names {word!r} outside its table of subjects")

    def test_a_worked_subject_keeps_the_frame_and_names_what_it_adds(self):
        frame = (SKILL / "SKILL.md").read_text(encoding="utf-8").split("## The frame", 1)[1].split("\n## ", 1)[0]
        shared = [name for name in re.findall(r"^\| ([A-Z][a-z ]+) \|", frame, re.M) if name != "Slot"]
        reference = (SKILL / "references/pull-request.md").read_text(encoding="utf-8")
        named = re.findall(r"^\| ([A-Z][a-z ]+) \|", reference.split("| Slot |", 1)[1].split("\n\n", 1)[0], re.M)
        self.assertEqual(shared, ["Header", "Summary", "Key points", "Figure", "Caveats", "Read next", "Checks", "Footer"])
        self.assertEqual([name for name in named if name in shared], shared)
        self.assertEqual([name for name in named if name not in shared], ["Surface", "Size"])

    def test_the_writing_skill_it_requires_ships_what_it_names(self):
        writing = ROOT / "skills/write-clearly"
        entry = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        section = entry.split("## Write the words", 1)[1].split("\n## ", 1)[0]
        self.assertIn("Every word on the page follows `write-clearly`", section)
        for named in ("SKILL.md", "references/examples.md", "references/repeated-items.md"):
            with self.subTest(named=named):
                self.assertIn(named, section)
                self.assertTrue((writing / named).is_file())

    def test_each_example_figure_is_a_drawing_and_not_a_table_of_words(self):
        figures = self.PAGE.split('<span class="slot">Figure</span>')[1:]
        self.assertGreaterEqual(len(figures), 2, "the example shows that a brief may draw more than one figure")
        headings = [figure.split("</h2>", 1)[0] for figure in figures]
        self.assertEqual(len(set(headings)), len(headings), "each figure answers its own question")
        for heading, figure in zip(headings, figures):
            with self.subTest(figure=heading):
                drawing = figure[:figure.index("</svg>")]
                words = [w for text in re.findall(r"<text[^>]*>(.*?)</text>", drawing, re.S)
                         for w in re.sub(r"<[^>]+>", " ", text).split() if re.search(r"[A-Za-z]", w)]
                self.assertLessEqual(len(words), 30)
                self.assertGreaterEqual(len(re.findall(r"<(?:rect|path|circle)\b", drawing)), 8)
                self.assertIn("<details>", figure.split("</section>", 1)[0])
                lead = re.search(r'</h2>\s*<p class="lead">(.*?)</p>\s*<figure>', figure, re.S)
                self.assertIsNotNone(lead, "a lead-in sits between the heading and the drawing")
                said = re.sub(r"<[^>]+>", "", lead.group(1))
                self.assertLessEqual(len(said.split()), 35)
                self.assertLessEqual(len(re.findall(r"[.?](?:\s|$)", said)), 2)

    def test_the_author_decides_how_many_figures_to_draw(self):
        entry = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        (row,) = re.findall(r"^\| Figure \|.*$", entry, re.M)
        self.assertIn("You decide how many", row)
        self.assertIn("at least one", row)
        self.assertIn("lead-in", row)
        self.assertIn("\n## Draw the figures\n", entry)
        for reference in sorted((SKILL / "references").glob("*.md")):
            with self.subTest(reference=reference.name):
                text = reference.read_text(encoding="utf-8")
                (row,) = re.findall(r"^\| Figure \|.*$", text, re.M)
                self.assertRegex(row, r"Then a figure for each further thing")
                for anchor in re.findall(r"\]\(\.\./SKILL\.md#([a-z-]+)\)", text):
                    self.assertIn(f"\n## {anchor.replace('-', ' ').capitalize()}\n", entry)

    def test_the_skill_asks_for_a_lead_in_and_a_chart_of_the_numbers(self):
        entry = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        drawing = entry.split("## Draw the figures", 1)[1].split("\n## ", 1)[0]
        self.assertIn("**A lead-in before each drawing.**", drawing)
        self.assertIn("**Chart what the subject measures.**", drawing)
        reading = entry.split("## Brief a new subject", 1)[1].split("\n## ", 1)[0]
        self.assertIn("Keep every number", reading)
        self.assertIn("`p.lead`", entry)
        self.assertIn(".lead{", self.PAGE)
        for reference in sorted((SKILL / "references").glob("*.md")):
            with self.subTest(reference=reference.name):
                text = reference.read_text(encoding="utf-8")
                self.assertIn("lead-in", text)
                self.assertIn("chart", text)

    def test_a_document_brief_keeps_the_frame_and_adds_no_slots(self):
        frame = (SKILL / "SKILL.md").read_text(encoding="utf-8").split("## The frame", 1)[1].split("\n## ", 1)[0]
        shared = [name for name in re.findall(r"^\| ([A-Z][a-z ]+) \|", frame, re.M) if name != "Slot"]
        reference = (SKILL / "references/document.md").read_text(encoding="utf-8")
        named = re.findall(r"^\| ([A-Z][a-z ]+) \|", reference.split("| Slot |", 1)[1].split("\n\n", 1)[0], re.M)
        self.assertEqual(named, shared)
        self.assertIn("#:~:text=", reference)

    def test_the_figure_skill_it_draws_with_stays_free_of_it(self):
        figures = ROOT / "skills/visual-explainer"
        entry = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        for named in ("scripts/check_figure.py", "references/building-svg-figures.md", "references/drawn-figures.md"):
            with self.subTest(named=named):
                self.assertIn(named, entry)
                self.assertTrue((figures / named).is_file())
        self.assertFalse((figures / "assets").exists())
        self.assertNotIn("pull request", (figures / "references/building-svg-figures.md").read_text(encoding="utf-8"))

    def test_the_example_is_one_light_page_that_loads_nothing(self):
        self.assertIn("color-scheme:light", self.PAGE)
        self.assertNotIn("prefers-color-scheme", self.PAGE)
        self.assertNotRegex(self.PAGE, r"<(script|link|img|iframe)\b")
        self.assertNotRegex(self.PAGE, r"@import|url\((?!#)")

    def test_the_example_pastes_the_size_figure_the_script_draws(self):
        figure = facts.size_figure(*self.example())
        self.assertIn(figure.strip(), self.PAGE)

    @staticmethod
    def example():
        files = [entry("storage/upload.py", 62, 14), entry("storage/config.py", 9), entry("storage/errors.py", 6, 2), entry("tests/test_upload.py", 118, 6),
                 entry("tests/conftest.py", 12), entry("docs/uploads.md", 21, 4), entry("CHANGELOG.md", 3)]
        return files, facts.summarize(files)


if __name__ == "__main__":
    unittest.main()

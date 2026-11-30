"""Keep the visual-explainer example figures in step with their lists and their shared look."""

import contextlib
import importlib.util
import io
import re
import shutil
import tempfile
import unittest
from pathlib import Path

from skill_catalog.catalog import IGNORED_DIRECTORIES

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("visuals", ROOT / "tools/visuals.py")
visuals = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(visuals)

SKILL = ROOT / visuals.SKILL
CATEGORY = visuals.categories(ROOT)[0][0]
FIGURE = visuals.figures(ROOT, CATEGORY)[0].relative_to(SKILL).as_posix()
LIST = f"examples/{CATEGORY}/README.md"
NEW = """<svg xmlns="http://www.w3.org/2000/svg" aria-label="Two bars: before 9 s, after 3 s.">
<title>The cache cut the build from 9 to 3 seconds</title>
<g class="drawing" data-box="0 0 400 90">
<rect class="node" x="20" y="20" width="360" height="20" rx="4"/><text class='s' x="20" y="64">before 9 s</text>
<use href='#i-clock' x="330" y="46" width="32" height="32"/>
</g>
</svg>
"""


def swap(old: str, new: str):
    def change(text: str) -> str:
        if old not in text:
            raise AssertionError(f"{old!r} is not in the file this test edits")
        return text.replace(old, new, 1)
    return change


def into_drawing(markup: str):
    return lambda text: text[: text.rfind("</g>")] + markup + "\n" + text[text.rfind("</g>"):]


def add_row(text: str) -> str:
    first = visuals.ROW.search(text)
    return text[: first.start()] + "| what it costs | [what-it-costs](examples/what-it-costs/README.md) |\n" + text[first.start():]


# (file under the skill or under tools/, how to change it, words the finding must hold)
DRIFT = [
    (FIGURE, swap("<title>", "<title>Now "), "out of step with its claim"),
    (FIGURE, swap("<title>", "<title>Now "), "README.md is out of date"),
    (FIGURE, swap("</title>", ".</title>"), "ends in a full stop"),
    (FIGURE, swap(' aria-label="', ' data-label="'), "has no description"),
    (FIGURE, swap('<g class="drawing"', '<g class="sketch"'), "has no drawing group"),
    (FIGURE, swap('<g class="drawing"', '<g opacity="0.9" class="drawing"'), "has a drawing group with other attributes"),
    (FIGURE, swap("</svg>", '<text x="9" y="9">a legend</text>\n</svg>'), "holds markup after the drawing group"),
    (FIGURE, swap('<g class="drawing"', '<g><text x="9" y="9">a note</text></g>\n<g class="drawing"'), "holds markup outside the drawing group"),
    (FIGURE, swap('<g class="drawing"', '<defs>\n<linearGradient id="ramp"/>\n</defs>\n<g class="drawing"'), "defines #ramp outside the drawing group"),
    (FIGURE, into_drawing('<use href="../icons.svg#i-user"/>'), "outside the file"),
    (FIGURE, into_drawing('<rect width="9" height="9" fill="url(other.svg#grad)"/>'), 'refers to "other.svg#grad", outside the file'),
    (FIGURE, into_drawing('<path d="M0 0H9" marker-end="url(#nowhere)"/>'), "refers to #nowhere"),
    (FIGURE, into_drawing('<g id="twice"/><g id="twice"/>'), "defines #twice more than once"),
    (FIGURE, into_drawing("<text class='bb' x='20' y='20'>x</text>"), 'uses class "bb"'),
    (FIGURE, into_drawing('<rect width="9" height="9" fill="#ff0000"/>'), "not in the palette"),
    (FIGURE, into_drawing('<rect width="9" height="9" fill="red"/>'), 'uses the colour "red"'),
    (FIGURE, into_drawing('<rect width="9" height="9" fill="var(--nope,#ff0000)"/>'), "uses the colour #ff0000"),
    (FIGURE, into_drawing('<rect width="9" height="9" style="--box:#ff00ff"/>'), "uses the colour #ff00ff"),
    (FIGURE, into_drawing('<text x="20" y="20" style="font-size:9px">x</text>'), "sets text at 9px"),
    (FIGURE, into_drawing("<script>1</script>"), "holds a script"),
    (FIGURE, into_drawing('<image href="#a"/>'), "holds an image"),
    (FIGURE, into_drawing("<g>"), "not well-formed XML"),
    (FIGURE, lambda text: text.replace("</title>", " café</title>", 1).encode("latin-1"), "is not UTF-8 text"),
    (LIST, swap("- [", "* ["), "README.md is out of date"),
    ("examples/index.html", swap("<h1>", "<h1 >"), "index.html is out of date"),
    (f"examples/{CATEGORY}/SKILL.md", lambda _: "---\nname: nested\n---\n", "does not belong in the skill"),
    ("kit.css", lambda _: "svg{}", "does not belong in the skill"),
    ("examples/what-it-costs/budget.svg", lambda _: NEW, "has no row in the table"),
    ("SKILL.md", add_row, "examples/what-it-costs/ does not exist"),
    ("references/drawn-figures.md", lambda text: text + "\nSee [a figure](../examples/nowhere/gone.svg).\n", "links to ../examples/nowhere/gone.svg, which does not exist"),
    ("tools/visuals/look.svg", swap("svg .s{font-size:13px", "svg .s{font-size:14px"), "out of step with its claim, its box, or the shared look"),
    ("tools/visuals/look.svg", swap("svg .b{font-weight:650}", "svg .b{font-weight:650"), "look.svg holds a style rule that is not complete on one line"),
    ("tools/visuals/look.svg", swap("svg .tg{fill:#17603f}", "svg .tg{fill:#00ff00}"), "look.svg uses the colour #00ff00"),
    ("tools/visuals/look.svg", swap("</symbol>", "", ), "look.svg cannot be read as an SVG file"),
]


class VisualExampleTests(unittest.TestCase):
    def copy(self) -> Path:
        """A scratch repository holding only what the tool reads."""
        scratch = Path(tempfile.mkdtemp(prefix="visual-examples-"))
        self.addCleanup(shutil.rmtree, scratch, True)
        shutil.copytree(SKILL, scratch / visuals.SKILL, ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copytree(ROOT / "tools/visuals", scratch / "tools/visuals")
        return scratch

    def build(self, repo: Path) -> int:
        with contextlib.redirect_stdout(io.StringIO()):
            return visuals.build(repo)

    def add(self, repo: Path, text: str, name: str = "new-figure") -> Path:
        figure = repo / visuals.SKILL / "examples" / CATEGORY / f"{name}.svg"
        figure.write_text(text, encoding="utf-8")
        return figure

    def test_the_library_is_in_step(self) -> None:
        self.assertEqual(visuals.check(ROOT), [])

    def test_every_figure_has_a_list_entry(self) -> None:
        listed = 0
        for name, _ in visuals.categories(ROOT):
            entries = re.findall(r"^- \[([a-z0-9-]+\.svg)\]", (SKILL / "examples" / name / "README.md").read_text(encoding="utf-8"), re.M)
            self.assertEqual(entries, [path.name for path in visuals.figures(ROOT, name)])
            listed += len(entries)
        self.assertEqual(listed, len(list((SKILL / "examples").glob("*/*.svg"))))

    def test_a_second_build_changes_nothing(self) -> None:
        repo = self.copy()
        before = {path: path.read_bytes() for path in repo.rglob("*") if path.is_file()}
        self.assertEqual(self.build(repo), 0)
        self.assertEqual(before, {path: path.read_bytes() for path in repo.rglob("*") if path.is_file()})

    def test_each_kind_of_drift_is_named(self) -> None:
        for target, change, words in DRIFT:
            with self.subTest(target=target, finding=words):
                repo = self.copy()
                path = repo / target if target.startswith("tools/") else repo / visuals.SKILL / target
                path.parent.mkdir(parents=True, exist_ok=True)
                changed = change(path.read_text(encoding="utf-8") if path.exists() else "")
                path.write_bytes(changed if isinstance(changed, bytes) else changed.encode("utf-8"))
                found = visuals.check(repo)
                self.assertTrue(any(words in finding for finding in found), found[:3])

    def test_a_new_figure_needs_only_its_claim_description_and_drawing(self) -> None:
        repo = self.copy()
        figure = self.add(repo, NEW)
        self.assertTrue(any("out of step" in finding for finding in visuals.check(repo)))
        self.assertEqual(self.build(repo), 0)
        self.assertEqual(visuals.check(repo), [])
        text = figure.read_text(encoding="utf-8")
        self.assertIn('<text class="claim"', text)
        self.assertIn('<symbol id="i-clock"', text)  # reached through a single-quoted href
        self.assertIn("svg .s{", text)  # reached through a single-quoted class
        self.assertIn("svg .node{", text)
        self.assertNotIn("svg .halo{", text)
        self.assertIn(f"translate({visuals.EDGE - 14} ", text)  # a narrow drawing starts under its heading
        self.assertIn("new-figure.svg", (figure.parent / "README.md").read_text(encoding="utf-8"))

    def test_build_refuses_to_drop_what_the_author_wrote(self) -> None:
        repo = self.copy()
        text = NEW.replace("</svg>", '<text x="9" y="9">a legend</text>\n</svg>')
        figure = self.add(repo, text)
        self.assertEqual(self.build(repo), 1)
        self.assertEqual(figure.read_text(encoding="utf-8"), text)

    def test_visible_text_is_not_read_as_markup(self) -> None:
        repo = self.copy()
        shown = "see https://example.com/a?b=1 and &lt;script&gt; with fill=red class='zz' font-size:9px"
        self.add(repo, NEW.replace("before 9 s", shown))
        self.assertEqual(self.build(repo), 0)
        self.assertEqual(visuals.check(repo), [])

    def test_a_pasted_box_builds_the_same_twice(self) -> None:
        repo = self.copy()
        self.add(repo, NEW.replace('data-box="0 0 400 90"', 'data-box="13.5 -2.296875 692.453125 251.59375"'))
        self.assertEqual(self.build(repo), 0)
        self.assertEqual(visuals.check(repo), [])

    def test_a_row_without_a_directory_is_reported_not_raised(self) -> None:
        repo = self.copy()
        entry = repo / visuals.SKILL / "SKILL.md"
        entry.write_text(add_row(entry.read_text(encoding="utf-8")), encoding="utf-8")
        self.assertEqual(self.build(repo), 0)
        self.assertTrue(any("does not exist" in finding for finding in visuals.check(repo)))

    def test_a_long_claim_wraps_inside_the_canvas(self) -> None:
        claim = "Waiting for one replica to hold the write means a failover keeps it"
        lines = visuals.wrap(claim, 560 + 8 - 2 * visuals.EDGE)
        self.assertEqual(" ".join(lines), claim)
        self.assertEqual(len(lines), 2)
        self.assertTrue(all(len(line) * visuals.CHAR <= 560 + 8 - 2 * visuals.EDGE for line in lines))

    def test_categories_survive_distribution(self) -> None:
        names = [name for name, _ in visuals.categories(ROOT)]
        self.assertEqual(len(names), len(set(names)))
        self.assertFalse(set(names) & IGNORED_DIRECTORIES)
        self.assertEqual(list(SKILL.rglob("SKILL.md")), [SKILL / "SKILL.md"])
        self.assertFalse([path for path in SKILL.rglob("skills") if path.is_dir()])

    def test_the_entrypoint_points_at_what_ships(self) -> None:
        entrypoint = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        for shipped in ("scripts/check_figure.py", "references/drawn-figures.md", "references/building-svg-figures.md", "examples/index.html"):
            with self.subTest(shipped=shipped):
                self.assertIn(shipped, entrypoint)
                self.assertTrue((SKILL / shipped).is_file())


class ArrowCheckTests(unittest.TestCase):
    """The figure check reports an arrowhead that hides its line, and a line that shows past its arrowhead's tip."""

    def findings(self, ref: str, *paths: str) -> list[str]:
        spec = importlib.util.spec_from_file_location("check_figure", SKILL / "scripts/check_figure.py")
        check = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(check)
        if not check.browser():
            self.skipTest("no Chrome, Chromium, or Edge on this machine")
        head = (f'<marker id="m" viewBox="0 0 10 10" refX="{ref}" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
                '<path d="M0 1.3 10 5 0 8.7z"/></marker>')
        lines = "".join(f'<path d="{d}" fill="none" stroke="#8d95a1" stroke-width="2" stroke-linecap="round" marker-end="url(#m)"/>' for d in paths)
        figure = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 300 120" width="300" height="120"><defs>{head}</defs>{lines}</svg>'
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "arrows.svg"
            path.write_text(figure, encoding="utf-8")
            return [finding for finding in check.inspect(str(path))["findings"] if "arrow" in finding]

    def test_a_short_last_run_is_reported_and_a_long_one_is_not(self) -> None:
        self.assertEqual(self.findings("6", "M20 60H40V20H47", "M20 100H60V80H120"),
                         ["the arrow at 47,20 shows 0 units of line behind its 14-unit head; make its last straight run 23 or more"])

    def test_a_line_that_ends_near_the_tip_is_reported(self) -> None:
        self.assertEqual(self.findings("9", "M20 100H60V80H120"),
                         ["the arrow at 120,80 shows its line past the tip of its head: the line ends 1.4 units behind the tip, "
                          "where the head is narrower than the line; set refX on #m to 7 or less, and end the line that much further from its target"])

if __name__ == "__main__":
    unittest.main()

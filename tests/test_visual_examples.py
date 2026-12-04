"""Keep the example gallery in step with its figures and shared look."""

import contextlib
import importlib.util
import io
import os
import re
import runpy
import sys
from unittest.mock import patch
import shutil
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("visuals", ROOT / "tools/visuals.py")
visuals = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(visuals)

LIBRARY = ROOT / visuals.LIBRARY
CATEGORY = visuals.categories(ROOT)[0][0]
FIGURE = visuals.figures(ROOT, CATEGORY)[0].relative_to(LIBRARY).as_posix()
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


def add_category(text: str) -> str:
    return text + '\nwhat-it-costs = "what it costs"\n'


# (file under the gallery or under tools/, how to change it, words the finding must hold)
DRIFT = [
    (FIGURE, swap("<title>", "<title>Now "), "out of step with its claim"),
    (FIGURE, swap("<title>", "<title>Now "), "index.html is out of date"),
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
    ("examples/index.html", swap("<h1>", "<h1 >"), "index.html is out of date"),
    (f"examples/{CATEGORY}/SKILL.md", lambda _: "---\nname: nested\n---\n", "does not belong in the gallery"),
    ("kit.css", lambda _: "svg{}", "does not belong in the gallery"),
    ("examples/what-it-costs/budget.svg", lambda _: NEW, "is missing from categories.toml"),
    ("categories.toml", add_category, "examples/what-it-costs/ does not exist"),
    ("categories.toml", lambda text: text + text, "categories.toml"),
    ("categories.toml", lambda _: 'invalid = ""', "nonempty caption"),
    ("categories.toml", lambda _: '"../invalid" = "caption"', "hyphenated category name"),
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
        shutil.copytree(LIBRARY, scratch / visuals.LIBRARY, ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copytree(ROOT / "tools/visuals", scratch / "tools/visuals")
        return scratch

    def build(self, repo: Path) -> int:
        with contextlib.redirect_stdout(io.StringIO()):
            return visuals.build(repo)

    def add(self, repo: Path, text: str, name: str = "new-figure") -> Path:
        figure = repo / visuals.LIBRARY / "examples" / CATEGORY / f"{name}.svg"
        figure.write_text(text, encoding="utf-8")
        return figure

    def test_the_library_is_in_step(self) -> None:
        self.assertEqual(visuals.check(ROOT), [])

    def test_every_figure_has_one_gallery_entry(self) -> None:
        examples = LIBRARY / "examples"
        page = (examples / "index.html").read_text(encoding="utf-8")
        cards = re.findall(r'<a href="([^"]+)"><img src="([^"]+)"', page)
        expected = [path.relative_to(examples).as_posix() for path in examples.glob("*/*.svg")]
        self.assertCountEqual(cards, [(name, name) for name in expected])

    def test_a_second_build_changes_nothing(self) -> None:
        repo = self.copy()
        before = {path: path.read_bytes() for path in repo.rglob("*") if path.is_file()}
        self.assertEqual(self.build(repo), 0)
        self.assertEqual(before, {path: path.read_bytes() for path in repo.rglob("*") if path.is_file()})

    def test_each_kind_of_drift_is_named(self) -> None:
        for target, change, words in DRIFT:
            with self.subTest(target=target, finding=words):
                repo = self.copy()
                path = repo / target if target.startswith("tools/") else repo / visuals.LIBRARY / target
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
        page = (figure.parent.parent / "index.html").read_text(encoding="utf-8")
        self.assertIn('new-figure.svg" width="568" height="136"', page)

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

    def test_invalid_later_figure_leaves_the_whole_gallery_untouched(self) -> None:
        for bad in ("<svg>", into_drawing('<rect fill="red"/>')(NEW)):
            with self.subTest(bad=bad):
                repo = self.copy()
                self.add(repo, NEW, "a-first")
                last = visuals.categories(repo)[-1][0]
                path = repo / visuals.LIBRARY / "examples" / last / "z-last.svg"
                path.write_text(bad, encoding="utf-8")
                before = {p: p.read_bytes() for p in repo.rglob("*") if p.is_file()}
                self.assertEqual(self.build(repo), 1)
                self.assertEqual(before, {p: p.read_bytes() for p in repo.rglob("*") if p.is_file()})

    def test_a_category_without_a_directory_is_reported_not_raised(self) -> None:
        repo = self.copy()
        entry = repo / visuals.LIBRARY / "categories.toml"
        entry.write_text(add_category(entry.read_text(encoding="utf-8")), encoding="utf-8")
        self.assertEqual(self.build(repo), 1)
        self.assertTrue(any("does not exist" in finding for finding in visuals.check(repo)))

    def test_a_long_claim_wraps_inside_the_canvas(self) -> None:
        claim = "Waiting for one replica to hold the write means a failover keeps it"
        lines = visuals.wrap(claim, 560 + 8 - 2 * visuals.EDGE)
        self.assertEqual(" ".join(lines), claim)
        self.assertEqual(len(lines), 2)
        self.assertTrue(all(len(line) * visuals.CHAR <= 560 + 8 - 2 * visuals.EDGE for line in lines))

    def test_only_the_entrypoint_is_discoverable(self) -> None:
        self.assertEqual(list(LIBRARY.rglob("SKILL.md")), [LIBRARY / "SKILL.md"])
        self.assertFalse([path for path in LIBRARY.rglob("skills") if path.is_dir()])


class BrowserSelectionTests(unittest.TestCase):
    def test_macos_never_falls_back_to_desktop_apps(self):
        browser = runpy.run_path(str(LIBRARY / "scripts/check_figure.py"))["browser"]
        with tempfile.TemporaryDirectory() as tmp, patch.object(sys, "platform", "darwin"):
            desktop = Path(tmp) / "chromium"
            desktop.touch(mode=0o755)
            with patch.dict(os.environ, {"PLAYWRIGHT_BROWSERS_PATH": tmp, "PATH": tmp}, clear=True):
                self.assertIsNone(browser())
                os.environ["CHROME"] = str(desktop)
                self.assertIsNone(browser())
                shell = Path(tmp) / "chrome-headless-shell"
                shell.touch(mode=0o755)
                os.environ["CHROME"] = str(shell)
                self.assertEqual(browser(), str(shell))


class BrowserTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location("check_figure", LIBRARY / "scripts/check_figure.py")
        cls.check = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.check)
        if not cls.check.browser():
            raise unittest.SkipTest(cls.check.MISSING_BROWSER)

    def test_standalone_preview_scales_to_the_viewport_in_both_lint_and_screenshot(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "wide.svg"
            shot = path.with_suffix(".png")
            figure = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 240" width="960" height="240">'
                      '<text x="850" y="120" font-size="20">right</text></svg>')
            path.write_text(figure, encoding="utf-8")
            result = self.check.inspect(str(path), width=480, shot=shot)
            self.assertEqual(result["findings"], ['text "right" renders at 10px; keep text at 12px or more'])
            narrow = shot.read_bytes()
            shot.unlink()
            path.write_text(figure.replace('width="960" height="240"', 'width="480" height="120"'), encoding="utf-8")
            self.check.inspect(str(path), width=480, shot=shot)
            self.assertEqual(narrow, shot.read_bytes(), "The right edge should match the same drawing sized to fit")

    def test_inline_svg_still_reports_clipping_in_the_authors_layout(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "page.html"
            path.write_text('<body><svg viewBox="0 0 960 240" width="960" height="240"></svg></body>', encoding="utf-8")
            result = self.check.inspect(str(path), width=480)
            self.assertTrue(any("cut off by its container" in message for message in result["findings"]), result)

    def findings(self, ref: str, *paths: str) -> list[str]:
        head = (f'<marker id="m" viewBox="0 0 10 10" refX="{ref}" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
                '<path d="M0 1.3 10 5 0 8.7z"/></marker>')
        lines = "".join(f'<path d="{d}" fill="none" stroke="#8d95a1" stroke-width="2" stroke-linecap="round" marker-end="url(#m)"/>' for d in paths)
        figure = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 300 120" width="300" height="120"><defs>{head}</defs>{lines}</svg>'
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "arrows.svg"
            path.write_text(figure, encoding="utf-8")
            return [finding for finding in self.check.inspect(str(path))["findings"] if "arrow" in finding]

    def test_a_short_last_run_is_reported_and_a_long_one_is_not(self) -> None:
        self.assertEqual(self.findings("6", "M20 60H40V20H47", "M20 100H60V80H120"),
                         ["the arrow at 47,20 shows 0 units of line behind its 14-unit head; make its last straight run 23 or more"])

    def test_a_line_that_ends_near_the_tip_is_reported(self) -> None:
        self.assertEqual(self.findings("9", "M20 100H60V80H120"),
                         ["the arrow at 120,80 shows its line past the tip of its head: the line ends 1.4 units behind the tip, "
                          "where the head is narrower than the line; set refX on #m to 7 or less, and end the line that much further from its target"])

if __name__ == "__main__":
    unittest.main()

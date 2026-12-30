"""Tests for the whitepaper skill templates, tokens, figure style helper, example, and checker."""
from __future__ import annotations

import importlib.util
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = ROOT / "skills/whitepaper"
CHECKER_PATH = SKILL_DIR / "scripts/check_whitepaper.py"
FIGURE_STYLE_PATH = SKILL_DIR / "resources/figure_style.py"
TOKENS_JSON_PATH = SKILL_DIR / "resources/tokens.json"
EXAMPLE_PATH = SKILL_DIR / "examples/quorum-whitepaper.typ"


def _load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(module)
    return module


CHECKER = _load_module("check_whitepaper", CHECKER_PATH)
FIGURE_STYLE = _load_module("figure_style", FIGURE_STYLE_PATH)


class WhitepaperStaticTests(unittest.TestCase):
    def test_example_passes_static_checks(self):
        self.assertEqual(CHECKER.check_static(EXAMPLE_PATH.read_text(encoding="utf-8")), [])

    def test_flags_placeholders_deprecated_apis_and_unpinned_packages(self):
        bad = (
            '#import "@preview/lilaq" as lq\n'
            '#set document(title: "Draft")\n'
            "See Figure @fig-one for details. TODO finish metrics.\n"
            "#locate(loc => counter(page).at(loc))\n"
            "#path((0pt, 0pt), (10pt, 10pt))\n"
            "#table(columns: 2, stroke: 1pt, [A], [B])\n"
        )
        findings = CHECKER.check_static(bad)
        joined = "\n".join(findings)
        self.assertIn("unreplaced placeholder", joined)
        self.assertIn("unpinned @preview", joined)
        self.assertIn("doubled reference supplement", joined)
        self.assertIn("deprecated `locate", joined)
        self.assertIn("deprecated `#path", joined)
        self.assertIn("boxed `table(stroke:", joined)

    def test_flags_rainbow_hardcoded_colors_and_missing_title(self):
        hexes = " ".join(
            f'rgb("{c}")'
            for c in ("#e11d48", "#d97706", "#16a34a", "#0284c7", "#7c3aed", "#db2777", "#ea580c")
        )
        findings = CHECKER.check_static(f"= Heading\n{hexes}\n")
        joined = "\n".join(findings)
        self.assertIn("distinct chromatic hex colors", joined)
        self.assertIn("missing document title", joined)
        frag_findings = CHECKER.check_static("= Fragment\nBody text.\n", allow_fragment=True)
        self.assertEqual(frag_findings, [])

    def test_ignores_comments_and_prose_path_word(self):
        doc = (
            "// TODO: comment should not trigger\n"
            '#set document(title: "Clean")\n'
            "The critical path (fast follower) avoids tail latency.\n"
        )
        self.assertEqual(CHECKER.check_static(doc), [])

    def test_flags_document_wide_compression_but_not_local_text(self):
        head = '#set document(title: "Brief")\n'
        squeezed = head + "#set text(size: 9.4pt)\n#set par(leading: 0.54em, spacing: 0.6em)\n"
        findings = CHECKER.check_static(squeezed)
        self.assertEqual(len(findings), 2)
        self.assertTrue(all("compressed page" in f for f in findings))
        self.assertEqual(CHECKER.check_static(squeezed, allow_compact=True), [])
        local = head + "#set text(size: 11pt)\n#block[\n  #set text(size: 8pt)\n  Note.\n]\n"
        self.assertEqual(CHECKER.check_static(local), [])

    def test_finds_page_gaps_but_ignores_footer_and_last_page(self):
        def page(*bottoms):
            words = "".join(f'<word xMin="1" yMin="1" xMax="2" yMax="{y}">w</word>' for y in bottoms)
            return f'<page width="612.0" height="1000.0">{words}</page>'

        html = page(500, 960) + page(880, 960) + page(200, 960)
        self.assertEqual(CHECKER.find_page_gaps(html), [(1, 42)])

    def test_figure_style_helper_reads_tokens_and_sizes(self):
        tokens = FIGURE_STYLE.load_tokens(TOKENS_JSON_PATH)
        self.assertEqual(FIGURE_STYLE.figure_size(tokens, span="single")[0], 6.1)
        self.assertEqual(FIGURE_STYLE.figure_size(tokens, span="two-col")[0], 3.35)
        self.assertEqual(FIGURE_STYLE.figure_size(tokens, span="full")[0], 7.0)
        rc = FIGURE_STYLE.rc_params(tokens)
        self.assertEqual(rc["svg.fonttype"], "none")
        self.assertEqual(rc["axes.spines.top"], False)
        self.assertEqual(rc["text.color"], tokens["palette"]["ink"])


@unittest.skipUnless(shutil.which("typst"), "No `typst` binary available")
class WhitepaperCompiledTests(unittest.TestCase):
    def test_example_compiles_cleanly_and_builds_contact_sheet(self):
        with TemporaryDirectory() as tmp:
            sheet = Path(tmp) / "sheet.png"
            pdf = Path(tmp) / "quorum.pdf"
            code = CHECKER.main([str(EXAMPLE_PATH), "--sheet", str(sheet), "--pdf", str(pdf), "--max-pages", "3"])
            self.assertEqual(code, 0)
            self.assertTrue(pdf.is_file())
            self.assertTrue(sheet.is_file())
            self.assertGreater(sheet.stat().st_size, 5000)

    def test_all_registers_compile_without_warnings(self):
        typst_bin = shutil.which("typst")
        assert typst_bin
        template_rel = (SKILL_DIR / "resources/whitepaper-template.typ").resolve()
        cases = [
            ("preprint-1col", 'register: "preprint", columns: 1'),
            ("preprint-2col", 'register: "preprint", columns: 2'),
            ("letter", 'register: "letter", to: "Systems Team", from: "A. Patel", subject: "Review"'),
        ]
        for label, opts in cases:
            with self.subTest(register=label), TemporaryDirectory() as tmp:
                doc = Path(tmp) / f"{label}.typ"
                # Copy resources into temp root so relative imports stay inside --root.
                res_dst = Path(tmp) / "resources"
                shutil.copytree(template_rel.parent, res_dst)
                doc.write_text(
                    '#import "resources/whitepaper-template.typ": whitepaper, booktabs, callout\n'
                    f'#show: whitepaper.with(title: "Test {label}", date: "2026", {opts})\n'
                    "= Overview\n"
                    "Sufficient body text to verify clean offline compilation across registers.\n",
                    encoding="utf-8",
                )
                res = CHECKER.check_compiled(doc, root=Path(tmp), typst_bin=typst_bin)
                self.assertEqual(res["findings"], [], res)
                self.assertEqual(res["stats"]["pages"], 1)

    def test_figure_parts_compile_and_reject_bad_input(self):
        typst_bin = shutil.which("typst")
        day = "#let d(m, y: 2027) = datetime(year: y, month: m, day: 1)\n"
        bars = "bar-chart((([Before], 189.4), ([After], 49.2)), highlight: 1, unit: \"ms\", reference: (100, [Target]))"
        spans = "((label: [Today], spans: ((from: d({}), to: d(6), label: [{}], tone: \"warn\"),)),)"
        good = f"timeline(d(1), d(12), {spans.format(2, 'Unclear')}, markers: ((date: d(4), label: [Due]),))"
        cases = [
            (bars, None),
            (good, None),
            ("bar-chart((([Loss], -3),))", "zero or more"),
            ("bar-chart((([Big], 30),), max: 10)", "above every value"),
            (f"timeline(d(3), d(12), {spans.format(2, 'Early')})", "outside start and end"),
            (f"timeline(d(1), d(12), {spans.format(5, 'A label far too long for one month')})", "does not fit"),
        ]
        for call, error in cases:
            with self.subTest(call=call), TemporaryDirectory() as tmp:
                shutil.copytree(SKILL_DIR / "resources", Path(tmp) / "resources")
                doc = Path(tmp) / "parts.typ"
                doc.write_text(
                    '#import "resources/figures.typ": bar-chart, timeline\n#set document(title: "Parts")\n'
                    f"{day}#v(400pt)\n#figure({call}, caption: [Parts.])\n", encoding="utf-8")
                crops = Path(tmp) / "crops"
                res = CHECKER.check_compiled(doc, root=Path(tmp), typst_bin=typst_bin, figures_dir=crops)
                if error is None:
                    self.assertEqual(res["findings"], [], res)
                    # A blank close-up compresses to almost nothing.
                    self.assertGreater(res["crops"][0].stat().st_size, 8000)
                else:
                    self.assertIn(error, "\n".join(res["findings"]))

    @unittest.skipUnless(shutil.which("pdftotext"), "No `pdftotext` binary available")
    def test_flags_prose_drawn_as_a_figure(self):
        typst_bin = shutil.which("typst")
        with TemporaryDirectory() as tmp:
            doc = Path(tmp) / "wordy.typ"
            card = "rect[" + "Several plain words describe this option at length. " * 5 + "]"
            doc.write_text(
                f'#set document(title: "Cards")\n#figure(grid(columns: 2, {card}, {card}), caption: [Options.])\n',
                encoding="utf-8")
            res = CHECKER.check_compiled(doc, root=Path(tmp), typst_bin=typst_bin)
            self.assertIn("figure 1 on page 1 holds 80 words", "\n".join(res["findings"]))
            allowed = CHECKER.check_compiled(doc, root=Path(tmp), typst_bin=typst_bin, allow_wordy_figures=True)
            self.assertEqual(allowed["findings"], [])

    def test_catches_font_warning_uncaptioned_and_unreferenced_figures_and_sparse_tail(self):
        typst_bin = shutil.which("typst")
        assert typst_bin
        with TemporaryDirectory() as tmp:
            doc = Path(tmp) / "broken.typ"
            doc.write_text(
                '#set document(title: "Broken")\n'
                '#set text(font: "Nonexistent Font Family XYZ")\n'
                "= Intro\n"
                "Short intro paragraph on page one.\n"
                "#figure(rect(width: 40pt, height: 20pt)) <fig-orphan>\n"
                "#pagebreak()\n"
                "Two orphan words.\n",
                encoding="utf-8",
            )
            res = CHECKER.check_compiled(doc, root=Path(tmp), typst_bin=typst_bin)
            joined = "\n".join(res["findings"])
            self.assertIn("unknown font family", joined)
            self.assertIn("has no caption", joined)
            self.assertIn("never referenced in prose", joined)
            if shutil.which("pdftotext"):
                self.assertIn("sparse trailing page", joined)
                self.assertIn("page 1 leaves about", joined)


if __name__ == "__main__":
    unittest.main()

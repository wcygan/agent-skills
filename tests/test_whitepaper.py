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

    def test_all_register_and_gallery_examples_pass_static_checks(self):
        register_docs = sorted((SKILL_DIR / "examples/registers").glob("*.typ"))
        gallery_docs = sorted(
            p for p in (SKILL_DIR / "examples/gallery").glob("*.typ")
            if p.name not in {"vol3_figures.typ", "vol4_visuals.typ"}
        )
        self.assertEqual(len(register_docs), 4)
        self.assertEqual(len(gallery_docs), 6)
        for doc_path in [*register_docs, *gallery_docs]:
            with self.subTest(doc=doc_path.relative_to(SKILL_DIR).as_posix()):
                self.assertEqual(CHECKER.check_static(doc_path.read_text(encoding="utf-8")), [])
        for helper_path in (
            SKILL_DIR / "examples/gallery/vol3_figures.typ",
            SKILL_DIR / "examples/gallery/vol4_visuals.typ",
        ):
            with self.subTest(helper=helper_path.name):
                self.assertEqual(
                    CHECKER.check_static(helper_path.read_text(encoding="utf-8"), allow_fragment=True),
                    [],
                )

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

    def test_tokens_json_ramps(self):
        tokens = FIGURE_STYLE.load_tokens(TOKENS_JSON_PATH)
        for key, min_len in (("stacked_ramp", 4), ("sequential_stops", 5), ("diverging_stops", 5)):
            self.assertIn(key, tokens)
            stops = tokens[key]
            self.assertGreaterEqual(len(stops), min_len)
            for hex_color in stops:
                self.assertRegex(hex_color, r"^#[0-9a-fA-F]{6}$")

    def test_figure_style_helper_reads_tokens_and_sizes(self):
        tokens = FIGURE_STYLE.load_tokens(TOKENS_JSON_PATH)
        self.assertEqual(FIGURE_STYLE.figure_size(tokens, span="single")[0], 6.1)
        self.assertEqual(FIGURE_STYLE.figure_size(tokens, span="two-col")[0], 3.35)
        self.assertEqual(FIGURE_STYLE.figure_size(tokens, span="full")[0], 7.0)
        rc = FIGURE_STYLE.rc_params(tokens)
        self.assertEqual(rc["svg.fonttype"], "none")
        self.assertEqual(rc["pdf.fonttype"], 42)
        self.assertEqual(rc["ps.fonttype"], 42)
        self.assertEqual(rc["axes.spines.top"], False)
        self.assertEqual(rc["axes.grid.axis"], "y")
        self.assertEqual(rc["text.color"], tokens["palette"]["ink"])
        self.assertIn("STIXGeneral", rc["font.serif"])
        self.assertEqual(rc["mathtext.fontset"], "stix")
        self.assertEqual(FIGURE_STYLE.rc_params(tokens, math_fontset="cm")["mathtext.fontset"], "cm")
        for helper_name in (
            "label_panels",
            "halo_effect",
            "despine_offset",
            "add_zoom_inset",
            "raincloud",
            "get_cmap",
        ):
            self.assertTrue(callable(getattr(FIGURE_STYLE, helper_name, None)), helper_name)

    @unittest.skipUnless(
        all(importlib.util.find_spec(pkg) is not None for pkg in ("matplotlib", "numpy", "scipy")),
        "matplotlib/numpy/scipy not installed in this environment",
    )
    def test_figure_style_craft_helpers_runtime(self):
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        import numpy as np

        tokens = FIGURE_STYLE.load_tokens(TOKENS_JSON_PATH)
        FIGURE_STYLE.apply_style(tokens)
        self.assertEqual(FIGURE_STYLE.get_cmap(tokens, "sequential").name, "whitepaper_sequential")
        self.assertEqual(FIGURE_STYLE.get_cmap(tokens, "diverging").name, "whitepaper_diverging")
        self.assertEqual(len(FIGURE_STYLE.halo_effect(tokens)), 1)

        rng = np.random.default_rng(7)
        fig, axs = plt.subplots(1, 2, figsize=FIGURE_STYLE.figure_size(tokens, span="single"), layout="constrained")
        x = np.linspace(0, 10, 40)
        axs[0].plot(x, np.sin(x) + 2.0)
        FIGURE_STYLE.despine_offset(axs[0], offset_pt=4.0, trim=True)
        axins, _ = FIGURE_STYLE.add_zoom_inset(axs[0], [0.55, 0.55, 0.4, 0.4], (2.0, 4.0), (1.0, 3.0), tokens=tokens)
        axins.plot(x, np.sin(x) + 2.0)
        res = FIGURE_STYLE.raincloud(
            axs[1],
            [rng.normal(30, 5, 80), rng.normal(50, 8, 80)],
            ["A", "B"],
            tokens,
            slo=(45.0, "45 ms"),
        )
        self.assertEqual(len(res["stats"]), 2)
        FIGURE_STYLE.label_panels(fig, axs, style="paren", tokens=tokens)
        with TemporaryDirectory() as tmp:
            out = Path(tmp) / "smoke.pdf"
            fig.savefig(out)
            self.assertTrue(out.is_file())
            self.assertGreater(out.stat().st_size, 2000)
        plt.close(fig)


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

    def test_tier1_new_and_extended_figures_compile_cleanly_offline(self):
        typst_bin = shutil.which("typst")
        assert typst_bin
        with TemporaryDirectory() as tmp:
            shutil.copytree(SKILL_DIR / "resources", Path(tmp) / "resources")
            doc = Path(tmp) / "tier1-all.typ"
            doc.write_text(
                '#import "resources/whitepaper-template.typ": whitepaper, booktabs\n'
                '#import "resources/tokens.typ": micro-bar, harvey-ball\n'
                '#import "resources/figures.typ": range-plot, stacked-bar, sparkline, heat-cell, slopegraph\n'
                '#import "resources/figures-extended.typ": (\n'
                '  lollipop-chart, tornado-chart, waterfall-chart, forest-plot,\n'
                '  bullet-chart, marimekko-chart, waffle-chart, pipeline-schedule, calendar-heatmap,\n'
                ')\n'
                '#show: whitepaper.with(title: "Tier 1 Offline Smoke", date: "2026")\n'
                "= Core Tier 1 Helpers\n"
                "Reference @fig-range, @fig-stacked, @tab-inline, @fig-slope, @fig-lollipop, @fig-tornado, "
                "@fig-waterfall, @fig-forest, @fig-bullet, @fig-mekko, @fig-waffle, @fig-pipe, and @fig-cal.\n\n"
                '#figure(range-plot((([A], 10, 20, 35), ([B], 12, 28, 60)), highlight: 0, reference: (40, [SLO])), caption: [Range.]) <fig-range>\n'
                '#figure(stacked-bar((([A], (10, 15, 5, 4)), ([B], (18, 22, 10, 6))), ([Q], [W], [C], [F]), highlight: 0), caption: [Stacked.]) <fig-stacked>\n'
                '#figure(kind: table, booktabs(columns: (auto, auto, auto, auto, auto, auto), '
                'header: ([Sys], [Bar], [Trend], [Seq], [Div], [Cap]), '
                'rows: ((([A], micro-bar(72, 100), sparkline((10, 14, 12, 18), ylim: (0, 25)), '
                'heat-cell(0.92, 0.5, 1.0, mode: "sequential"), heat-cell(0.12, -0.25, 0.25, mode: "diverging"), harvey-ball(4)),))), '
                'caption: [Inline.]) <tab-inline>\n'
                '#figure(slopegraph([v1], [v2], ((label: [RPC], left: 100, right: 40, highlight: true), (label: [Meta], left: 20, right: 22)), unit: "ms"), caption: [Slope.]) <fig-slope>\n'
                "= Extended Tier 1 Helpers\n"
                '#figure(lollipop-chart((([A], 78.4), ([B], 52.1)), highlight: 0, reference: (60, [Goal])), caption: [Lollipop.]) <fig-lollipop>\n'
                '#figure(tornado-chart((([Pacing], 24.8), ([Barrier], -12.4))), caption: [Tornado.]) <fig-tornado>\n'
                '#figure(waterfall-chart(((label: [Base], kind: "total", value: 200), (label: [Pace], kind: "delta", value: -90), (label: [Final], kind: "total", value: 110)), reference: (120, [SLO])), caption: [Waterfall.]) <fig-waterfall>\n'
                '#figure(forest-plot(((label: [US], est: -68.4, lo: -78.2, hi: -58.6, weight: 60.0), (label: [EU], est: -74.2, lo: -85.6, hi: -62.8, weight: 40.0)), (label: [Pooled], est: -70.7, lo: -78.0, hi: -63.4)), caption: [Forest.]) <fig-forest>\n'
                '#figure(bullet-chart(((label: [Rate], sub: [kops/s], max: 100, bands: (50, 75, 100), actual: 82, target: 75, display: [78k], target-display: [60k], met: true),)), caption: [Bullet.]) <fig-bullet>\n'
                '#figure(marimekko-chart(((name: "US", share: 60, segments: (70, 20, 10)), (name: "EU", share: 40, segments: (60, 25, 15))), ([Fast], [OK], [Slow])), caption: [Marimekko.]) <fig-mekko>\n'
                '#figure(waffle-chart(((label: [GC], count: 44, note: [pause]), (label: [WAN], count: 27), (label: [Lead], count: 17), (label: [Disk], count: 12))), caption: [Waffle.]) <fig-waffle>\n'
                '#figure(pipeline-schedule(((id: "p", label: [Prop], tone: "accent"), (id: "b", label: [Bubble], tone: "muted")), ((name: "R0", blocks: ((stage: "p", from: 0, to: 40, label: "B0"), (stage: "b", from: 40, to: 60, label: "Gap"))),), 60), caption: [Schedule.]) <fig-pipe>\n'
                '#figure(calendar-heatmap((months: ((week: 0, label: "Jan"), (week: 4, label: "Feb")), levels: ((4, 4, 3, 4, 2, 4, 4, 4), (4, 4, 4, 1, 4, 4, 4, 4), (4, 3, 4, 4, 4, 4, 4, 4), (4, 4, 4, 4, 4, 3, 4, 4), (4, 4, 4, 4, 4, 4, 4, 4), (4, 4, 4, 4, 4, 4, 4, 4), (4, 4, 4, 4, 4, 4, 4, 4)))), caption: [Calendar.]) <fig-cal>\n',
                encoding="utf-8",
            )
            res = CHECKER.check_compiled(
                doc,
                root=Path(tmp),
                typst_bin=typst_bin,
                allow_page_gaps=True,
                allow_sparse_tail=True,
            )
            self.assertEqual(res["findings"], [], res)
            self.assertGreaterEqual(res["stats"]["pages"], 1)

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

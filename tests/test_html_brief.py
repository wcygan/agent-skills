"""Tests for the html-brief skill template, example, and checker."""
from __future__ import annotations

import importlib.util
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = ROOT / "skills/html-brief"
CHECKER_PATH = SKILL_DIR / "scripts/check_html.py"
TEMPLATE_PATH = SKILL_DIR / "resources/page-template.html"
EXAMPLE_PATH = SKILL_DIR / "examples/comparison-brief.html"


def _load_checker():
    spec = importlib.util.spec_from_file_location("check_html", CHECKER_PATH)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(module)
    return module


CHECKER = _load_checker()


class HtmlBriefStaticTests(unittest.TestCase):
    def test_template_and_example_pass_static_checks(self):
        for path in (TEMPLATE_PATH, EXAMPLE_PATH):
            with self.subTest(file=path.name):
                self.assertEqual(CHECKER.check_static(path.read_text(encoding="utf-8")), [])

    def test_flags_dark_media_query_by_default(self):
        doc = "<!doctype html><style>@media (prefers-color-scheme: dark) { body { background: #111; } }</style><h1>Hi</h1>"
        findings = CHECKER.check_static(doc)
        self.assertTrue(any("prefers-color-scheme: dark" in f for f in findings), findings)
        self.assertEqual(CHECKER.check_static(doc, allow_dark=True), [])

    def test_flags_external_cdn_assets(self):
        doc = '<!doctype html><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter"><h1>Hi</h1>'
        findings = CHECKER.check_static(doc)
        self.assertTrue(any("external network asset" in f for f in findings), findings)
        self.assertEqual(CHECKER.check_static(doc, allow_external=True), [])

    def test_flags_closed_primary_details_but_allows_appendix(self):
        bad = "<!doctype html><h1>Hi</h1><details><summary>Findings</summary><p>Hidden</p></details>"
        good_open = "<!doctype html><h1>Hi</h1><details open><summary>Findings</summary><p>Visible</p></details>"
        good_appendix = "<!doctype html><h1>Hi</h1><details data-appendix><summary>Logs</summary><pre>x</pre></details>"
        self.assertTrue(any("closed <details>" in f for f in CHECKER.check_static(bad)))
        self.assertEqual(CHECKER.check_static(good_open), [])
        self.assertEqual(CHECKER.check_static(good_appendix), [])

    def test_flags_rainbow_palette_and_inline_style_sprawl(self):
        colors = " ".join(
            f".c{i}{{color:{c}}}"
            for i, c in enumerate(
                ("#e11d48", "#d97706", "#16a34a", "#0284c7", "#7c3aed", "#db2777", "#ea580c", "#0d9488", "#2563eb")
            )
        )
        spans = "".join(f'<span style="color:red">x</span>' for _ in range(22))
        doc = f"<!doctype html><style>{colors}</style><h1>Hi</h1>{spans}"
        findings = CHECKER.check_static(doc)
        self.assertTrue(any("non-neutral hex colors" in f for f in findings), findings)
        self.assertTrue(any("inline style=" in f for f in findings), findings)

    def test_flags_protruding_arrowhead_marker(self):
        doc = (
            '<!doctype html><h1>Hi</h1><svg viewBox="0 0 100 50"><defs>'
            '<marker id="bad" markerWidth="10" markerHeight="10" refX="1" refY="5"><path d="M0,0 L10,5 L0,10 Z"/></marker>'
            "</defs></svg>"
        )
        findings = CHECKER.check_static(doc)
        self.assertTrue(any("refX=1" in f for f in findings), findings)


@unittest.skipUnless(CHECKER.browser(), "No headless browser available")
class HtmlBriefBrowserTests(unittest.TestCase):
    def test_example_passes_browser_checks_and_builds_contact_sheet(self):
        with TemporaryDirectory() as tmp:
            sheet = Path(tmp) / "sheet.png"
            code = CHECKER.main([str(EXAMPLE_PATH), "--shot", str(sheet)])
            self.assertEqual(code, 0)
            self.assertTrue(sheet.is_file())
            self.assertGreater(sheet.stat().st_size, 5000)

    def test_browser_catches_dark_canvas_overlap_and_low_contrast(self):
        bad_html = """<!doctype html>
        <html lang="en"><head><meta charset="utf-8"><style>
        body { background: #111111; color: #222222; font: 16px sans-serif; }
        </style></head><body>
        <h1>Dark broken brief</h1>
        <p>Unreadable dark-on-dark paragraph.</p>
        <svg viewBox="0 0 300 100" width="300" height="100">
          <text x="20" y="40" font-size="14" fill="#ffffff">Label Alpha</text>
          <text x="24" y="42" font-size="14" fill="#ffffff">Label Beta</text>
        </svg>
        </body></html>"""
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.html"
            path.write_text(bad_html, encoding="utf-8")
            res = CHECKER.inspect_browser(path, width=1280)
            joined = "\n".join(res["findings"])
            self.assertIn("body background is dark", joined)
            self.assertIn("low contrast", joined)
            self.assertIn("overlaps", joined)


if __name__ == "__main__":
    unittest.main()

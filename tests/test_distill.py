"""Verify the distill skill's starter template, worked example, and checker script."""
from __future__ import annotations

import importlib.util
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/distill"
TEMPLATE = SKILL / "resources/article-template.html"
EXAMPLE = SKILL / "examples/exponential-moving-averages.html"
SCRIPT = SKILL / "scripts/check_article.py"

SPEC = importlib.util.spec_from_file_location("check_article", SCRIPT)
checker = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(checker)


class DistillStaticTests(unittest.TestCase):
    def test_template_and_example_pass_static_checks(self) -> None:
        for path in (TEMPLATE, EXAMPLE):
            with self.subTest(file=path.name):
                self.assertEqual(checker.check_static(path.read_text(encoding="utf-8")), [])

    def test_template_and_example_preserve_distill_v2_grid_and_bug_fixes(self) -> None:
        for path in (TEMPLATE, EXAMPLE):
            text = path.read_text(encoding="utf-8")
            with self.subTest(file=path.name):
                # Light-mode editorial paper, zero dark-mode overrides
                self.assertIn("color-scheme: light", text)
                self.assertNotIn("prefers-color-scheme", text)
                # Core Distill v2 chrome tokens
                self.assertIn("hsl(200, 60%, 15%)", text)
                self.assertIn("hsl(180, 5%, 15%)", text)
                # All four Distill v2 responsive grid breakpoints
                for bp in ("min-width: 768px", "min-width: 1000px", "min-width: 1180px"):
                    self.assertIn(bp, text)
                # Upstream template.v2.js bug fixes
                css = re.search(r"<style>(.*?)</style>", text, re.S).group(1)
                self.assertIn("padding-inline: 16px", css)
                self.assertNotRegex(css, r",\s*\{")
                self.assertRegex(css, r"@media print\s*\{[^}]*distill-header")
                self.assertRegex(css, r"@media print\s*\{[^}]*distill-footer")
                self.assertIn("font-style: normal", css)
                # Offline self-containedness (no external scripts/stylesheets/imports)
                self.assertNotRegex(text, r'<script[^>]+src=["\']https?://')
                self.assertNotRegex(text, r'<link[^>]+href=["\']https?://')
                self.assertNotIn("@import", text)

    def test_static_checker_reports_structural_and_grid_mistakes(self) -> None:
        broken = """<!doctype html><html><head>
        <link rel="stylesheet" href="https://example.com/a.css">
        <style>@import url("https://example.com/b.css");</style></head><body>
        <d-title><p>No heading</p></d-title>
        <d-article>
          <d-contents><nav><h3 data-no-toc>Contents</h3></nav></d-contents>
          <p>Unwrapped intro paragraph with <d-cite key="missing_key"></d-cite><d-footnote>Note</d-footnote></p>
          <div>
            <figure class="l-page">Trapped wide figure</figure>
            <aside>Trapped aside</aside>
          </div>
        </d-article>
        <d-appendix></d-appendix>
        </body></html>"""
        findings = "\n".join(checker.check_static(broken))
        for expected in (
            "missing required <d-byline>",
            "<d-title> must contain an <h1>",
            "missing <d-footnote-list>",
            "missing <d-citation-list>",
            "missing <script type=\"application/json\" id=\"d-bibliography\">",
            "unwrapped <p>",
            "nested inside <div>",
            "<aside> is nested inside <div>",
            "external network asset",
            "@import",
        ):
            with self.subTest(expected=expected):
                self.assertIn(expected, findings)

    def test_cli_static_only_and_help(self) -> None:
        help_run = subprocess.run(
            [sys.executable, "-B", str(SCRIPT), "--help"],
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertIn("--static-only", help_run.stdout)
        self.assertIn("--widths", help_run.stdout)

        ok_run = subprocess.run(
            [sys.executable, "-B", str(SCRIPT), str(EXAMPLE), "--static-only"],
            capture_output=True,
            text=True,
        )
        self.assertEqual(ok_run.returncode, 0, ok_run.stdout + ok_run.stderr)
        self.assertIn("0 findings", ok_run.stdout)

    def test_macos_never_falls_back_to_desktop_apps(self) -> None:
        with tempfile.TemporaryDirectory() as tmp, patch.object(sys, "platform", "darwin"):
            desktop = Path(tmp) / "chromium"
            desktop.touch(mode=0o755)
            with patch.dict(os.environ, {"PLAYWRIGHT_BROWSERS_PATH": tmp, "PATH": tmp}, clear=True):
                self.assertIsNone(checker.browser())
                os.environ["CHROME"] = str(desktop)
                self.assertIsNone(checker.browser())
                shell = Path(tmp) / "chrome-headless-shell"
                shell.touch(mode=0o755)
                os.environ["CHROME"] = str(shell)
                self.assertEqual(checker.browser(), str(shell))


class DistillBrowserTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        if not checker.browser():
            raise unittest.SkipTest(checker.MISSING_BROWSER)

    def test_template_and_example_render_cleanly_across_breakpoints(self) -> None:
        for path in (TEMPLATE, EXAMPLE):
            for width, expected_prose in ((1440, 704), (1100, 512), (900, 472), (390, 358)):
                with self.subTest(file=path.name, width=width):
                    result = checker.inspect_browser(path, width=width)
                    self.assertEqual(result["findings"], [], result)
                    self.assertEqual(result["proseWidth"], expected_prose)
                    self.assertTrue(result["popoverChecked"])

    def test_checker_detects_overflow_inside_contained_d_article(self) -> None:
        html_with_overflow = TEMPLATE.read_text(encoding="utf-8").replace(
            "</d-article>",
            '<div style="width:2200px">overflow</div></d-article>',
        )
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "overflow.html"
            target.write_text(html_with_overflow, encoding="utf-8")
            result = checker.inspect_browser(target, width=1440)
            self.assertTrue(
                any("overflows horizontally" in f or "scrolls sideways" in f for f in result["findings"]),
                result,
            )


if __name__ == "__main__":
    unittest.main()

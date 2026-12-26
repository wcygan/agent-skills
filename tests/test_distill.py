"""Verify the distill skill's starter template, worked example, and checker script."""
from __future__ import annotations

import contextlib
import importlib.util
import html
import io
import json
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
                # Upstream template.v2.js bug fixes & cold-test hardening
                css = re.search(r"<style>(.*?)</style>", text, re.S).group(1)
                self.assertIn("padding-inline: 16px", css)
                self.assertNotRegex(css, r",\s*\{")
                self.assertRegex(css, r"@media print\s*\{[^}]*distill-header")
                self.assertRegex(css, r"@media print\s*\{[^}]*distill-footer")
                self.assertIn("font-style: normal", css)
                self.assertIn("min-height: 60px", css)
                self.assertIn("min-height: 70px", css)
                self.assertIn("pinnedByClick", text)
                self.assertIn("appendSafeTocNodes", text)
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

    def _run_browser_probe(self, html_text: str, probe_js: str, *, width: int = 1440) -> dict:
        executable = checker.browser()
        assert executable is not None
        error_hook = '<script>window.__dErrors=[];addEventListener("error",e=>window.__dErrors.push(e.message));</script>'
        probed = html_text.replace("<head>", "<head>" + error_hook, 1)
        tail = (
            '<pre id="__test_probe" style="display:none"></pre>'
            '<script>addEventListener("load",async()=>{'
            'const res=await (async()=>{' + probe_js + '})();'
            'document.getElementById("__test_probe").textContent="@@"+JSON.stringify({errors:window.__dErrors,res})+"@@";'
            '});</script>'
        )
        probed = probed.replace("</body>", tail + "</body>")
        with tempfile.TemporaryDirectory(prefix="distill-test-") as tmp:
            probe_file = Path(tmp) / "probe.html"
            probe_file.write_text(probed, encoding="utf-8")
            cmd = [
                executable,
                "--headless=new",
                "--disable-gpu",
                "--hide-scrollbars",
                "--no-first-run",
                "--user-data-dir=" + str(Path(tmp) / "profile"),
                f"--window-size={width},900",
                "--virtual-time-budget=3000",
                "--dump-dom",
                "file://" + str(probe_file),
            ]
            dom = subprocess.run(cmd, capture_output=True, text=True, timeout=90, check=True).stdout
            match = re.search(r"@@(.*?)@@", dom, re.S)
            self.assertIsNotNone(match, f"probe marker missing from DOM output:\n{dom[:500]}")
            return json.loads(html.unescape(match.group(1)))

    def test_template_and_example_render_cleanly_across_breakpoints(self) -> None:
        for path in (TEMPLATE, EXAMPLE):
            for width, expected_prose in ((1440, 704), (1100, 512), (900, 472), (390, 358)):
                with self.subTest(file=path.name, width=width):
                    result = checker.inspect_browser(path, width=width)
                    self.assertEqual(result["findings"], [], result)
                    self.assertEqual(result["proseWidth"], expected_prose)
                    self.assertTrue(result["popoverChecked"])

    def test_narrow_widths_survive_a_browser_with_a_minimum_window_width(self) -> None:
        # Full Chrome, unlike chrome-headless-shell, does not open a window this narrow.
        with tempfile.TemporaryDirectory() as tmp:
            clamped = Path(tmp) / "clamped-browser"
            clamped.write_text(
                f"#!{sys.executable}\n"
                "import os, re, sys\n"
                "widen = lambda m: f'--window-size={max(500, int(m[1]))},'\n"
                "args = [re.sub(r'^--window-size=(\\d+),', widen, a) for a in sys.argv[1:]]\n"
                f"os.execv({checker.browser()!r}, [{checker.browser()!r}, *args])\n",
                encoding="utf-8",
            )
            clamped.chmod(0o755)
            with patch.object(checker, "browser", return_value=str(clamped)):
                result = checker.inspect_browser(TEMPLATE, width=390)
        self.assertEqual(result["findings"], [], result)
        self.assertEqual(result["proseWidth"], 358)

    def test_ema_step_response_matches_geometric_weights(self) -> None:
        probe_js = r"""
        const svg = document.getElementById("hero-svg");
        const slider = document.getElementById("hero-beta");
        svg.dispatchEvent(new PointerEvent("pointerdown", {clientX: svg.getBoundingClientRect().left}));
        window.dispatchEvent(new PointerEvent("pointerup"));
        const crossings = document.getElementById("hero-crossings");
        const results = [0.98, 0].map(beta => {
          slider.value = beta;
          slider.dispatchEvent(new Event("input"));
          const paths = Array.from(svg.querySelectorAll("path"), path => path.getAttribute("d"));
          return {paths, summary: crossings.textContent};
        });
        document.querySelector('[data-preset="ramp"]').click();
        return {results, ramp: crossings.textContent};
        """
        data = self._run_browser_probe(EXAMPLE.read_text(encoding="utf-8"), probe_js)
        self.assertEqual(data["errors"], [])

        def values(path: str) -> list[float]:
            # The plot maps 0 to y=264 and 2.4 to y=30, rounded to 0.1 SVG units.
            points = [(264 - float(y)) * 2.4 / 234 for y in re.findall(r",([\d.]+)", path)]
            self.assertEqual(len(points), 60)
            return points

        self.assertEqual(data["res"]["ramp"], "")
        for beta, result in zip((0.98, 0), data["res"]["results"], strict=True):
            samples, signal, raw, corrected = map(values, result["paths"])
            self.assertEqual(next(t for t, x in enumerate(signal, 1) if x >= 1.2), 8)
            for t in range(1, 61):
                # Sum observed samples directly, independent of the article's recurrence.
                weights = [(1 - beta) * beta**k for k in range(t)]
                expected = sum(w * samples[t - 1 - k] for k, w in enumerate(weights))
                # Both the input dots and output curves have been rounded.
                self.assertAlmostEqual(raw[t - 1], expected, delta=0.0011)
                self.assertAlmostEqual(corrected[t - 1], expected / sum(weights), delta=0.0011)
            if beta == 0.98:
                self.assertLess(max(raw), 1.2)
                self.assertEqual(next(t for t, x in enumerate(corrected, 1) if x >= 1.2), 13)
                self.assertIn("step 13", result["summary"])
                self.assertIn("through step 60", result["summary"])
            else:
                self.assertEqual(result["summary"].count("step 8"), 2)

    def test_popover_real_click_pinning_on_template_and_example(self) -> None:
        probe_js = r"""
        const wait = (ms) => new Promise((resolve) => setTimeout(resolve, ms));
        const box = document.getElementById("d-hover-box");
        const results = {};
        for (const [label, sel] of [["footnote", ".d-fn-trigger"], ["cite", ".d-cite-trigger"]]) {
          const trigger = document.querySelector(sel);
          // Real mouse click fires mouseenter + focus immediately before click
          trigger.dispatchEvent(new MouseEvent("mouseenter", { bubbles: false }));
          trigger.focus();
          const openAfterHoverFocus = !box.hidden;
          trigger.click();
          const openAfterFirstClick = !box.hidden;
          const expandedAfterFirstClick = trigger.getAttribute("aria-expanded");

          // Leaving and blurring a click-pinned popover must keep it open
          trigger.dispatchEvent(new MouseEvent("mouseleave", { bubbles: false }));
          trigger.blur();
          await wait(500);
          const stillOpenAfterLeaveBlur = !box.hidden;

          // Re-entering and clicking the same pinned trigger closes it
          trigger.dispatchEvent(new MouseEvent("mouseenter", { bubbles: false }));
          trigger.click();
          const closedAfterSecondClick = box.hidden;
          const expandedAfterSecondClick = trigger.getAttribute("aria-expanded");

          // Unpinned hover still auto-hides after mouseleave grace timer
          trigger.dispatchEvent(new MouseEvent("mouseenter", { bubbles: false }));
          const openOnHoverOnly = !box.hidden;
          trigger.dispatchEvent(new MouseEvent("mouseleave", { bubbles: false }));
          await wait(450);
          const closedAfterUnpinnedLeave = box.hidden;

          // Escape and outside click dismiss and unpin
          trigger.click();
          const openBeforeEscape = !box.hidden;
          document.dispatchEvent(new KeyboardEvent("keydown", { key: "Escape", bubbles: true }));
          const closedAfterEscape = box.hidden;

          trigger.click();
          const openBeforeOutside = !box.hidden;
          document.querySelector("d-title").click();
          const closedAfterOutside = box.hidden;

          results[label] = {
            openAfterHoverFocus,
            openAfterFirstClick,
            expandedAfterFirstClick,
            stillOpenAfterLeaveBlur,
            closedAfterSecondClick,
            expandedAfterSecondClick,
            openOnHoverOnly,
            closedAfterUnpinnedLeave,
            openBeforeEscape,
            closedAfterEscape,
            openBeforeOutside,
            closedAfterOutside,
          };
        }
        return results;
        """
        for path in (TEMPLATE, EXAMPLE):
            with self.subTest(file=path.name):
                data = self._run_browser_probe(path.read_text(encoding="utf-8"), probe_js)
                self.assertEqual(data["errors"], [])
                for label in ("footnote", "cite"):
                    state = data["res"][label]
                    self.assertTrue(state["openAfterHoverFocus"], (label, state))
                    self.assertTrue(state["openAfterFirstClick"], (label, state))
                    self.assertEqual(state["expandedAfterFirstClick"], "true", (label, state))
                    self.assertTrue(state["stillOpenAfterLeaveBlur"], (label, state))
                    self.assertTrue(state["closedAfterSecondClick"], (label, state))
                    self.assertEqual(state["expandedAfterSecondClick"], "false", (label, state))
                    self.assertTrue(state["openOnHoverOnly"], (label, state))
                    self.assertTrue(state["closedAfterUnpinnedLeave"], (label, state))
                    self.assertTrue(state["openBeforeEscape"], (label, state))
                    self.assertTrue(state["closedAfterEscape"], (label, state))
                    self.assertTrue(state["openBeforeOutside"], (label, state))
                    self.assertTrue(state["closedAfterOutside"], (label, state))

    def test_checker_detects_mobile_header_vertical_clipping_and_allows_wrapped_min_height(self) -> None:
        many_nav_links = (
            '<nav aria-label="Primary">'
            '<a href="#section-1">Overview</a>'
            '<a href="#section-2">Scaled Attention</a>'
            '<a href="#section-2">Multi-Head</a>'
            '<a href="#section-2">Positional</a>'
            '<a href="#limits">Benchmarks</a>'
            '<a href="#references">References</a>'
            "</nav>"
        )
        base_html = re.sub(
            r'<nav aria-label="Primary">.*?</nav>',
            many_nav_links,
            TEMPLATE.read_text(encoding="utf-8"),
            count=1,
            flags=re.S,
        )
        clipped_visible_html = base_html.replace(
            "min-height: 60px;\n  padding-block: 10px;",
            "height: 60px;",
            1,
        )
        clipped_hidden_html = base_html.replace(
            "min-height: 60px;\n  padding-block: 10px;",
            "height: 60px;\n  overflow: hidden;",
            1,
        )
        with tempfile.TemporaryDirectory() as tmp:
            ok_path = Path(tmp) / "wrapped-ok.html"
            ok_path.write_text(base_html, encoding="utf-8")
            ok_res = checker.inspect_browser(ok_path, width=390)
            self.assertEqual(ok_res["findings"], [], ok_res)

            for variant, html_doc in (
                ("fixed-height-visible", clipped_visible_html),
                ("fixed-height-hidden", clipped_hidden_html),
            ):
                with self.subTest(variant=variant):
                    clipped_path = Path(tmp) / f"{variant}.html"
                    clipped_path.write_text(html_doc, encoding="utf-8")
                    clipped_res = checker.inspect_browser(clipped_path, width=390)
                    self.assertTrue(
                        any(
                            "overflows vertically" in f or "overflows <header> bounds" in f
                            for f in clipped_res["findings"]
                        ),
                        clipped_res,
                    )

    def test_toc_preserves_inline_math_tags_and_strips_unsafe_markup(self) -> None:
        extra_headings = """
        <h2 id="scaled-dk">Why Divide by &radic;d<sub class="evil" id="dup-sub" onclick="window.__tocXss=1">k</sub> and O(n<sup style="color:red">2</sup>)?</h2>
        <h3 id="inline-safe">Using <span class="equation-mimic"><code>&beta;<sub data-x="1">1</sub></code></span>, <em style="color:red">fast</em> <i title="hint">paths</i> <a href="javascript:alert(1)">unwrapped</a><style>.leak{display:none}</style><svg><title>SVG_TITLE_LEAK</title><style>.svg_style_leak{fill:red}</style><text>SVG_TEXT_LEAK</text></svg><d-footnote>Heading note</d-footnote></h3>
        <h3>Auto Slug d<sub>k</sub><svg><title>SVG_SLUG_LEAK</title></svg><d-footnote>Slug note</d-footnote></h3>
        </d-article>
        """
        probe_js = r"""
        const a1 = document.querySelector('d-contents nav a[href="#scaled-dk"]');
        const a2 = document.querySelector('d-contents nav a[href="#inline-safe"]');
        const autoH3 = [...document.querySelectorAll("d-article h3")].at(-1);
        const a3 = autoH3 ? document.querySelector(`d-contents nav a[href="#${autoH3.id}"]`) : null;
        return {
          h2Html: a1 ? a1.innerHTML : null,
          h3Html: a2 ? a2.innerHTML : null,
          h2SubAttrs: a1 && a1.querySelector("sub") ? a1.querySelector("sub").attributes.length : -1,
          h2SupAttrs: a1 && a1.querySelector("sup") ? a1.querySelector("sup").attributes.length : -1,
          h3HasSpan: Boolean(a2 && a2.querySelector("span")),
          h3HasNestedA: Boolean(a2 && a2.querySelector("a")),
          h3HasStyle: Boolean(a2 && a2.querySelector("style")),
          h3HasSvg: Boolean(a2 && a2.querySelector("svg")),
          h3HasButton: Boolean(a2 && a2.querySelector("button")),
          h3AllChildAttrCount: a2 ? [...a2.querySelectorAll("*")].reduce((n, el) => n + el.attributes.length, 0) : -1,
          autoSlugId: autoH3 ? autoH3.id : null,
          autoSlugHtml: a3 ? a3.innerHTML : null,
        };
        """
        for path in (TEMPLATE, EXAMPLE):
            with self.subTest(file=path.name):
                injected = path.read_text(encoding="utf-8").replace("</d-article>", extra_headings, 1)
                data = self._run_browser_probe(injected, probe_js)
                self.assertEqual(data["errors"], [])
                res = data["res"]
                self.assertEqual(res["h2Html"], "Why Divide by √d<sub>k</sub> and O(n<sup>2</sup>)?")
                self.assertEqual(res["h2SubAttrs"], 0)
                self.assertEqual(res["h2SupAttrs"], 0)
                self.assertIn("<code>β<sub>1</sub></code>", res["h3Html"])
                self.assertIn("<em>fast</em>", res["h3Html"])
                self.assertIn("<i>paths</i>", res["h3Html"])
                self.assertIn("unwrapped", res["h3Html"])
                for leaked in (".leak", "SVG_TITLE_LEAK", "svg_style_leak", "SVG_TEXT_LEAK", "Heading note"):
                    self.assertNotIn(leaked, res["h3Html"])
                self.assertFalse(res["h3HasSpan"])
                self.assertFalse(res["h3HasNestedA"])
                self.assertFalse(res["h3HasStyle"])
                self.assertFalse(res["h3HasSvg"])
                self.assertFalse(res["h3HasButton"])
                self.assertEqual(res["h3AllChildAttrCount"], 0)
                self.assertEqual(res["autoSlugId"], "auto-slug-dk")
                self.assertEqual(res["autoSlugHtml"], "Auto Slug d<sub>k</sub>")

    def _run_cli(self, html_doc: str, *flags: str) -> tuple[int, str]:
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "article.html"
            target.write_text(html_doc, encoding="utf-8")
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                status = checker.main([str(target), *flags])
            return status, out.getvalue()

    def test_default_widths_catch_labels_squeezed_at_1100px(self) -> None:
        squeezed_figure = (
            '<figure class="l-body-outset">'
            '<svg viewBox="0 0 900 200" style="width:100%;height:auto" role="img" aria-label="probe">'
            '<text x="20" y="55" style="font-size:13px">a 13px label in a 900-unit viewBox</text>'
            "</svg><figcaption>Probe figure.</figcaption></figure>"
        )
        html_doc = TEMPLATE.read_text(encoding="utf-8").replace(
            '<h2 id="section-1">', squeezed_figure + '<h2 id="section-1">', 1
        )
        self.assertIn(squeezed_figure, html_doc)
        status, out = self._run_cli(html_doc)
        self.assertEqual(status, 1, out)
        self.assertIn("[1100px] SVG label", out)
        self.assertNotIn("[1440px]", out)

    def test_cli_reports_a_hover_card_it_could_not_test(self) -> None:
        renamed = (
            TEMPLATE.read_text(encoding="utf-8")
            .replace("d-fn-trigger", "x-fn-trigger")
            .replace("d-cite-trigger", "x-cite-trigger")
        )
        status, out = self._run_cli(renamed, "--widths", "1440")
        self.assertEqual(status, 1, out)
        self.assertIn("hover card not tested", out)

        status, out = self._run_cli(TEMPLATE.read_text(encoding="utf-8"), "--widths", "1440")
        self.assertEqual(status, 0, out)
        self.assertNotIn("hover card not tested", out)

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

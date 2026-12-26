#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.9"
# dependencies = []
# ///
"""Verify a Distill-style HTML article for structure, links, layout, and legibility.

    uv run --script check_article.py FILE.html [--widths 1440,1100,390] [--shot-dir DIR]
    uv run --script check_article.py FILE.html --static-only
    uv run --script check_article.py FILE.html --hover-shot hover.png

Static checks verify Distill landmarks (<d-title>, <d-byline>, <d-article>,
<d-appendix>), bibliography JSON and <d-cite> key resolution, footnote lists,
CSS Grid direct-child placement (flagging layout classes or <aside> nested in
wrappers, or an unwrapped <p> after <d-contents>), and offline self-containedness
(pass --allow-external when intentionally using CDN assets such as KaTeX).

Browser checks render the file in Playwright's chrome-headless-shell at each
viewport width (default: 1440,1100,390) and verify zero runtime JS errors, zero
sideways scroll, zero header vertical clipping/overflow, desktop prose measure
(~704px), appendix heading width, hydrated footnotes/citations, click-pinned
viewport-clamped hover popovers with normal font style, and SVG clipping or
label overlap.

Does not check: SVG label size below 1000px, any popover beyond the first
trigger, sliders and other controls, or whether a figure teaches its point.

Exit status: 0 clean, 1 findings, 2 missing file or browser. On macOS, only
Playwright's chrome-headless-shell is used. Set CHROME to select its executable.
"""
from __future__ import annotations

import argparse
import html
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import tempfile

LAYOUT_CLASSES = {
    "l-body-outset",
    "l-middle",
    "l-page",
    "l-page-outset",
    "l-screen",
    "l-screen-inset",
    "l-gutter",
}
GRID_PARENTS = {"d-article", "d-title", "d-appendix", "d-footnote-list", "d-citation-list"}
VOID_TAGS = {
    "area", "base", "br", "col", "embed", "hr", "img", "input",
    "link", "meta", "param", "source", "track", "wbr",
}

MISSING_BROWSER = "No headless browser found, so the rendered checks did not run. " + (
    "Set CHROME to Playwright's chrome-headless-shell or install it with "
    "playwright install --only-shell chromium."
    if sys.platform == "darwin"
    else "Set CHROME to a Chrome, Chromium, or Edge executable."
)

PROBE = r"""
const out = [], q = s => JSON.stringify(s.length > 40 ? s.slice(0, 40) + "…" : s);
const px = n => Math.round(n * 10) / 10;
const vw = document.documentElement.clientWidth;
const page = document.documentElement;
for (const err of (window.__dErrors || [])) out.push(`runtime error: ${err}`);
if (page.scrollWidth > page.clientWidth + 1) {
  out.push(`page scrolls sideways at ${vw}px (${page.scrollWidth - page.clientWidth}px too wide)`);
}
for (const band of new Set(document.querySelectorAll("d-title, d-byline, d-article, d-appendix, header, .d-header, distill-header, .d-footer, distill-footer"))) {
  if (band.scrollWidth > band.clientWidth + 1) {
    out.push(`<${band.tagName.toLowerCase()}> overflows horizontally at ${vw}px (${band.scrollWidth - band.clientWidth}px too wide)`);
  }
}
for (const hdr of new Set(document.querySelectorAll("header, .d-header, distill-header"))) {
  const hr = hdr.getBoundingClientRect();
  if (hr.width < 2 || hr.height < 2) continue;
  if (hdr.scrollHeight > hdr.clientHeight + 1) {
    out.push(`<${hdr.tagName.toLowerCase()}> overflows vertically at ${vw}px (${hdr.scrollHeight - hdr.clientHeight}px too tall)`);
  }
  for (const wrap of hdr.querySelectorAll(":scope > *")) {
    if (wrap.scrollHeight > wrap.clientHeight + 1) {
      out.push(`<${hdr.tagName.toLowerCase()}> clips inner content vertically at ${vw}px (${wrap.scrollHeight - wrap.clientHeight}px too tall)`);
      break;
    }
  }
  for (const link of hdr.querySelectorAll("a")) {
    const lr = link.getBoundingClientRect();
    if (lr.width < 1 || lr.height < 1) continue;
    if (lr.bottom > hr.bottom + 1 || lr.top < hr.top - 1 || lr.right > hr.right + 1 || lr.left < hr.left - 1) {
      out.push(`header link ${q(link.textContent.trim())} overflows <${hdr.tagName.toLowerCase()}> bounds at ${vw}px`);
      break;
    }
  }
}
const article = document.querySelector("d-article");
let proseWidth = 0;
if (article) {
  const acs = getComputedStyle(article);
  if (acs.display !== "grid") out.push(`d-article uses display:${acs.display} instead of grid`);
  const sampleP = article.querySelector(":scope > p, :scope > div > p");
  if (sampleP) {
    proseWidth = Math.round(sampleP.getBoundingClientRect().width);
    if (vw >= 1180 && (proseWidth < 580 || proseWidth > 780)) {
      out.push(`desktop prose column is ${proseWidth}px wide (expected ~704px Distill text track)`);
    }
    const pSize = parseFloat(getComputedStyle(sampleP).fontSize);
    if (pSize < 13.5) out.push(`body paragraph renders at ${px(pSize)}px; keep body prose >= 14px`);
  }
}
for (const h3 of document.querySelectorAll("d-appendix h3")) {
  const r = h3.getBoundingClientRect();
  if (r.width > 0 && r.width < 80) {
    out.push(`appendix heading ${q(h3.textContent.trim())} collapsed to ${Math.round(r.width)}px wide`);
  }
}
const footnotes = document.querySelectorAll("d-footnote");
const fnList = document.querySelector("d-footnote-list");
if (footnotes.length > 0) {
  if (!fnList || fnList.hidden) {
    out.push(`article has ${footnotes.length} footnotes but <d-footnote-list> is missing or hidden`);
  } else {
    const items = fnList.querySelectorAll("ol > li").length;
    if (items !== footnotes.length) {
      out.push(`footnote list has ${items} items for ${footnotes.length} inline footnotes`);
    }
  }
}
const cites = document.querySelectorAll("d-cite");
for (const c of cites) {
  if (c.textContent.includes("?")) out.push(`unresolved citation marker ${q(c.textContent.trim())}`);
}
const citeList = document.querySelector("d-citation-list");
if (cites.length > 0 && (!citeList || citeList.hidden || citeList.querySelectorAll("ol > li").length === 0)) {
  out.push("article has <d-cite> markers but <d-citation-list> is missing or empty");
}
const trigger = document.querySelector(".d-cite-trigger, .d-fn-trigger");
const hoverBox = document.getElementById("d-hover-box");
let popoverChecked = false;
if (trigger && hoverBox) {
  trigger.dispatchEvent(new MouseEvent("mouseenter", { bubbles: false }));
  trigger.focus();
  trigger.click();
  if (hoverBox.hidden) {
    out.push("clicking a footnote or citation trigger did not open #d-hover-box");
  } else {
    popoverChecked = true;
    const hr = hoverBox.getBoundingClientRect();
    const hcs = getComputedStyle(hoverBox);
    if (hr.left < -1 || hr.right > vw + 1) {
      out.push(`hover popover overflows viewport horizontally (${Math.round(hr.left)}..${Math.round(hr.right)} vs ${vw}px)`);
    }
    if (hcs.fontStyle !== "normal") {
      out.push(`hover popover inherited font-style:${hcs.fontStyle} instead of normal`);
    }
    trigger.click();
    if (!hoverBox.hidden) {
      out.push("clicking a pinned footnote or citation trigger a second time did not close #d-hover-box");
      document.dispatchEvent(new KeyboardEvent("keydown", { key: "Escape", bubbles: true }));
    }
  }
  trigger.blur();
}
const clips = el => {
  const found = [];
  for (let a = el.parentElement; a; a = a.parentElement) {
    const o = getComputedStyle(a).overflowX;
    if (o === "auto" || o === "scroll") return found;
    if (o !== "visible") found.push(a.getBoundingClientRect());
  }
  found.push({ left: 0, right: vw, top: -1e9, bottom: 1e9 });
  return found;
};
let svgCount = 0;
for (const svg of document.querySelectorAll("svg")) {
  if (svg.closest("defs,symbol,header,.d-header,footer,.d-footer") || svg.parentElement.closest("svg")) continue;
  const S = svg.getBoundingClientRect();
  if (S.width < 2 || S.height < 2) continue;
  svgCount++;
  for (const c of clips(svg)) {
    if (S.right > c.right + 1 || S.left < c.left - 1) {
      out.push(`an SVG figure is clipped by its container (${Math.round(Math.max(S.right - c.right, c.left - S.left))}px hidden)`);
      break;
    }
  }
  const T = [...svg.querySelectorAll("text")].map(t => {
    const r = t.getBoundingClientRect(), b = t.getBBox();
    return { r, s: t.textContent.trim(), size: parseFloat(getComputedStyle(t).fontSize) * (b.height ? r.height / b.height : 1) };
  }).filter(o => o.s && o.r.width > 0);
  for (const o of T) {
    if (vw >= 1000 && o.size < 10.5) {
      out.push(`SVG label ${q(o.s)} renders at ${px(o.size)}px; keep desktop SVG labels >= 11px`);
    }
    if (o.r.left < S.left - 2 || o.r.right > S.right + 2 || o.r.top < S.top - 2 || o.r.bottom > S.bottom + 2) {
      out.push(`SVG label ${q(o.s)} extends outside its figure bounds`);
    }
  }
  for (let i = 0; i < T.length; i++) {
    for (let j = i + 1; j < T.length; j++) {
      const a = T[i].r, b = T[j].r;
      if (Math.min(a.right, b.right) - Math.max(a.left, b.left) > 2 &&
          Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top) > 4) {
        out.push(`SVG label ${q(T[i].s)} overlaps ${q(T[j].s)}`);
      }
    }
  }
}
const height = Math.ceil(page.scrollHeight);
return { findings: [...new Set(out)], viewport: innerWidth, height, proseWidth, svgCount, footnotes: footnotes.length, cites: cites.length, popoverChecked };
"""


class ArticleStructureParser(HTMLParser):
    """Inspect static Distill landmarks, grid direct children, citations, and external links."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.stack: list[tuple[str, set[str]]] = []
        self.tags: set[str] = set()
        self.title_has_h1 = False
        self.footnotes = 0
        self.cite_keys: list[str] = []
        self.bib_chunks: list[str] = []
        self.in_bib = False
        self.in_style = False
        self.style_chunks: list[str] = []
        self.external_refs: list[str] = []
        self.grid_warnings: list[str] = []
        self.article_children: list[str] = []

    def _is_grid_parent(self, tag: str, classes: set[str]) -> bool:
        return tag in GRID_PARENTS or "base-grid" in classes or "subgrid" in classes

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = {k.lower(): (v or "") for k, v in attrs}
        classes = set(attr_map.get("class", "").split())
        self.tags.add(tag)

        parent = self.stack[-1] if self.stack else None
        if parent and parent[0] == "d-article":
            self.article_children.append(tag)

        if tag == "h1" and any(t == "d-title" for t, _ in self.stack):
            self.title_has_h1 = True
        if tag == "d-footnote":
            self.footnotes += 1
        if tag == "d-cite":
            keys = [k.strip() for k in attr_map.get("key", "").split(",") if k.strip()]
            if not keys:
                self.grid_warnings.append("<d-cite> has an empty key attribute")
            self.cite_keys.extend(keys)

        if tag == "script":
            src = attr_map.get("src", "").strip()
            if re.match(r"^https?://", src, re.I):
                self.external_refs.append(f"<script src={src!r}>")
            if attr_map.get("id") == "d-bibliography":
                self.in_bib = True
        elif tag == "link":
            href = attr_map.get("href", "").strip()
            if re.match(r"^https?://", href, re.I):
                self.external_refs.append(f"<link href={href!r}>")
        elif tag in ("img", "iframe"):
            src = attr_map.get("src", "").strip()
            if re.match(r"^https?://", src, re.I):
                self.external_refs.append(f"<{tag} src={src!r}>")
        elif tag == "style":
            self.in_style = True

        # Check direct-child rule for layout classes & <aside> inside <d-article>
        in_article = any(t == "d-article" for t, _ in self.stack)
        if in_article and parent:
            bad_classes = sorted(classes & LAYOUT_CLASSES)
            if bad_classes and not self._is_grid_parent(*parent):
                self.grid_warnings.append(
                    f"<{tag} class=\"{' '.join(bad_classes)}\"> is nested inside <{parent[0]}>; "
                    "layout classes only take effect on direct children of d-article, .base-grid, or .subgrid"
                )
            if tag == "aside" and not self._is_grid_parent(*parent):
                self.grid_warnings.append(
                    f"<aside> is nested inside <{parent[0]}>; place <aside> as a direct child of d-article right after its anchor <p>"
                )

        if tag not in VOID_TAGS:
            self.stack.append((tag, classes))

    def handle_endtag(self, tag: str) -> None:
        if tag == "script" and self.in_bib:
            self.in_bib = False
        if tag == "style" and self.in_style:
            self.in_style = False
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                del self.stack[i:]
                break

    def handle_data(self, data: str) -> None:
        if self.in_bib:
            self.bib_chunks.append(data)
        if self.in_style:
            self.style_chunks.append(data)


def check_static(html_text: str, *, allow_external: bool = False) -> list[str]:
    """Run deterministic structural checks without requiring a browser."""
    parser = ArticleStructureParser()
    parser.feed(html_text)
    findings: list[str] = []

    for required in ("d-title", "d-byline", "d-article", "d-appendix"):
        if required not in parser.tags:
            findings.append(f"missing required <{required}> landmark")
    if "d-title" in parser.tags and not parser.title_has_h1:
        findings.append("<d-title> must contain an <h1> title")

    if parser.footnotes > 0 and "d-footnote-list" not in parser.tags:
        findings.append("article has <d-footnote> elements but is missing <d-footnote-list> in <d-appendix>")

    if parser.cite_keys:
        if "d-citation-list" not in parser.tags:
            findings.append("article has <d-cite> elements but is missing <d-citation-list> in <d-appendix>")
        raw_bib = "".join(parser.bib_chunks).strip()
        if not raw_bib:
            findings.append('article has <d-cite> elements but is missing <script type="application/json" id="d-bibliography">')
        else:
            try:
                bib = json.loads(raw_bib)
            except json.JSONDecodeError as exc:
                findings.append(f"#d-bibliography JSON is invalid: {exc}")
                bib = {}
            if isinstance(bib, dict):
                missing = sorted({k for k in parser.cite_keys if k not in bib})
                if missing:
                    findings.append(f"<d-cite> references keys missing from #d-bibliography: {', '.join(missing)}")
            else:
                findings.append("#d-bibliography must be a JSON object keyed by citation ID")

    # Check row-1 TOC pairing rule
    if "d-contents" in parser.article_children:
        idx = parser.article_children.index("d-contents")
        if idx + 1 < len(parser.article_children) and parser.article_children[idx + 1] == "p":
            findings.append(
                "<d-contents> is followed directly by an unwrapped <p>; wrap opening paragraphs in a <div> so row 1 does not leave a large vertical gap"
            )

    findings.extend(parser.grid_warnings)

    if not allow_external:
        for ref in parser.external_refs:
            findings.append(f"external network asset {ref} (pass --allow-external if intentional)")
        css = "\n".join(parser.style_chunks)
        if re.search(r"@import\b", css, re.I):
            findings.append("stylesheet uses @import (breaks offline self-containedness; pass --allow-external if intentional)")
        if re.search(r"url\(\s*['\"]?https?://", css, re.I):
            findings.append("stylesheet loads an external url() asset (pass --allow-external if intentional)")

    return list(dict.fromkeys(findings))


def browser() -> str | None:
    """Return a headless browser executable or None. On macOS, only Playwright's chrome-headless-shell is permitted."""
    override = os.environ.get("CHROME")
    if sys.platform == "darwin":
        if override:
            executable = shutil.which(override)
            if executable and Path(executable).resolve().name == "chrome-headless-shell":
                return executable
            return None
        cache = Path(os.environ.get("PLAYWRIGHT_BROWSERS_PATH", "~/Library/Caches/ms-playwright")).expanduser()
        arch = "arm64" if platform.machine() == "arm64" else "x64"
        pattern = f"chromium_headless_shell-*/chrome-headless-shell-mac-{arch}/chrome-headless-shell"
        for path in sorted(cache.glob(pattern), reverse=True):
            if path.resolve().name == "chrome-headless-shell" and os.access(path, os.X_OK):
                return str(path)
        return None
    for name in (override, "google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "msedge"):
        if name and (found := shutil.which(name)):
            return found
    return None


def write_frame(frame_file: str, page: str, width: int, height: int) -> str:
    """Write a page that shows another page at an exact viewport size, and return its URL.

    Full Chrome enforces a minimum window width, so --window-size alone cannot
    reach phone widths there. An iframe's viewport is exactly the size requested.
    """
    Path(frame_file).write_text(
        "<!doctype html><style>body{margin:0}iframe{display:block;border:0}</style>"
        '<pre id="__d_probe" style="display:none"></pre>'
        '<script>addEventListener("message",e=>{if(String(e.data).startsWith("@@"))'
        'document.getElementById("__d_probe").textContent=e.data;});</script>'
        f'<iframe width="{width}" height="{height}" src="{html.escape(Path(page).as_uri())}"></iframe>',
        encoding="utf-8",
    )
    return Path(frame_file).as_uri()


def inspect_browser(
    path: str | Path,
    *,
    width: int = 1440,
    shot: str | Path | None = None,
    hover_shot: str | Path | None = None,
) -> dict:
    """Render an HTML article in headless Chromium at the given width and collect findings."""
    source = os.path.abspath(path)
    text = Path(source).read_text(encoding="utf-8")
    error_hook = '<script>window.__dErrors=[];addEventListener("error",e=>window.__dErrors.push(e.message));</script>'
    probed = text.replace("<head>", "<head>" + error_hook, 1) if "<head>" in text else error_hook + text
    tail = (
        '<script>addEventListener("load",()=>{const r=(()=>{' + PROBE + '})();'
        'parent.postMessage("@@"+JSON.stringify(r)+"@@","*");});</script>'
    )
    probed = probed.replace("</body>", tail + "</body>") if "</body>" in probed else probed + tail

    executable = browser()
    if not executable:
        raise RuntimeError(MISSING_BROWSER)

    work = tempfile.mkdtemp(prefix="check-distill-")
    try:
        probe_file = os.path.join(work, "probe.html")
        Path(probe_file).write_text(probed, encoding="utf-8")
        frame_file = os.path.join(work, "frame.html")
        probe_url = write_frame(frame_file, probe_file, width, 900)
        base = [
            executable,
            "--headless=new",
            "--disable-gpu",
            "--hide-scrollbars",
            "--no-first-run",
            "--user-data-dir=" + os.path.join(work, "profile"),
        ]
        found = None
        for _ in range(2):
            dom = subprocess.run(
                base + [f"--window-size={width},900", "--virtual-time-budget=3000", "--dump-dom", probe_url],
                capture_output=True,
                text=True,
                timeout=90,
                check=True,
            ).stdout
            found = re.search(r"@@(.*?)@@", dom, re.S)
            if found:
                break
        if not found:
            return {"findings": [f"article failed to render at {width}px"], "height": 0}
        result = json.loads(html.unescape(found.group(1)))
        if result["viewport"] != width:
            result["findings"].append(f"browser rendered at {result['viewport']}px instead of {width}px, so this width was not checked")

        if shot:
            shot_path = Path(shot).resolve()
            shot_path.parent.mkdir(parents=True, exist_ok=True)
            cap_h = max(900, min(int(result.get("height", 900)), 6000))
            subprocess.run(
                base + [f"--window-size={width},{cap_h}", "--virtual-time-budget=2000", "--screenshot=" + str(shot_path), write_frame(frame_file, source, width, cap_h)],
                capture_output=True,
                timeout=90,
                check=True,
            )

        if hover_shot:
            hover_path = Path(hover_shot).resolve()
            hover_path.parent.mkdir(parents=True, exist_ok=True)
            trigger_js = '<script>addEventListener("load",()=>{const t=document.querySelector(".d-cite-trigger,.d-fn-trigger");if(t)t.click();});</script>'
            hover_html = text.replace("</body>", trigger_js + "</body>") if "</body>" in text else text + trigger_js
            hover_file = os.path.join(work, "hover.html")
            Path(hover_file).write_text(hover_html, encoding="utf-8")
            subprocess.run(
                base + [f"--window-size={width},900", "--virtual-time-budget=2000", "--screenshot=" + str(hover_path), write_frame(frame_file, hover_file, width, 900)],
                capture_output=True,
                timeout=90,
                check=True,
            )

        return result
    finally:
        shutil.rmtree(work, ignore_errors=True)


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("file", help="Path to the HTML article to check")
    parser.add_argument("--widths", default="1440,1100,390", help="Comma-separated viewport widths in px (default: 1440,1100,390)")
    parser.add_argument("--shot-dir", help="Optional directory to write rendered screenshots per width")
    parser.add_argument("--hover-shot", help="Optional PNG path to capture a triggered citation/footnote hover card at the first width")
    parser.add_argument("--allow-external", action="store_true", help="Allow external http(s) scripts, stylesheets, or images")
    parser.add_argument("--static-only", action="store_true", help="Run static HTML/CSS/bibliography checks without launching a browser")
    args = parser.parse_args(argv)

    target = Path(args.file)
    if not target.is_file():
        print(f"no such file: {args.file}", file=sys.stderr)
        return 2

    raw_html = target.read_text(encoding="utf-8")
    all_findings = [f"[static] {msg}" for msg in check_static(raw_html, allow_external=args.allow_external)]

    summaries: list[str] = []
    untested: list[str] = []
    if not args.static_only:
        if not browser():
            print(MISSING_BROWSER, file=sys.stderr)
            return 2
        try:
            widths = [int(w.strip()) for w in args.widths.split(",") if w.strip()]
        except ValueError:
            print(f"invalid --widths value: {args.widths}", file=sys.stderr)
            return 2

        for idx, width in enumerate(widths):
            shot = (Path(args.shot_dir) / f"{target.stem}-{width}px.png") if args.shot_dir else None
            hover = args.hover_shot if (idx == 0 and args.hover_shot) else None
            res = inspect_browser(target, width=width, shot=shot, hover_shot=hover)
            for msg in res.get("findings", []):
                all_findings.append(f"[{width}px] {msg}")
            has_notes = res.get("footnotes", 0) or res.get("cites", 0)
            tried = res.get("popoverChecked") or any("did not open" in msg for msg in res.get("findings", []))
            if has_notes and not tried:
                untested.append(f"{width}px")
            summaries.append(
                f"{width}px: prose {res.get('proseWidth', 0)}px, {res.get('svgCount', 0)} SVGs, "
                f"{res.get('footnotes', 0)} footnotes, {res.get('cites', 0)} cites"
            )

    if untested:
        all_findings.append(
            f"[{', '.join(untested)}] hover card not tested: no .d-fn-trigger or .d-cite-trigger, or no #d-hover-box"
        )

    for finding in all_findings:
        print("FINDING:", finding)

    detail = "; ".join(summaries) if summaries else "static checks only; rendered checks did not run"
    print(f"{len(all_findings)} findings ({detail})")
    return 1 if all_findings else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

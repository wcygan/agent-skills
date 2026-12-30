#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.9"
# dependencies = []
# ///
"""Verify a standalone HTML brief for static hygiene, layout, contrast, and SVG geometry.

    uv run --script check_html.py FILE.html [--widths 1280,390] [--shot /tmp/brief-sheet.png]
    uv run --script check_html.py FILE.html --shot-dir /tmp/shots
    uv run --script check_html.py FILE.html --static-only

Static checks enforce standalone light-theme defaults (no silent
prefers-color-scheme: dark), offline self-containedness (no external CDN
scripts/styles/images unless --allow-external), restrained color count, low
inline-style sprawl, open primary sections (<details> requires open or
data-appendix), an <h1> title, and no placeholder copy.

Browser checks render the file in headless Chromium at each viewport width
(default: 1280,390) inside an exact-width iframe and verify zero runtime JS or
console errors, zero horizontal overflow, light canvas luminance (>= 0.5),
body font size (>= 14px), desktop prose width (<= 780px), zero sticky-header
overlap, WCAG 2.1 text contrast (>= 4.5:1 normal, >= 3.0:1 large), valid images
and non-zero SVG/canvas boxes, and SVG label legibility, overlap, clipping, and
stroke-crossing geometry. With --shot, writes one <=1200x900 PNG contact sheet
combining desktop and mobile viewports for a single visual pass.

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

VOID_TAGS = {
    "area", "base", "br", "col", "embed", "hr", "img", "input",
    "link", "meta", "param", "source", "track", "wbr",
}

MISSING_BROWSER = "No headless browser found, so rendered checks did not run. " + (
    "Set CHROME to Playwright's chrome-headless-shell or install it with "
    "playwright install --only-shell chromium."
    if sys.platform == "darwin"
    else "Set CHROME to a Chrome, Chromium, or Edge executable."
)

PROBE = r"""
const out = [];
const q = s => JSON.stringify(s.length > 42 ? s.slice(0, 42) + "…" : s);
const px = n => Math.round(n * 10) / 10;
const vw = document.documentElement.clientWidth;
const allowDark = __ALLOW_DARK__;

for (const err of (window.__hbErrors || [])) out.push(`runtime error: ${err}`);

// Auto-open appendix <details> only after recording closed state; primary <details> is checked statically.
if (document.documentElement.scrollWidth > document.documentElement.clientWidth + 1) {
  out.push(`page scrolls sideways at ${vw}px (${document.documentElement.scrollWidth - document.documentElement.clientWidth}px too wide)`);
}

function parseColor(str) {
  if (!str || str === "transparent") return [0, 0, 0, 0];
  const m = str.match(/rgba?\(\s*([\d.]+)[,\s]+([\d.]+)[,\s]+([\d.]+)(?:[,/\s]+([\d.]+))?\s*\)/i);
  if (!m) return null;
  return [+m[1], +m[2], +m[3], m[4] === undefined ? 1 : +m[4]];
}
function composite(fg, bg) {
  const a = fg[3] + bg[3] * (1 - fg[3]);
  if (a <= 0) return [255, 255, 255, 1];
  return [
    (fg[0] * fg[3] + bg[0] * bg[3] * (1 - fg[3])) / a,
    (fg[1] * fg[3] + bg[1] * bg[3] * (1 - fg[3])) / a,
    (fg[2] * fg[3] + bg[2] * bg[3] * (1 - fg[3])) / a,
    a,
  ];
}
function relLum(rgb) {
  const ch = rgb.slice(0, 3).map(v => {
    const c = v / 255;
    return c <= 0.03928 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4);
  });
  return 0.2126 * ch[0] + 0.7152 * ch[1] + 0.0722 * ch[2];
}
function contrastRatio(c1, c2) {
  const l1 = relLum(c1), l2 = relLum(c2);
  return (Math.max(l1, l2) + 0.05) / (Math.min(l1, l2) + 0.05);
}
function effectiveBg(el) {
  const chain = [];
  for (let cur = el; cur && cur.nodeType === 1; cur = cur.parentElement) {
    const c = parseColor(getComputedStyle(cur).backgroundColor);
    if (c && c[3] > 0) chain.push(c);
  }
  let bg = [255, 255, 255, 1];
  for (let i = chain.length - 1; i >= 0; i--) bg = composite(chain[i], bg);
  return bg;
}

const bodyBg = effectiveBg(document.body);
const bodyLum = relLum(bodyBg);
if (!allowDark && bodyLum < 0.5) {
  out.push(`body background is dark (luminance ${px(bodyLum)}); default standalone briefs should use a light canvas`);
}

const bodySize = parseFloat(getComputedStyle(document.body).fontSize);
if (bodySize < 13.5) {
  out.push(`body font-size is ${px(bodySize)}px; keep readable body text >= 14px`);
}

let maxProseWidth = 0;
let proseWords = 0;
for (const p of document.querySelectorAll("p")) {
  if (p.closest("figure, figcaption, table, details, footer, header")) continue;
  const r = p.getBoundingClientRect();
  if (r.width < 10 || r.height < 10) continue;
  const txt = p.textContent.trim();
  if (!txt) continue;
  proseWords += txt.split(/\s+/).length;
  if (vw >= 1000 && r.width > maxProseWidth) maxProseWidth = Math.round(r.width);
  if (vw >= 1000 && r.width > 780) {
    out.push(`prose paragraph ${q(txt)} is ${Math.round(r.width)}px wide (keep <= 780px / ~65-72ch)`);
    break;
  }
}

// Sticky or fixed header overlap check against h1.
const h1 = document.querySelector("h1");
if (h1) {
  const hr = h1.getBoundingClientRect();
  for (const el of document.querySelectorAll("header, nav, .sticky, [style*='sticky'], [style*='fixed']")) {
    if (el === h1 || el.contains(h1)) continue;
    const cs = getComputedStyle(el);
    if (cs.position !== "sticky" && cs.position !== "fixed") continue;
    const er = el.getBoundingClientRect();
    if (er.width < 2 || er.height < 2) continue;
    if (Math.min(er.right, hr.right) - Math.max(er.left, hr.left) > 4 &&
        Math.min(er.bottom, hr.bottom) - Math.max(er.top, hr.top) > 4) {
      out.push(`sticky/fixed <${el.tagName.toLowerCase()}> overlaps <h1> at ${vw}px`);
    }
  }
}

// Computed WCAG contrast check across visible text elements.
let contrastFails = 0;
const checkedText = document.querySelectorAll("h1, h2, h3, p, li, th, td, figcaption, .metric-value, .metric-label, .tag, a, summary");
for (const el of checkedText) {
  if (contrastFails >= 5) break;
  if (el.closest("svg, [hidden], details:not([open]) > :not(summary)")) continue;
  const r = el.getBoundingClientRect();
  if (r.width < 2 || r.height < 2) continue;
  const directText = [...el.childNodes].filter(n => n.nodeType === 3).map(n => n.textContent.trim()).join(" ").trim();
  if (!directText) continue;
  const cs = getComputedStyle(el);
  if (cs.visibility === "hidden" || parseFloat(cs.opacity) < 0.05) continue;
  const fg = parseColor(cs.color);
  if (!fg) continue;
  const bg = effectiveBg(el);
  const blendedFg = composite(fg, bg);
  const ratio = contrastRatio(blendedFg, bg);
  const size = parseFloat(cs.fontSize);
  const weight = parseInt(cs.fontWeight, 10) || 400;
  const isLarge = size >= 24 || (size >= 18.66 && weight >= 700);
  const minRatio = isLarge ? 3.0 : 4.5;
  if (ratio < minRatio) {
    contrastFails++;
    out.push(`low contrast ${px(ratio)}:1 (need >= ${minRatio}:1) on <${el.tagName.toLowerCase()}> ${q(directText)}`);
  }
}

// Broken images & zero-size canvases.
for (const img of document.querySelectorAll("img")) {
  if (!img.complete || img.naturalWidth === 0) {
    out.push(`broken image ${q(img.getAttribute("src") || img.alt || "<img/>")}`);
  }
}
for (const cv of document.querySelectorAll("canvas")) {
  const r = cv.getBoundingClientRect();
  if (r.width < 2 || r.height < 2) out.push("visible <canvas> rendered with zero size");
}

// SVG geometry: clipping, rendered CTM font size, pairwise text overlap, stroke-crossing text.
let svgCount = 0;
for (const svg of document.querySelectorAll("svg")) {
  if (svg.closest("defs, symbol") || (svg.parentElement && svg.parentElement.closest("svg"))) continue;
  const cs = getComputedStyle(svg);
  if (cs.display === "none" || cs.visibility === "hidden") continue;
  const S = svg.getBoundingClientRect();
  if (S.width < 2 || S.height < 2) {
    out.push("visible <svg> rendered with zero size");
    continue;
  }
  svgCount++;
  if (S.right > vw + 2) {
    out.push(`SVG figure extends ${Math.round(S.right - vw)}px past ${vw}px viewport`);
  }
  const texts = [...svg.querySelectorAll("text")].map(t => {
    const r = t.getBoundingClientRect();
    const tcs = getComputedStyle(t);
    let scale = 1;
    try {
      const m = t.getScreenCTM();
      if (m) scale = Math.hypot(m.a, m.b);
    } catch (_) {}
    const size = parseFloat(tcs.fontSize) * scale;
    const hasHalo = tcs.stroke && tcs.stroke !== "none" && parseFloat(tcs.strokeWidth) >= 2;
    return { el: t, r, s: t.textContent.trim(), size, hasHalo };
  }).filter(o => o.s && o.r.width > 0.5 && o.r.height > 0.5);

  for (const o of texts) {
    if (vw >= 1000 && o.size < 11.2) {
      out.push(`SVG label ${q(o.s)} renders at ${px(o.size)}px; keep desktop SVG labels >= 12px`);
    }
    if (o.r.left < S.left - 2 || o.r.right > S.right + 2 || o.r.top < S.top - 2 || o.r.bottom > S.bottom + 2) {
      out.push(`SVG label ${q(o.s)} clips outside its <svg> bounds`);
    }
  }
  for (let i = 0; i < texts.length; i++) {
    for (let j = i + 1; j < texts.length; j++) {
      const a = texts[i].r, b = texts[j].r;
      const ox = Math.min(a.right, b.right) - Math.max(a.left, b.left);
      const oy = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top);
      if (ox > 2 && oy > 4) {
        const minArea = Math.min(a.width * a.height, b.width * b.height);
        if ((ox * oy) / Math.max(1, minArea) > 0.1) {
          out.push(`SVG label ${q(texts[i].s)} overlaps ${q(texts[j].s)}`);
        }
      }
    }
  }

  // Check if strokes (lines/paths/polylines) cut through SVG text ink bounds.
  const shapes = [...svg.querySelectorAll("line, path, polyline")].filter(sh => {
    if (sh.closest("defs, marker")) return false;
    const scs = getComputedStyle(sh);
    if (!scs.stroke || scs.stroke === "none" || parseFloat(scs.strokeWidth) <= 0) return false;
    if (scs.fill && scs.fill !== "none" && scs.fill !== "transparent") return false;
    return typeof sh.getTotalLength === "function";
  });
  let crossCount = 0;
  for (const sh of shapes) {
    if (crossCount >= 4) break;
    let total = 0;
    try { total = sh.getTotalLength(); } catch (_) { continue; }
    if (total < 6) continue;
    let ctm;
    try { ctm = sh.getScreenCTM(); } catch (_) { continue; }
    if (!ctm) continue;
    const steps = Math.min(36, Math.max(8, Math.ceil(total / 12)));
    const pts = [];
    for (let k = 1; k < steps; k++) {
      const p = sh.getPointAtLength((total * k) / steps);
      pts.push({ x: ctm.a * p.x + ctm.c * p.y + ctm.e, y: ctm.b * p.x + ctm.d * p.y + ctm.f });
    }
    for (const t of texts) {
      if (t.hasHalo) continue;
      // Ignore slight grazing near text edges by insetting 2px.
      const left = t.r.left + 2, right = t.r.right - 2, top = t.r.top + 2, bottom = t.r.bottom - 2;
      if (right <= left || bottom <= top) continue;
      if (pts.some(pt => pt.x >= left && pt.x <= right && pt.y >= top && pt.y <= bottom)) {
        crossCount++;
        out.push(`SVG line/path crosses label ${q(t.s)} (add clearance or stroke halo)`);
        break;
      }
    }
  }
}

const figureCount = document.querySelectorAll("figure").length;
const tableCount = document.querySelectorAll("table").length;
const height = Math.ceil(document.documentElement.scrollHeight);
return {
  findings: [...new Set(out)],
  viewport: innerWidth,
  height,
  bodyLum: Math.round(bodyLum * 100) / 100,
  proseWidth: maxProseWidth,
  proseWords,
  svgCount,
  figureCount,
  tableCount,
};
"""


def _is_saturated_hex(hex_str: str) -> bool:
    """Return True if a 3- or 6-digit hex color is non-neutral (chroma > 22)."""
    h = hex_str.lstrip("#").lower()
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if len(h) != 6:
        return False
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return (max(r, g, b) - min(r, g, b)) > 22


class BriefStaticParser(HTMLParser):
    """Inspect standalone HTML brief hygiene without launching a browser."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.in_style = False
        self.in_script = False
        self.in_svg = 0
        self.style_chunks: list[str] = []
        self.visible_text: list[str] = []
        self.external_refs: list[str] = []
        self.has_h1 = False
        self.inline_style_count = 0
        self.closed_primary_details = 0
        self.bad_markers: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = {k.lower(): (v or "") for k, v in attrs}
        if tag == "h1":
            self.has_h1 = True
        if tag == "svg":
            self.in_svg += 1
        elif tag == "style":
            self.in_style = True
        elif tag == "script":
            self.in_script = True
            src = attr_map.get("src", "").strip()
            if re.match(r"^https?://", src, re.I):
                self.external_refs.append(f"<script src={src!r}>")
        elif tag == "link":
            href = attr_map.get("href", "").strip()
            if re.match(r"^https?://", href, re.I):
                self.external_refs.append(f"<link href={href!r}>")
        elif tag in ("img", "iframe"):
            src = attr_map.get("src", "").strip()
            if re.match(r"^https?://", src, re.I):
                self.external_refs.append(f"<{tag} src={src!r}>")
        elif tag == "details":
            is_open = any(k.lower() == "open" for k, _ in attrs)
            is_appendix = any(k.lower() == "data-appendix" for k, _ in attrs)
            if not is_open and not is_appendix:
                self.closed_primary_details += 1
        elif tag == "marker":
            mw = attr_map.get("markerwidth", "").strip()
            rx = attr_map.get("refx", "").strip()
            try:
                if mw and rx and float(rx) < float(mw) * 0.45:
                    mid = attr_map.get("id", "<marker>")
                    self.bad_markers.append(
                        f"SVG <marker id={mid!r}> has refX={rx} < 45% of markerWidth={mw} (line may protrude through arrowhead)"
                    )
            except ValueError:
                pass

        if self.in_svg == 0 and "style" in attr_map and attr_map["style"].strip():
            self.inline_style_count += 1

    def handle_endtag(self, tag: str) -> None:
        if tag == "svg" and self.in_svg > 0:
            self.in_svg -= 1
        elif tag == "style":
            self.in_style = False
        elif tag == "script":
            self.in_script = False

    def handle_data(self, data: str) -> None:
        if self.in_style:
            self.style_chunks.append(data)
        elif not self.in_script:
            self.visible_text.append(data)


def check_static(
    html_text: str,
    *,
    allow_external: bool = False,
    allow_dark: bool = False,
) -> list[str]:
    """Run deterministic HTML/CSS hygiene checks without a browser."""
    parser = BriefStaticParser()
    parser.feed(html_text)
    findings: list[str] = []

    if not parser.has_h1:
        findings.append("missing top-level <h1> title")

    css = "\n".join(parser.style_chunks)
    if not allow_dark and re.search(r"prefers-color-scheme\s*:\s*dark", css, re.I):
        findings.append("stylesheet contains @media (prefers-color-scheme: dark) (breaks light default on macOS; pass --allow-dark if intentional)")

    if not allow_external:
        for ref in parser.external_refs:
            findings.append(f"external network asset {ref} (pass --allow-external if intentional)")
        if re.search(r"@import\b", css, re.I):
            findings.append("stylesheet uses @import (breaks offline self-containedness; pass --allow-external if intentional)")
        if re.search(r"url\(\s*['\"]?https?://", css, re.I):
            findings.append("stylesheet loads external url() asset (pass --allow-external if intentional)")

    # Count distinct non-neutral hex colors in CSS + HTML.
    hexes = {
        m.group(0).lower()
        for m in re.finditer(r"#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b", css)
        if _is_saturated_hex(m.group(0))
    }
    if len(hexes) > 8:
        findings.append(f"stylesheet defines {len(hexes)} distinct non-neutral hex colors (keep <= 8 for a calm, restrained palette)")

    if parser.inline_style_count > 20:
        findings.append(f"document uses {parser.inline_style_count} inline style= attributes (move recurring styles into <style>)")

    if parser.closed_primary_details > 0:
        findings.append(
            f"{parser.closed_primary_details} closed <details> block(s) without data-appendix (keep primary findings expanded; mark raw appendices with data-appendix)"
        )

    findings.extend(parser.bad_markers)

    visible = " ".join(parser.visible_text)
    if re.search(r"\blorem ipsum\b", visible, re.I):
        findings.append("visible text contains 'Lorem ipsum' placeholder copy")
    if re.search(r"\b(?:TBD|TODO)\b", visible):
        findings.append("visible text contains TBD/TODO placeholder marker")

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
    """Wrap the target HTML in an exact-width iframe to avoid minimum-window-width limits."""
    Path(frame_file).write_text(
        "<!doctype html><style>body{margin:0}iframe{display:block;border:0}</style>"
        '<pre id="__hb_probe" style="display:none"></pre>'
        '<script>addEventListener("message",e=>{if(String(e.data).startsWith("@@"))'
        'document.getElementById("__hb_probe").textContent=e.data;});</script>'
        f'<iframe width="{width}" height="{height}" src="{html.escape(Path(page).as_uri())}"></iframe>',
        encoding="utf-8",
    )
    return Path(frame_file).as_uri()


def inspect_browser(
    path: str | Path,
    *,
    width: int = 1280,
    allow_dark: bool = False,
    shot: str | Path | None = None,
    viewport_shot: str | Path | None = None,
) -> dict:
    """Render an HTML brief in headless Chromium at the given width and collect findings."""
    source = os.path.abspath(path)
    text = Path(source).read_text(encoding="utf-8")
    error_hook = (
        "<script>"
        "window.__hbErrors=[];"
        "addEventListener('error',e=>window.__hbErrors.push(e.message||'script error'));"
        "addEventListener('unhandledrejection',e=>window.__hbErrors.push(String(e.reason||'unhandled rejection')));"
        "const _ce=console.error;console.error=(...a)=>{window.__hbErrors.push(a.map(String).join(' '));_ce.apply(console,a);};"
        "</script>"
    )
    probed = text.replace("<head>", "<head>" + error_hook, 1) if "<head>" in text else error_hook + text
    probe_js = PROBE.replace("__ALLOW_DARK__", "true" if allow_dark else "false")
    tail = (
        '<script>addEventListener("load",()=>{const r=(()=>{' + probe_js + '})();'
        'parent.postMessage("@@"+JSON.stringify(r)+"@@","*");});</script>'
    )
    probed = probed.replace("</body>", tail + "</body>") if "</body>" in probed else probed + tail

    executable = browser()
    if not executable:
        raise RuntimeError(MISSING_BROWSER)

    work = tempfile.mkdtemp(prefix="check-html-brief-")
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
            return {"findings": [f"page failed to render at {width}px"], "height": 0}
        result = json.loads(html.unescape(found.group(1)))
        if result.get("viewport") != width:
            result["findings"].append(f"browser rendered at {result.get('viewport')}px instead of {width}px")

        if shot:
            shot_path = Path(shot).resolve()
            shot_path.parent.mkdir(parents=True, exist_ok=True)
            cap_h = max(900, min(int(result.get("height", 900)), 5000))
            subprocess.run(
                base + [f"--window-size={width},{cap_h}", "--virtual-time-budget=2000", "--screenshot=" + str(shot_path), write_frame(frame_file, source, width, cap_h)],
                capture_output=True,
                timeout=90,
                check=True,
            )

        if viewport_shot:
            vp_path = Path(viewport_shot).resolve()
            vp_path.parent.mkdir(parents=True, exist_ok=True)
            vp_h = 900 if width >= 800 else 844
            subprocess.run(
                base + [f"--window-size={width},{vp_h}", "--virtual-time-budget=2000", "--screenshot=" + str(vp_path), write_frame(frame_file, source, width, vp_h)],
                capture_output=True,
                timeout=90,
                check=True,
            )

        return result
    finally:
        shutil.rmtree(work, ignore_errors=True)


def build_contact_sheet(
    sheet_path: Path,
    tiles: list[tuple[str, Path]],
    executable: str,
) -> None:
    """Composite captured viewport PNGs into one <=1200x900 PNG contact sheet via headless Chrome."""
    sheet_path.parent.mkdir(parents=True, exist_ok=True)
    work = tempfile.mkdtemp(prefix="brief-sheet-")
    try:
        cards = []
        for label, png in tiles:
            cards.append(
                f'<div class="tile"><div class="cap">{html.escape(label)}</div>'
                f'<img src="{html.escape(png.resolve().as_uri())}"></div>'
            )
        cols = "2.2fr 1fr" if len(tiles) == 2 else f"repeat({max(1, len(tiles))}, 1fr)"
        sheet_html = (
            "<!doctype html><meta charset='utf-8'><style>"
            "*{box-sizing:border-box}body{margin:0;background:#e6e4de;padding:16px;"
            "font:600 12px/1.3 -apple-system,system-ui,sans-serif;color:#14242b}"
            f".grid{{display:grid;grid-template-columns:{cols};gap:14px;height:868px;align-items:start}}"
            ".tile{background:#fff;border:1px solid #c9c5bc;border-radius:6px;overflow:hidden;max-height:868px;display:flex;flex-direction:column}"
            ".cap{padding:7px 10px;border-bottom:1px solid #e3e0d8;background:#f8f7f4;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}"
            ".tile img{display:block;width:100%;height:auto;object-fit:contain;object-position:top}"
            f"</style><div class='grid'>{''.join(cards)}</div>"
        )
        sheet_file = Path(work) / "sheet.html"
        sheet_file.write_text(sheet_html, encoding="utf-8")
        subprocess.run(
            [
                executable,
                "--headless=new",
                "--disable-gpu",
                "--hide-scrollbars",
                "--no-first-run",
                "--user-data-dir=" + os.path.join(work, "profile"),
                "--window-size=1200,900",
                "--virtual-time-budget=2000",
                "--screenshot=" + str(sheet_path.resolve()),
                sheet_file.as_uri(),
            ],
            capture_output=True,
            timeout=90,
            check=True,
        )
    finally:
        shutil.rmtree(work, ignore_errors=True)


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("file", help="Path to the standalone HTML file to check")
    parser.add_argument("--widths", default="1280,390", help="Comma-separated viewport widths in px (default: 1280,390)")
    parser.add_argument("--shot", help="Optional PNG path for a single 1200x900 desktop+mobile contact sheet")
    parser.add_argument("--shot-dir", help="Optional directory to write full-height screenshots per width")
    parser.add_argument("--allow-external", action="store_true", help="Allow external http(s) scripts, stylesheets, or images")
    parser.add_argument("--allow-dark", action="store_true", help="Allow dark background or prefers-color-scheme: dark")
    parser.add_argument("--static-only", action="store_true", help="Run static HTML/CSS checks without launching a browser")
    args = parser.parse_args(argv)

    target = Path(args.file)
    if not target.is_file():
        print(f"no such file: {args.file}", file=sys.stderr)
        return 2

    raw_html = target.read_text(encoding="utf-8")
    all_findings = [
        f"[static] {msg}"
        for msg in check_static(raw_html, allow_external=args.allow_external, allow_dark=args.allow_dark)
    ]

    summaries: list[str] = []
    if not args.static_only:
        executable = browser()
        if not executable:
            print(MISSING_BROWSER, file=sys.stderr)
            return 2
        try:
            widths = [int(w.strip()) for w in args.widths.split(",") if w.strip()]
        except ValueError:
            print(f"invalid --widths value: {args.widths}", file=sys.stderr)
            return 2

        sheet_work = tempfile.mkdtemp(prefix="brief-tiles-") if args.shot else None
        tiles: list[tuple[str, Path]] = []
        try:
            for width in widths:
                full_shot = (Path(args.shot_dir) / f"{target.stem}-{width}px.png") if args.shot_dir else None
                vp_shot = (Path(sheet_work) / f"vp-{width}.png") if sheet_work else None
                res = inspect_browser(
                    target,
                    width=width,
                    allow_dark=args.allow_dark,
                    shot=full_shot,
                    viewport_shot=vp_shot,
                )
                for msg in res.get("findings", []):
                    all_findings.append(f"[{width}px] {msg}")
                summaries.append(
                    f"{width}px: height {res.get('height', 0)}px, prose {res.get('proseWidth', 0)}px, "
                    f"{res.get('figureCount', 0)} figs, {res.get('svgCount', 0)} SVGs, "
                    f"{res.get('tableCount', 0)} tables, {res.get('proseWords', 0)} prose words"
                )
                if vp_shot and vp_shot.is_file():
                    tiles.append((f"{target.name} · {width}px viewport ({res.get('height', 0)}px full height)", vp_shot))
            if args.shot and tiles:
                build_contact_sheet(Path(args.shot), tiles[:2], executable)
        finally:
            if sheet_work:
                shutil.rmtree(sheet_work, ignore_errors=True)

    for finding in all_findings:
        print("FINDING:", finding)

    detail = "; ".join(summaries) if summaries else "static checks only; rendered checks did not run"
    print(f"{len(all_findings)} findings ({detail})")
    if args.shot and not args.static_only:
        print(f"CONTACT SHEET: {Path(args.shot).resolve()}")
    return 1 if all_findings else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.9"
# dependencies = []
# ///
"""Verify a Typst whitepaper for static hygiene, compiler warnings, structure, and rendered pages.

    uv run --script check_whitepaper.py FILE.typ [--sheet /tmp/whitepaper-sheet.png]
    uv run --script check_whitepaper.py FILE.typ --pages-dir /tmp/pages --pdf /tmp/out.pdf
    uv run --script check_whitepaper.py FILE.typ --static-only

Static checks flag unreplaced placeholders (TODO/TBD/FIXME/lorem), boxed table
cages (solid stroke directly on table() instead of booktabs hlines), deprecated
Typst APIs (locate, #path, state.display), unpinned @preview imports, excessive
hardcoded chromatic hex colors (>6), doubled ref supplements ("Figure @fig"),
missing document title metadata, and document-wide #set rules that shrink body
type below 10pt or leading below 0.6em to squeeze onto fewer pages.

Compiled checks (requiring `typst`) compile the document to PDF, fail on any
compiler error or warning (such as unknown font families), query the document
for uncaptioned or unreferenced labeled figures, render page PNGs (and an
optional single contact-sheet PNG via Typst itself), and—when `pdftotext` is
installed—check for sparse trailing orphan pages, large empty areas at the foot
of earlier pages, leftover placeholder text, figures that hold paragraphs instead of a picture, and optional --max-pages
budgets. --figures-dir writes a close-up PNG of each figure for inspection. Skipped checks are printed explicitly.

Exit status: 0 clean, 1 findings, 2 missing file or missing `typst` binary.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import tempfile

PLACEHOLDER_RE = re.compile(
    r"\b(?:TODO|TBD|FIXME|XXX)\b|\blorem\s*\(|\[INSERT\b|<<[A-Z0-9 _-]{2,}>>",
    re.IGNORECASE,
)
PDF_PLACEHOLDER_RE = re.compile(
    r"\b(?:TODO|TBD|FIXME)\b|lorem\s+ipsum|\?\?\?",
    re.IGNORECASE,
)
DEPRECATED_PATTERNS = [
    (re.compile(r"\blocate\s*\("), "deprecated `locate(...)` API; use `context` in Typst 0.14+"),
    (re.compile(r"#path\s*\("), "deprecated `#path(...)` primitive; use `#curve(...)` in Typst 0.14+"),
    (re.compile(r"\bstate\s*\([^)]*\)\s*\.display\s*\("), "deprecated `state(...).display(...)`; use `context state(...).get()`"),
]
UNPINNED_PREVIEW_RE = re.compile(r'["\']@preview/([a-zA-Z0-9_-]+)["\']')
DOUBLED_REF_RE = re.compile(r"\b(?:Figure|Fig\.|Table|Section|Equation|Eq\.|Algorithm)\s+@[a-zA-Z0-9_:-]+")
TABLE_SOLID_STROKE_RE = re.compile(
    r"\btable\s*\([^)]*?\bstroke\s*:\s*(?!none\b)(?!\s*\(\s*\))",
    re.S,
)
# Column-zero rules apply to the whole document; indented ones are local.
GLOBAL_SET_RE = re.compile(r"^#set (text|par)\(((?:[^()]|\([^()]*\))*)\)", re.M)
MIN_BODY_PT = 10.0
MIN_LEADING_EM = 0.6
# Body text ends above the bottom margin; anything lower is the running footer.
FOOTER_TOP = 0.92
MIN_PAGE_FILL = 0.70
HEX_COLOR_RE = re.compile(r"#([0-9a-fA-F]{6})\b")
PARENT_IMPORT_RE = re.compile(r'["\']((?:\.\./)+[^"\']+)["\']')


def strip_typst_comments(source: str) -> str:
    """Remove // line comments and /* ... */ block comments while preserving strings."""
    out: list[str] = []
    i = 0
    n = len(source)
    in_str = False
    while i < n:
        ch = source[i]
        if in_str:
            out.append(ch)
            if ch == "\\" and i + 1 < n:
                out.append(source[i + 1])
                i += 2
                continue
            if ch == '"':
                in_str = False
            i += 1
            continue
        if ch == '"':
            in_str = True
            out.append(ch)
            i += 1
        elif ch == "/" and i + 1 < n and source[i + 1] == "/":
            while i < n and source[i] != "\n":
                i += 1
        elif ch == "/" and i + 1 < n and source[i + 1] == "*":
            depth = 1
            i += 2
            while i + 1 < n and depth > 0:
                if source[i] == "/" and source[i + 1] == "*":
                    depth += 1
                    i += 2
                elif source[i] == "*" and source[i + 1] == "/":
                    depth -= 1
                    i += 2
                else:
                    i += 1
        else:
            out.append(ch)
            i += 1
    return "".join(out)


def is_chromatic_hex(hex6: str) -> bool:
    """Return True if a 6-digit hex color has noticeable saturation (not neutral gray)."""
    r = int(hex6[0:2], 16)
    g = int(hex6[2:4], 16)
    b = int(hex6[4:6], 16)
    return (max(r, g, b) - min(r, g, b)) >= 28


def find_compressed_rules(clean: str) -> list[str]:
    """Find document-wide rules that shrink type or leading below readable floors."""
    found: list[str] = []
    for kind, args in GLOBAL_SET_RE.findall(clean):
        if kind == "text":
            match = re.search(r"\bsize\s*:\s*([\d.]+)pt", args)
            floor, unit = MIN_BODY_PT, "pt"
        else:
            match = re.search(r"\bleading\s*:\s*([\d.]+)em", args)
            floor, unit = MIN_LEADING_EM, "em"
        if match and float(match.group(1)) < floor:
            found.append(f"#set {kind}({match.group(0)}) is below {floor:g}{unit}")
    return found


def find_page_gaps(bbox_html: str) -> list[tuple[int, int]]:
    """Return (page, percent empty) for pages before the last that end far too early."""
    gaps: list[tuple[int, int]] = []
    pages = re.findall(r'<page width="[\d.]+" height="([\d.]+)">(.*?)</page>', bbox_html, re.S)
    for number, (height, body) in enumerate(pages[:-1], start=1):
        bottoms = [float(y) / float(height) for y in re.findall(r'yMax="([\d.]+)"', body)]
        fill = max((y for y in bottoms if y < FOOTER_TOP), default=0.0)
        if fill < MIN_PAGE_FILL:
            gaps.append((number, round((FOOTER_TOP - fill) * 100)))
    return gaps


# Where Typst put each figure and its caption. A floated figure reports its place
# in the text flow, not where it landed, so only its caption position is reliable.
FIGURE_BOXES_EXPR = (
    "query(figure.where(kind: image)).filter(f => f.caption != none).map(f => ("
    "top: f.location().position(), "
    "caption: query(selector(figure.caption).within(f.location())).first().location().position()))"
)
MAX_FIGURE_WORDS = 60


def figure_boxes(typst_bin: str, target: Path, root: Path) -> list[dict] | None:
    """Return page, top, and caption position in points for each captioned figure."""
    proc = subprocess.run(
        [typst_bin, "eval", FIGURE_BOXES_EXPR, "--in", str(target), "--root", str(root)],
        capture_output=True, text=True, timeout=60,
    )
    if proc.returncode != 0:
        return None
    boxes = []
    for item in json.loads(proc.stdout):
        top, caption = ({k: float(str(v).removesuffix("pt")) for k, v in item[side].items()} for side in ("top", "caption"))
        in_flow = top["page"] == caption["page"] and top["y"] < caption["y"]
        boxes.append({"page": int(caption["page"]), "top": top["y"] if in_flow else None, "caption": caption["y"]})
    return boxes


def count_figure_words(bbox_html: str, box: dict) -> int:
    """Count words, not numbers, drawn between a figure's top edge and its caption."""
    pages = re.findall(r"<page [^>]*>(.*?)</page>", bbox_html, re.S)
    if box["top"] is None or box["page"] > len(pages):
        return 0
    words = re.findall(r'yMin="([\d.]+)" xMax="[\d.]+" yMax="([\d.]+)">([^<]*)</word>', pages[box["page"] - 1])
    return sum(
        1 for y0, y1, word in words
        if box["top"] <= (float(y0) + float(y1)) / 2 < box["caption"] and re.search(r"[^\W\d_]{2}", word)
    )


def crop_figures(typst_bin: str, page_pngs: list[Path], boxes: list[dict], out_dir: Path, stem: str, ppi: int) -> list[Path]:
    """Write one close-up PNG per figure, tables excluded; a floated figure keeps the page above its caption."""
    out_dir.mkdir(parents=True, exist_ok=True)
    for existing in out_dir.glob(f"{stem}-figure-*.png"):
        existing.unlink()
    with tempfile.TemporaryDirectory(prefix="wp-figures-") as tmp:
        work = Path(tmp)
        parts = []
        for box in boxes:
            page = page_pngs[box["page"] - 1]
            shutil.copy2(page, work / f"page-{box['page']}.png")
            width, height = (n * 72 / ppi for n in struct.unpack(">II", page.read_bytes()[16:24]))
            top = max(0.0, (box["top"] or 8.0) - 8)
            bottom = min(height, box["caption"] + 44)
            parts.append(
                f"#page(width: {width}pt, height: {bottom - top}pt, margin: 0pt, "
                f'place(top + left, dy: -{top}pt, image("page-{box["page"]}.png", width: {width}pt, height: {height}pt)))'
            )
        (work / "crops.typ").write_text("\n".join(parts), encoding="utf-8")
        subprocess.run(
            [typst_bin, "compile", "--root", str(work), "-f", "png", "--ppi", str(ppi),
             str(work / "crops.typ"), str(out_dir.resolve() / f"{stem}-figure-{{p}}.png")],
            capture_output=True, text=True, timeout=60, check=True,
        )
    return [out_dir / f"{stem}-figure-{n}.png" for n in range(1, len(boxes) + 1)]


def check_static(source: str, *, allow_fragment: bool = False, allow_compact: bool = False) -> list[str]:
    """Run fast static hygiene checks on Typst source text."""
    findings: list[str] = []
    clean = strip_typst_comments(source)

    placeholders = sorted({m.group(0) for m in PLACEHOLDER_RE.finditer(clean)})
    if placeholders:
        findings.append(f"unreplaced placeholder copy found: {', '.join(placeholders[:4])}")

    for pattern, msg in DEPRECATED_PATTERNS:
        if pattern.search(clean):
            findings.append(msg)

    for match in UNPINNED_PREVIEW_RE.finditer(clean):
        findings.append(f"unpinned @preview import `{match.group(1)}`; pin an exact version (`@preview/{match.group(1)}:x.y.z`)")

    doubled = [m.group(0) for m in DOUBLED_REF_RE.finditer(clean)]
    if doubled:
        findings.append(
            f"doubled reference supplement ({doubled[0]!r}); Typst `@label` already prints `Figure`/`Table`/`Section`"
        )

    if TABLE_SOLID_STROKE_RE.search(clean):
        findings.append("boxed `table(stroke: ...)` detected; use booktabs (`stroke: none` + `table.hline`) instead")

    chromatic = {m.group(1).lower() for m in HEX_COLOR_RE.finditer(clean) if is_chromatic_hex(m.group(1))}
    if len(chromatic) > 6:
        findings.append(
            f"{len(chromatic)} distinct chromatic hex colors hardcoded in source (max 6); share palette via tokens.json"
        )

    if not allow_compact:
        for rule in find_compressed_rules(clean):
            findings.append(f"compressed page: {rule}; cut content or add a page instead of shrinking the template")

    if not allow_fragment and not re.search(r"\bset\s+document\s*\(|\btitle\s*:", clean):
        findings.append("missing document title metadata (`#set document(title: ...)` or template `title:`)")

    return findings


def infer_root(target: Path, source: str) -> Path:
    """Infer a Typst --root directory that encloses any ../ imports in target."""
    max_up = 0
    for match in PARENT_IMPORT_RE.finditer(source):
        up = match.group(1).count("../")
        max_up = max(max_up, up)
    root = target.resolve().parent
    for _ in range(max_up):
        if root.parent != root:
            root = root.parent
    return root


def typst_query_json(typst_bin: str, target: Path, root: Path, selector: str) -> tuple[list | None, str | None]:
    """Query Typst elements as JSON, preferring Typst 0.15 `typst eval` with 0.14 fallback."""
    eval_cmd = [
        typst_bin,
        "eval",
        f"query({selector})",
        "--in",
        str(target),
        "--root",
        str(root),
    ]
    proc = subprocess.run(eval_cmd, capture_output=True, text=True, timeout=60)
    if proc.returncode == 0 and proc.stdout.strip():
        try:
            data = json.loads(proc.stdout)
            if isinstance(data, list):
                return data, None
        except json.JSONDecodeError:
            pass

    query_cmd = [typst_bin, "query", "--root", str(root), str(target), selector]
    proc2 = subprocess.run(query_cmd, capture_output=True, text=True, timeout=60)
    if proc2.returncode == 0 and proc2.stdout.strip():
        try:
            data = json.loads(proc2.stdout)
            if isinstance(data, list):
                return data, None
        except json.JSONDecodeError:
            pass
    err = (proc.stderr or proc2.stderr or "query returned non-JSON output").strip().splitlines()
    return None, err[0] if err else "query failed"


def build_contact_sheet(typst_bin: str, page_pngs: list[Path], sheet_path: Path, ppi: int = 144) -> None:
    """Composite rendered page PNGs into a single contact-sheet PNG using Typst itself."""
    sheet_path.parent.mkdir(parents=True, exist_ok=True)
    count = len(page_pngs)
    cols = min(count, 2 if count <= 2 else 3)
    rows = math.ceil(count / cols)
    work = Path(tempfile.mkdtemp(prefix="wp-sheet-"))
    try:
        copied: list[str] = []
        for idx, src in enumerate(page_pngs, start=1):
            dst = work / f"p{idx}.png"
            shutil.copy2(src, dst)
            copied.append(dst.name)

        tiles = []
        for idx, name in enumerate(copied, start=1):
            tiles.append(
                f'block(fill: white, stroke: 0.6pt + rgb("#b8bec4"), radius: 2pt, clip: true, '
                f'stack(spacing: 0pt, '
                f'block(width: 100%, fill: rgb("#f3f2ee"), stroke: (bottom: 0.5pt + rgb("#d6d3cb")), '
                f'inset: (x: 6pt, y: 3.5pt), text(size: 7.5pt, weight: "semibold", fill: rgb("#161a1d"))[Page {idx} of {count}]), '
                f'image("{name}", width: 100%)))'
            )

        width_in = 3.2 * cols + 0.45
        sheet_typ = (
            f'#set page(width: {width_in:.2f}in, height: auto, margin: 0.18in, fill: rgb("#e6e4de"))\n'
            f'#grid(columns: ({", ".join(["1fr"] * cols)}), gutter: 10pt,\n  '
            + ",\n  ".join(tiles)
            + "\n)\n"
        )
        sheet_src = work / "sheet.typ"
        sheet_src.write_text(sheet_typ, encoding="utf-8")
        subprocess.run(
            [typst_bin, "compile", "--root", str(work), "-f", "png", "--ppi", str(ppi), str(sheet_src), str(sheet_path.resolve())],
            capture_output=True,
            text=True,
            timeout=60,
            check=True,
        )
    finally:
        shutil.rmtree(work, ignore_errors=True)


def check_compiled(
    target: Path,
    *,
    root: Path,
    typst_bin: str,
    pdf_out: Path | None = None,
    pages_dir: Path | None = None,
    sheet_out: Path | None = None,
    ppi: int = 144,
    max_pages: int | None = None,
    allow_warnings: bool = False,
    allow_uncaptioned: bool = False,
    allow_sparse_tail: bool = False,
    allow_page_gaps: bool = False,
    allow_wordy_figures: bool = False,
    figures_dir: Path | None = None,
) -> dict:
    """Compile the Typst document, inspect warnings/structure/text, and render PNG previews."""
    findings: list[str] = []
    skipped: list[str] = []
    stats = {"pages": 0, "headings": 0, "figures": 0, "refs": 0, "words": 0}

    work = Path(tempfile.mkdtemp(prefix="wp-check-"))
    try:
        pdf_path = pdf_out.resolve() if pdf_out else (work / f"{target.stem}.pdf")
        pdf_path.parent.mkdir(parents=True, exist_ok=True)

        compile_proc = subprocess.run(
            [typst_bin, "compile", "--root", str(root), str(target), str(pdf_path)],
            capture_output=True,
            text=True,
            timeout=120,
        )
        stderr_lines = [line.strip() for line in compile_proc.stderr.splitlines() if line.strip()]
        if compile_proc.returncode != 0:
            err_msg = "; ".join(stderr_lines[:4]) or "typst compile failed"
            findings.append(f"compile error: {err_msg}")
            return {"findings": findings, "skipped": skipped, "stats": stats}

        if not allow_warnings:
            for line in stderr_lines:
                if line.startswith("warning:"):
                    findings.append(f"compiler {line}")

        # Introspect document structure via Typst query.
        figures, fig_err = typst_query_json(typst_bin, target, root, "figure")
        refs, ref_err = typst_query_json(typst_bin, target, root, "ref")
        headings, head_err = typst_query_json(typst_bin, target, root, "heading")
        if fig_err or ref_err or head_err:
            skipped.append(f"structure query partially skipped ({fig_err or ref_err or head_err})")

        if headings is not None:
            stats["headings"] = len(headings)
        if refs is not None:
            stats["refs"] = len(refs)
        ref_targets = {r.get("target") for r in (refs or []) if isinstance(r, dict) and r.get("target")}

        if figures is not None:
            stats["figures"] = len(figures)
            for idx, fig in enumerate(figures, start=1):
                if not isinstance(fig, dict):
                    continue
                label = fig.get("label")
                if not allow_uncaptioned and fig.get("caption") is None:
                    findings.append(f"figure #{idx} ({label or 'unlabeled'}) has no caption")
                if label and label not in ref_targets:
                    findings.append(f"labeled figure {label} is never referenced in prose (add `@{label.strip('<>')}`)")

        # Render pages to PNG.
        png_dir = pages_dir.resolve() if pages_dir else (work / "pages")
        png_dir.mkdir(parents=True, exist_ok=True)
        for existing in png_dir.glob(f"{target.stem}-page-*.png"):
            existing.unlink()
        png_pattern = png_dir / f"{target.stem}-page-{{p}}.png"
        png_proc = subprocess.run(
            [typst_bin, "compile", "--root", str(root), "-f", "png", "--ppi", str(ppi), str(target), str(png_pattern)],
            capture_output=True,
            text=True,
            timeout=120,
        )
        if png_proc.returncode != 0:
            findings.append("PNG page rendering failed")
            page_pngs: list[Path] = []
        else:
            def _page_index(p: Path) -> int:
                m = re.search(r"-page-(\d+)\.png$", p.name)
                return int(m.group(1)) if m else 0

            page_pngs = sorted(png_dir.glob(f"{target.stem}-page-*.png"), key=_page_index)
            stats["pages"] = len(page_pngs)
            if stats["pages"] == 0:
                findings.append("compiled document produced 0 rendered pages")
            elif max_pages is not None and stats["pages"] > max_pages:
                findings.append(f"page count {stats['pages']} exceeds --max-pages {max_pages}")

            if sheet_out and page_pngs:
                build_contact_sheet(typst_bin, page_pngs, sheet_out, ppi=min(ppi, 144))

        boxes = figure_boxes(typst_bin, target, root) if figures else []
        if boxes is None:
            skipped.append("figure text and close-ups skipped (`typst eval` needs Typst 0.15+)")
            boxes = []
        crops: list[Path] = []
        if figures_dir and boxes and page_pngs:
            crops = crop_figures(typst_bin, page_pngs, boxes, figures_dir, target.stem, ppi)

        # Extract PDF text with pdftotext when installed.
        pdftotext_bin = shutil.which("pdftotext")
        if not pdftotext_bin:
            skipped.append("PDF text checks skipped (`pdftotext` not found in PATH)")
        else:
            txt_proc = subprocess.run(
                [pdftotext_bin, str(pdf_path), "-"],
                capture_output=True,
                text=True,
                timeout=60,
            )
            if txt_proc.returncode != 0:
                skipped.append("PDF text checks skipped (`pdftotext` returned non-zero)")
            else:
                raw_pages = txt_proc.stdout.split("\f")
                if raw_pages and not raw_pages[-1].strip():
                    raw_pages.pop()
                word_counts = [len(re.findall(r"\b\w+\b", p)) for p in raw_pages]
                stats["words"] = sum(word_counts)
                if stats["pages"] == 0:
                    stats["pages"] = len(raw_pages)
                if stats["words"] == 0:
                    findings.append("extracted PDF text is empty")
                bad_pdf_text = sorted({m.group(0) for m in PDF_PLACEHOLDER_RE.finditer(txt_proc.stdout)})
                if bad_pdf_text:
                    findings.append(f"placeholder or unresolved marker in rendered PDF: {', '.join(bad_pdf_text[:4])}")
                if not allow_sparse_tail and len(word_counts) >= 2 and word_counts[-1] < 60:
                    findings.append(
                        f"sparse trailing page {len(word_counts)} has only {word_counts[-1]} words; "
                        "cut a few lines, float a figure to fill an earlier gap, or pass --allow-sparse-tail if intentional"
                    )
                bbox_proc = subprocess.run(
                    [pdftotext_bin, "-bbox", str(pdf_path), "-"], capture_output=True, text=True, timeout=60
                )
                if bbox_proc.returncode != 0:
                    skipped.append("page gap and figure text checks skipped (`pdftotext -bbox` returned non-zero)")
                else:
                    for number, empty in [] if allow_page_gaps else find_page_gaps(bbox_proc.stdout):
                        findings.append(
                            f"page {number} leaves about {empty}% of its height empty at the foot; "
                            "float the next figure (`placement: auto`), reorder, or pass --allow-page-gaps if intentional"
                        )
                    for number, box in enumerate([] if allow_wordy_figures else boxes, start=1):
                        count = count_figure_words(bbox_proc.stdout, box)
                        if count > MAX_FIGURE_WORDS:
                            findings.append(
                                f"figure {number} on page {box['page']} holds {count} words, so it reads as prose; draw the "
                                "comparison, use a table or list, or pass --allow-wordy-figures if intentional"
                            )

        return {"findings": findings, "skipped": skipped, "stats": stats, "crops": crops}
    finally:
        shutil.rmtree(work, ignore_errors=True)


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("file", help="Path to the Typst (.typ) file to check")
    parser.add_argument("--root", help="Typst project root directory (auto-inferred if omitted)")
    parser.add_argument("--pdf", help="Optional path to write the compiled PDF")
    parser.add_argument("--pages-dir", help="Optional directory to write rendered per-page PNGs")
    parser.add_argument("--sheet", help="Optional PNG path for a single multi-page contact sheet")
    parser.add_argument("--ppi", type=int, default=144, help="PNG render resolution in PPI (default: 144)")
    parser.add_argument("--max-pages", type=int, help="Fail if rendered page count exceeds this budget")
    parser.add_argument("--static-only", action="store_true", help="Run static source checks without invoking `typst`")
    parser.add_argument("--allow-fragment", action="store_true", help="Allow partial .typ files without title metadata")
    parser.add_argument("--allow-warnings", action="store_true", help="Do not fail on Typst compiler warnings")
    parser.add_argument("--allow-uncaptioned", action="store_true", help="Allow figures without captions")
    parser.add_argument("--allow-sparse-tail", action="store_true", help="Allow a trailing page with <60 words")
    parser.add_argument("--figures-dir", help="Optional directory to write a close-up PNG of each captioned figure (tables excluded)")
    parser.add_argument("--allow-wordy-figures", action="store_true", help=f"Allow figures holding more than {MAX_FIGURE_WORDS} words")
    parser.add_argument("--allow-page-gaps", action="store_true", help="Allow large empty areas before the last page")
    parser.add_argument("--allow-compact", action="store_true", help="Allow document-wide type or leading below the readable floor")
    args = parser.parse_args(argv)

    target = Path(args.file)
    if not target.is_file():
        print(f"no such file: {args.file}", file=sys.stderr)
        return 2

    source = target.read_text(encoding="utf-8")
    all_findings = [f"[static] {msg}" for msg in check_static(source, allow_fragment=args.allow_fragment, allow_compact=args.allow_compact)]
    skipped: list[str] = []
    crops: list[Path] = []
    summary = "static checks only; compiled and visual checks did not run"

    if not args.static_only:
        typst_bin = shutil.which("typst")
        if not typst_bin:
            print(
                "No `typst` binary found in PATH, so compiled and visual checks did not run. "
                "Install Typst or re-run with --static-only.",
                file=sys.stderr,
            )
            return 2
        root = Path(args.root).resolve() if args.root else infer_root(target, source)
        res = check_compiled(
            target.resolve(),
            root=root,
            typst_bin=typst_bin,
            pdf_out=Path(args.pdf) if args.pdf else None,
            pages_dir=Path(args.pages_dir) if args.pages_dir else None,
            sheet_out=Path(args.sheet) if args.sheet else None,
            ppi=args.ppi,
            max_pages=args.max_pages,
            allow_warnings=args.allow_warnings,
            allow_uncaptioned=args.allow_uncaptioned,
            allow_sparse_tail=args.allow_sparse_tail,
            allow_page_gaps=args.allow_page_gaps,
            allow_wordy_figures=args.allow_wordy_figures,
            figures_dir=Path(args.figures_dir) if args.figures_dir else None,
        )
        for msg in res["findings"]:
            all_findings.append(f"[compiled] {msg}")
        skipped.extend(res["skipped"])
        crops = res.get("crops", [])
        st = res["stats"]
        summary = (
            f"{st['pages']} pages, {st['headings']} headings, "
            f"{st['figures']} figures, {st['refs']} refs, {st['words']} words"
        )

    for finding in all_findings:
        print("FINDING:", finding)
    for note in skipped:
        print("SKIPPED:", note)

    print(f"{len(all_findings)} findings ({summary})")
    if args.sheet and not args.static_only and Path(args.sheet).is_file():
        print(f"CONTACT SHEET: {Path(args.sheet).resolve()}")
    for crop in crops:
        print(f"FIGURE: {crop.resolve()}")
    return 1 if all_findings else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

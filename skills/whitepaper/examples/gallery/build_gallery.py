#!/usr/bin/env python3
"""Build all whitepaper examples and gallery PDFs cleanly into an output directory.

Stages source files under ``<out-dir>/_stage`` so compiling the examples and
generating Tier-3 Python Type 42 vector PDFs never dirties the skill directory.

Usage:
    python3 examples/gallery/build_gallery.py --out-dir /tmp/whitepaper-gallery
    python3 examples/gallery/build_gallery.py --out-dir /tmp/whitepaper-gallery --only vol1 vol4
    python3 examples/gallery/build_gallery.py --out-dir /tmp/whitepaper-gallery --check
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

GALLERY_DIR = Path(__file__).resolve().parent
SKILL_DIR = GALLERY_DIR.parents[1]

# Targets: short-name -> (relative .typ path inside skill dir, required Python generator or None)
TARGETS: dict[str, tuple[str, str | None]] = {
    "quorum-whitepaper": ("examples/quorum-whitepaper.typ", None),
    "classic-latex-preprint": ("examples/registers/classic-latex-preprint.typ", None),
    "two-column-research-letter": ("examples/registers/two-column-research-letter.typ", None),
    "modern-lab-whitepaper": ("examples/registers/modern-lab-whitepaper.typ", None),
    "formal-technical-letter": ("examples/registers/formal-technical-letter.typ", None),
    "00-gallery-index": ("examples/gallery/00-gallery-index.typ", None),
    "two-col-gallery": ("examples/gallery/two-col-gallery.typ", "gen_twocol_figs.py"),
    "vol1": ("examples/gallery/vol1-comparisons-distributions.typ", "gen_vol1_figs.py"),
    "vol2": ("examples/gallery/vol2-scaling-tradeoffs-matrices.typ", "gen_vol2_figs.py"),
    "vol3": ("examples/gallery/vol3-systems-ml-architectures.typ", None),
    "vol4": ("examples/gallery/vol4-math-tables-editorial.typ", "gen_vol4_figs.py"),
}


def _stage_sources(stage_dir: Path) -> None:
    """Copy source-only skill resources and examples into a clean staging tree."""
    if stage_dir.exists():
        shutil.rmtree(stage_dir)
    ignore = shutil.ignore_patterns("__pycache__", "*.pyc", "*.pdf", "*.png", ".DS_Store")
    shutil.copytree(SKILL_DIR / "resources", stage_dir / "resources", ignore=ignore)
    shutil.copytree(SKILL_DIR / "examples", stage_dir / "examples", ignore=ignore)


def _run_generator(stage_dir: Path, script_name: str, fig_dir: Path) -> None:
    """Invoke a Tier-3 Matplotlib PDF generator via uv (or current python fallback)."""
    script_path = stage_dir / "examples" / "gallery" / script_name
    uv = shutil.which("uv")
    if uv:
        cmd = [
            uv, "run", "--no-project",
            "--with", "matplotlib", "--with", "numpy", "--with", "scipy",
            "python3", str(script_path), "--out-dir", str(fig_dir),
        ]
    else:
        cmd = [sys.executable, str(script_path), "--out-dir", str(fig_dir)]
    print(f"[gen] {script_name} -> {fig_dir}")
    subprocess.run(cmd, check=True)


def _compile_typst(stage_dir: Path, rel_typ: str, out_pdf: Path) -> None:
    """Compile a staged .typ file into out_pdf using typst compile."""
    typ_path = stage_dir / rel_typ
    cmd = ["typst", "compile", "--root", str(stage_dir), str(typ_path), str(out_pdf)]
    print(f"[typst] {rel_typ} -> {out_pdf.name}")
    subprocess.run(cmd, check=True)


def _run_checker(stage_dir: Path, rel_typ: str, audit_dir: Path, name: str) -> None:
    """Run check_whitepaper.py against a staged .typ file."""
    checker = SKILL_DIR / "scripts" / "check_whitepaper.py"
    typ_path = stage_dir / rel_typ
    sheet = audit_dir / f"sheet-{name}.png"
    figs = audit_dir / f"figs-{name}"
    uv = shutil.which("uv")
    base = [uv, "run", "--no-project", "--script", str(checker)] if uv else [sys.executable, str(checker)]
    cmd = [*base, str(typ_path), "--sheet", str(sheet), "--figures-dir", str(figs)]
    print(f"[check] {rel_typ}")
    subprocess.run(cmd, check=True, cwd=str(stage_dir))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Build whitepaper skill examples and visualization gallery PDFs into --out-dir.",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=Path("/tmp/whitepaper-gallery"),
        help="Destination directory for compiled PDFs and staging tree (default: /tmp/whitepaper-gallery)",
    )
    parser.add_argument(
        "--only",
        nargs="+",
        choices=list(TARGETS.keys()),
        help="Optional subset of targets to build (default: all 11 targets)",
    )
    parser.add_argument(
        "--skip-python",
        action="store_true",
        help="Skip regenerating Python Tier-3 PDFs (reuse existing staged figures)",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Run scripts/check_whitepaper.py on every built target",
    )
    parser.add_argument(
        "--keep-stage",
        action="store_true",
        help="Keep <out-dir>/_stage after compilation (useful for inspecting generated figures)",
    )
    args = parser.parse_args(argv)

    selected = args.only or list(TARGETS.keys())
    out_dir = args.out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    stage_dir = out_dir / "_stage"
    fig_dir = stage_dir / "examples" / "gallery" / "figures"

    if not args.skip_python or not stage_dir.exists():
        _stage_sources(stage_dir)
    fig_dir.mkdir(parents=True, exist_ok=True)

    # 1. Run required Tier-3 Python figure generators (deduplicated)
    if not args.skip_python:
        seen_gens: set[str] = set()
        for name in selected:
            _, gen = TARGETS[name]
            if gen and gen not in seen_gens:
                seen_gens.add(gen)
                _run_generator(stage_dir, gen, fig_dir)

    # 2. Compile all requested Typst documents
    audit_dir = out_dir / "audit"
    if args.check:
        audit_dir.mkdir(parents=True, exist_ok=True)

    for name in selected:
        rel_typ, _ = TARGETS[name]
        stem = Path(rel_typ).stem
        out_pdf = out_dir / f"{stem}.pdf"
        _compile_typst(stage_dir, rel_typ, out_pdf)
        if args.check:
            _run_checker(stage_dir, rel_typ, audit_dir, name)

    if not args.keep_stage and stage_dir.exists():
        shutil.rmtree(stage_dir)

    print(f"Built {len(selected)} PDFs cleanly in {out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

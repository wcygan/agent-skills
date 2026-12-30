"""Apply whitepaper design tokens from tokens.json to external Matplotlib figures.

Use this helper when generating Tier 3 external vector figures (SVG or PDF)
from Python so charts render at exact 1:1 column width with matching fonts,
text sizes, stroke weights, and colorblind-safe series colors.

Example:
    from figure_style import apply_style, figure_size, load_tokens

    tokens = load_tokens("path/to/tokens.json")
    apply_style(tokens)
    fig, ax = plt.subplots(figsize=figure_size(tokens, span="single"), layout="constrained")
    ...
    fig.savefig("figures/latency.svg")  # bbox_inches="tight" would change the width
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

DEFAULT_TOKENS_PATH = Path(__file__).with_name("tokens.json")


def load_tokens(path: str | Path | None = None) -> dict[str, Any]:
    """Load the shared tokens.json file."""
    target = Path(path) if path is not None else DEFAULT_TOKENS_PATH
    return json.loads(target.read_text(encoding="utf-8"))


def figure_size(
    tokens: dict[str, Any],
    *,
    span: str = "single",
    height_in: float | None = None,
) -> tuple[float, float]:
    """Return exact (width, height) in inches matching Typst's column width.

    span: "single" (1-col whitepaper/preprint), "two-col" (single column in a
          2-col paper), or "full" (full-width spanning float).
    """
    geom = tokens["geometry_in"]
    widths = {
        "single": geom["single_col_width"],
        "two-col": geom["two_col_width"],
        "full": geom["full_span_width"],
    }
    if span not in widths:
        raise ValueError(f"Unknown span {span!r}; expected one of {tuple(widths)}")
    default_h = geom["two_col_fig_height"] if span == "two-col" else geom["default_fig_height"]
    return (float(widths[span]), float(height_in if height_in is not None else default_h))


def rc_params(tokens: dict[str, Any], *, font_family: str = "serif") -> dict[str, Any]:
    """Build a Matplotlib rcParams dict aligned to tokens.json."""
    pal = tokens["palette"]
    typo = tokens["typography"]
    st = tokens["strokes_pt"]
    return {
        "figure.facecolor": pal["paper"],
        "axes.facecolor": pal["paper"],
        "savefig.facecolor": pal["paper"],
        "savefig.transparent": False,
        "savefig.dpi": 300,
        "svg.fonttype": "none",  # Keep text as selectable vector text in SVG
        "pdf.fonttype": 42,      # Embed TrueType fonts cleanly in PDF
        "font.family": font_family,
        "font.serif": typo["serif_whitepaper"],
        "font.sans-serif": typo["sans"],
        "font.monospace": typo["mono"],
        "font.size": typo["figure_label_pt"],
        "axes.titlesize": typo["caption_pt"],
        "axes.labelsize": typo["figure_label_pt"],
        "xtick.labelsize": typo["figure_tick_pt"],
        "ytick.labelsize": typo["figure_tick_pt"],
        "legend.fontsize": typo["figure_tick_pt"],
        "text.color": pal["ink"],
        "axes.labelcolor": pal["ink"],
        "axes.edgecolor": pal["muted"],
        "xtick.color": pal["muted"],
        "ytick.color": pal["muted"],
        "axes.linewidth": st["axis"],
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "axes.axisbelow": True,
        "grid.color": pal["rule"],
        "grid.linewidth": st["grid"],
        "grid.linestyle": "-",
        "grid.alpha": 0.65,
        "lines.linewidth": st["series"],
        "legend.frameon": False,
    }


def apply_style(tokens: dict[str, Any] | None = None, *, font_family: str = "serif") -> dict[str, Any]:
    """Apply rcParams and series color cycle directly to matplotlib."""
    import matplotlib as mpl
    from cycler import cycler

    tok = tokens if tokens is not None else load_tokens()
    params = rc_params(tok, font_family=font_family)
    params["axes.prop_cycle"] = cycler(color=tok["series"])
    mpl.rcParams.update(params)
    return params

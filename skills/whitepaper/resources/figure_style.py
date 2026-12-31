"""Apply whitepaper design tokens from tokens.json to external Matplotlib figures.

Use this helper when generating Tier 3 external vector figures (PDF or SVG)
from Python so charts render at exact 1:1 column width with matching serif/math
typography (``STIXGeneral`` with zero ``findfont`` fallbacks), 4-tier stroke
weights, Type 42 embedded fonts, and colorblind-/grayscale-safe palettes.

Example:
    from figure_style import (
        apply_style, figure_size, load_tokens,
        label_panels, halo_effect, despine_offset,
        add_zoom_inset, raincloud, get_cmap,
    )

    tokens = load_tokens("resources/tokens.json")
    apply_style(tokens)
    fig, ax = plt.subplots(
        figsize=figure_size(tokens, span="single", height_in=2.6),
        layout="constrained",
    )
    ...
    fig.savefig("figures/latency.pdf")  # Do NOT pass bbox_inches="tight"
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Mapping, Sequence

DEFAULT_TOKENS_PATH = Path(__file__).with_name("tokens.json")

# Perceptually uniform Crameri-aligned default stops (used if tokens.json omits them).
DEFAULT_SEQUENTIAL_STOPS = ["#f7f4ea", "#dfb67e", "#7d8854", "#285d6c", "#0f2954"]
DEFAULT_DIVERGING_STOPS = ["#1d4f91", "#8fb3d9", "#f7f6f2", "#df9a78", "#9a3412"]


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


def rc_params(
    tokens: dict[str, Any],
    *,
    font_family: str = "serif",
    math_fontset: str | None = None,
) -> dict[str, Any]:
    """Build a Matplotlib rcParams dict aligned to tokens.json.

    Uses Matplotlib's bundled ``STIXGeneral`` for serif/math parity with Typst's
    embedded Libertinus Serif / New Computer Modern so figures compile without
    silent ``findfont`` fallbacks on systems where Typst fonts are not installed
    in OS font directories. Pass ``math_fontset="cm"`` for classic Computer
    Modern math in LaTeX-style preprints.
    """
    pal = tokens["palette"]
    typo = tokens["typography"]
    st = tokens["strokes_pt"]
    resolved_math = (
        math_fontset
        if math_fontset is not None
        else ("stix" if font_family == "serif" else "dejavusans")
    )
    return {
        "figure.facecolor": pal["paper"],
        "axes.facecolor": pal["paper"],
        "savefig.facecolor": pal["paper"],
        "savefig.transparent": False,
        "savefig.dpi": 300,
        "svg.fonttype": "none",  # Keep text as selectable vector text in SVG
        "pdf.fonttype": 42,      # Embed TrueType fonts cleanly in PDF
        "ps.fonttype": 42,       # Embed TrueType fonts cleanly in EPS/PS
        "font.family": font_family,
        "font.serif": ["STIXGeneral", "DejaVu Serif"],
        "font.sans-serif": ["DejaVu Sans", "Helvetica Neue", "Arial"],
        "font.monospace": ["DejaVu Sans Mono"],
        "mathtext.fontset": resolved_math,
        "font.size": typo["figure_label_pt"],
        "axes.titlesize": typo["figure_label_pt"] + 0.5,
        "axes.titlelocation": "left",
        "axes.titleweight": "bold",
        "axes.titlepad": 5.0,
        "axes.labelsize": typo["figure_label_pt"],
        "xtick.labelsize": typo["figure_tick_pt"],
        "ytick.labelsize": typo["figure_tick_pt"],
        "legend.fontsize": typo["figure_tick_pt"],
        "text.color": pal["ink"],
        "axes.labelcolor": pal["ink"],
        "axes.edgecolor": pal["muted"],
        "xtick.color": pal["muted"],
        "ytick.color": pal["muted"],
        "xtick.labelcolor": pal["muted"],
        "ytick.labelcolor": pal["muted"],
        "xtick.direction": "out",
        "ytick.direction": "out",
        "xtick.major.size": 3.0,
        "ytick.major.size": 3.0,
        "xtick.major.width": st["axis"],
        "ytick.major.width": st["axis"],
        "xtick.major.pad": 3.0,
        "ytick.major.pad": 3.0,
        "axes.linewidth": st["axis"],
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "axes.grid.axis": "y",
        "axes.axisbelow": True,
        "grid.color": pal["rule"],
        "grid.linewidth": st["grid"],
        "grid.linestyle": "-",
        "grid.alpha": 0.55,
        "lines.linewidth": st["series"],
        "lines.solid_capstyle": "round",
        "legend.frameon": False,
        "legend.handlelength": 1.6,
        "figure.constrained_layout.h_pad": 0.06,
        "figure.constrained_layout.w_pad": 0.06,
    }


def apply_style(
    tokens: dict[str, Any] | None = None,
    *,
    font_family: str = "serif",
    math_fontset: str | None = None,
) -> dict[str, Any]:
    """Apply rcParams and series color cycle directly to matplotlib."""
    import matplotlib as mpl
    from cycler import cycler

    tok = tokens if tokens is not None else load_tokens()
    params = rc_params(tok, font_family=font_family, math_fontset=math_fontset)
    params["axes.prop_cycle"] = cycler(color=tok["series"])
    mpl.rcParams.update(params)
    return params


def get_cmap(
    tokens: dict[str, Any] | None = None,
    kind: str = "sequential",
    *,
    reverse: bool = False,
):
    """Build a perceptually uniform Crameri-aligned ``LinearSegmentedColormap``.

    ``kind``: ``"sequential"`` (batlow-aligned) or ``"diverging"`` (vik-aligned).
    """
    from matplotlib.colors import LinearSegmentedColormap

    tok = tokens if tokens is not None else {}
    if kind == "sequential":
        stops = list(tok.get("sequential_stops", DEFAULT_SEQUENTIAL_STOPS))
    elif kind == "diverging":
        stops = list(tok.get("diverging_stops", DEFAULT_DIVERGING_STOPS))
    else:
        raise ValueError(f"Unknown colormap kind {kind!r}; expected 'sequential' or 'diverging'")
    if reverse:
        stops = list(reversed(stops))
    name = f"whitepaper_{kind}{'_r' if reverse else ''}"
    return LinearSegmentedColormap.from_list(name, stops, N=256)


def halo_effect(tokens: dict[str, Any] | None = None, lw: float = 2.6) -> list[Any]:
    """Return a paper-colored stroke casing ``path_effects`` list for crisp labels/lines."""
    import matplotlib.patheffects as pe

    paper = tokens["palette"]["paper"] if tokens is not None else "#ffffff"
    return [pe.withStroke(linewidth=lw, foreground=paper)]


def despine_offset(ax, offset_pt: float = 5.0, trim: bool = False) -> None:
    """Apply Tufte/Rougier outward-offset spines with optional tick-bound trimming."""
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    for side in ("left", "bottom"):
        if ax.spines[side].get_visible():
            ax.spines[side].set_position(("outward", offset_pt))

    if trim:
        if ax.spines["bottom"].get_visible():
            xmin, xmax = sorted(ax.get_xlim())
            xticks = [t for t in ax.get_xticks() if xmin - 1e-9 <= t <= xmax + 1e-9]
            if len(xticks) >= 2:
                ax.spines["bottom"].set_bounds(xticks[0], xticks[-1])
        if ax.spines["left"].get_visible():
            ymin, ymax = sorted(ax.get_ylim())
            yticks = [t for t in ax.get_yticks() if ymin - 1e-9 <= t <= ymax + 1e-9]
            if len(yticks) >= 2:
                ax.spines["left"].set_bounds(yticks[0], yticks[-1])


def label_panels(
    fig,
    axs: Mapping[str, Any] | Sequence[Any] | Any,
    style: str = "paren",
    dx_pt: float = -24.0,
    dy_pt: float = 6.0,
    *,
    tokens: dict[str, Any] | None = None,
    fontsize: float = 8.5,
) -> None:
    """Place physical-offset panel labels (``(a)``, ``a``, or ``A``) and align axis labels."""
    import matplotlib.transforms as mtransforms
    import numpy as np

    if isinstance(axs, Mapping):
        items = list(axs.items())
    else:
        flat = list(np.ravel(axs))
        items = [(chr(ord("a") + i), ax) for i, ax in enumerate(flat)]

    ink = tokens["palette"]["ink"] if tokens is not None else "#161a1d"
    trans_offset = mtransforms.ScaledTranslation(
        dx_pt / 72.0, dy_pt / 72.0, fig.dpi_scale_trans
    )

    for key, ax in items:
        letter = str(key).strip("() ")
        if style == "paren":
            tag = f"({letter.lower()})"
        elif style == "nature":
            tag = letter.lower()
        elif style == "science":
            tag = letter.upper()
        else:
            raise ValueError(f"Unknown panel label style {style!r}")

        ax.text(
            0.0,
            1.0,
            tag,
            transform=ax.transAxes + trans_offset,
            fontsize=fontsize,
            fontweight="bold",
            va="bottom",
            ha="left",
            color=ink,
        )

    fig.align_ylabels()
    fig.align_xlabels()


def add_zoom_inset(
    ax,
    bounds: Sequence[float],
    xlim: tuple[float, float],
    ylim: tuple[float, float],
    connectors: Sequence[int] = (0, 3),
    tokens: dict[str, Any] | None = None,
):
    """Add an opaque zoom inset axes with pruned, non-crossing connector lines.

    ``bounds``: ``[x0, y0, width, height]`` in parent axes fraction coordinates.
    ``connectors``: subset of corner indices ``(0, 1, 2, 3)`` to keep visible.
    Returns ``(axins, indicator)``.
    """
    tok = tokens if tokens is not None else load_tokens()
    pal = tok["palette"]

    axins = ax.inset_axes(list(bounds), zorder=6)
    axins.set_facecolor(pal["paper"])
    axins.set_xlim(*xlim)
    axins.set_ylim(*ylim)
    axins.grid(False)
    for sp in axins.spines.values():
        sp.set_visible(True)
        sp.set_edgecolor(pal["muted"])
        sp.set_linewidth(0.55)
    axins.tick_params(
        labelsize=max(6.2, tok["typography"]["figure_tick_pt"] - 1.0),
        length=2.2,
        width=0.5,
        pad=2.0,
        colors=pal["muted"],
    )

    indicator = ax.indicate_inset_zoom(
        axins,
        edgecolor=pal["muted"],
        alpha=0.85,
        linewidth=0.6,
        zorder=5,
    )
    conns = indicator.connectors if hasattr(indicator, "connectors") else indicator[1]
    keep = set(connectors)
    for idx, conn in enumerate(conns):
        conn.set_visible(idx in keep)
        if idx in keep:
            conn.set_linewidth(0.55)
            conn.set_alpha(0.75)

    return axins, indicator


def raincloud(
    ax,
    groups: Sequence[Sequence[float]],
    labels: Sequence[str],
    tokens: dict[str, Any],
    seed: int = 42,
    *,
    colors: Sequence[str] | None = None,
    highlight: int | None = 0,
    slo: tuple[float, str] | None = None,
    compact: bool = False,
) -> dict[str, Any]:
    """Draw horizontal raincloud plots: half-KDE cloud + median/IQR box + jittered rain.

    Groups are plotted top-to-bottom in the order passed so the first group sits
    at the top of the panel. Requires ``numpy`` and ``scipy``.
    """
    import matplotlib.patches as mpatches
    import numpy as np
    from scipy.stats import gaussian_kde

    pal = tokens["palette"]
    st = tokens["strokes_pt"]
    series = list(colors) if colors is not None else list(tokens["series"])
    n_groups = len(groups)
    positions = np.arange(n_groups, dtype=float)[::-1]

    ax.grid(False)
    ax.grid(True, axis="x", color=pal["rule"], linewidth=st["grid"], alpha=0.55)
    ax.set_axisbelow(True)

    stats_summary: list[dict[str, float]] = []
    for i, (raw_vals, y0) in enumerate(zip(groups, positions)):
        vals = np.asarray(raw_vals, dtype=float)
        color = series[i % len(series)]
        is_focus = highlight is None or i == highlight
        alpha_cloud = 0.30 if is_focus else 0.18
        alpha_rain = 0.36 if is_focus else 0.24
        lw_cloud = 1.15 if is_focus else 0.85

        lo, hi = float(np.min(vals)), float(np.max(vals))
        kde = gaussian_kde(vals)
        xs = np.linspace(lo, hi, 220)
        dens = kde(xs)
        dens_scaled = (dens / np.max(dens)) * 0.36
        base_y = y0 + 0.06
        ax.fill_between(
            xs,
            base_y,
            base_y + dens_scaled,
            color=color,
            alpha=alpha_cloud,
            linewidth=0,
            zorder=3,
        )
        ax.plot(xs, base_y + dens_scaled, color=color, linewidth=lw_cloud, zorder=3.2)
        ax.plot([lo, hi], [base_y, base_y], color=color, linewidth=0.45, alpha=0.55, zorder=3.1)

        q05, q25, q50, q75, q95, q99 = np.percentile(vals, [5, 25, 50, 75, 95, 99])
        stats_summary.append(
            {"q05": q05, "q25": q25, "q50": q50, "q75": q75, "q95": q95, "q99": q99}
        )
        box_y = y0 - 0.055
        box_h = 0.115
        ax.plot(
            [q05, q95],
            [box_y, box_y],
            color=pal["ink"] if is_focus else pal["muted"],
            linewidth=0.85,
            zorder=4,
        )
        ax.add_patch(
            mpatches.Rectangle(
                (q25, box_y - box_h / 2),
                q75 - q25,
                box_h,
                facecolor=pal["paper"],
                edgecolor=color,
                linewidth=0.95 if is_focus else 0.8,
                zorder=4.2,
            )
        )
        ax.plot(
            [q50, q50],
            [box_y - box_h / 2, box_y + box_h / 2],
            color=color,
            linewidth=1.8 if is_focus else 1.4,
            solid_capstyle="butt",
            zorder=4.5,
        )

        rng = np.random.default_rng(seed + i * 97)
        jitter = rng.uniform(-0.33, -0.155, size=len(vals))
        ax.scatter(
            vals,
            y0 + jitter,
            s=3.2 if compact else 4.2,
            color=color,
            alpha=alpha_rain,
            edgecolors="none",
            rasterized=(len(vals) > 2500),
            zorder=2.5,
        )

    ax.set_yticks(positions)
    ax.set_yticklabels(labels)
    for tick_idx, tick_lbl in enumerate(ax.get_yticklabels()):
        if highlight is not None and tick_idx == highlight:
            tick_lbl.set_fontweight("bold")
        tick_lbl.set_color(pal["ink"])

    ax.set_ylim(-0.52, n_groups - 0.42)
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0, pad=4.0 if compact else 6.0)

    if slo is not None:
        slo_x, slo_text = slo
        ax.axvline(
            slo_x,
            color=pal["warn"],
            linewidth=st["diagram"],
            linestyle="--",
            zorder=5,
        )
        ax.text(
            slo_x + (1.8 if compact else 2.2),
            n_groups - 0.46,
            slo_text,
            color=pal["warn"],
            fontsize=max(
                6.4,
                tokens["typography"]["figure_tick_pt"] - (0.6 if compact else 0.2),
            ),
            fontweight="bold",
            va="top",
            ha="left",
            path_effects=halo_effect(tokens, lw=2.4),
            zorder=6,
        )

    return {"positions": positions, "stats": stats_summary}

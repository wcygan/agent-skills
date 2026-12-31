"""Generate exact 1:1 column-width Type 42 vector PDF figures for the Visual Gallery.

Run from inside ``viz-gallery/``:
    uv run --no-project --with matplotlib --with numpy --with scipy python3 gen_gallery_figs.py
"""
from __future__ import annotations

import argparse
import sys
import warnings
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent
RESOURCES = Path(__file__).resolve().parents[2] / "resources"
sys.path.insert(0, str(RESOURCES))

from figure_style import (  # noqa: E402
    add_zoom_inset,
    apply_style,
    despine_offset,
    figure_size,
    get_cmap,
    halo_effect,
    label_panels,
    load_tokens,
    raincloud,
)

OUT_DIR = ROOT / "figures"


def _sample_consensus_latencies(n: int = 1000, seed: int = 2026) -> list[np.ndarray]:
    """Generate realistic geo-replicated consensus commit latencies (ms) for 4 protocols."""
    rng = np.random.default_rng(seed)

    # 1. Quorum Pacing: tight unimodal distribution well inside 75 ms SLO.
    paced = np.clip(rng.lognormal(mean=np.log(28.0), sigma=0.21, size=n), 14.0, 66.0)

    # 2. Adaptive Batch: moderate spread with light upper tail brushing 75 ms.
    adapt = np.clip(rng.lognormal(mean=np.log(41.5), sigma=0.24, size=n), 20.0, 94.0)

    # 3. Static Leader: bimodal (fast path + 22% cross-region straggler mode).
    n_fast = int(n * 0.78)
    n_slow = n - n_fast
    static = np.concatenate([
        rng.normal(loc=46.0, scale=7.0, size=n_fast),
        rng.normal(loc=86.5, scale=9.5, size=n_slow),
    ])
    static = np.clip(static, 24.0, 126.0)

    # 4. Uncapped Raft: heavy right-skewed tail breaching 75 ms SLO frequently.
    raft = np.clip(rng.lognormal(mean=np.log(58.0), sigma=0.35, size=n), 26.0, 152.0)

    return [paced, adapt, static, raft]


def make_rainclouds(tokens: dict) -> None:
    """Generate single-column (6.1x2.55) and two-column (3.35x2.15) raincloud PDFs."""
    groups = _sample_consensus_latencies(n=1000, seed=2026)
    pal = tokens["palette"]
    # Color order: focal accent blue, teal, purple, rust/warn
    colors = [tokens["series"][0], tokens["series"][2], tokens["series"][3], tokens["series"][1]]

    # --- 1. Single-column (6.1 x 2.55 in) ---
    fig, ax = plt.subplots(
        figsize=figure_size(tokens, span="single", height_in=2.55),
        layout="constrained",
    )
    labels_full = ["Quorum Pacing", "Adaptive Batch", "Static Leader", "Uncapped Raft"]
    res = raincloud(
        ax,
        groups,
        labels_full,
        tokens,
        seed=42,
        colors=colors,
        highlight=0,
        slo=(75.0, "75 ms SLO"),
        compact=False,
    )
    ax.set_xlim(12, 188)
    ax.set_xticks([25, 50, 75, 100, 125, 150])
    ax.set_xlabel("Commit latency (ms)")
    ax.spines["bottom"].set_bounds(25, 150)

    # Right-margin tabular median / P99 callout column (clean separation from data).
    ax.text(
        186,
        len(groups) - 0.48,
        "med / p99",
        fontsize=6.8,
        color=pal["muted"],
        ha="right",
        va="top",
        fontstyle="italic",
    )
    for idx, (y0, st_row) in enumerate(zip(res["positions"], res["stats"])):
        ax.text(
            186,
            y0 - 0.04,
            f"{st_row['q50']:.1f} / {st_row['q99']:.1f} ms",
            fontsize=7.1,
            fontweight="bold" if idx == 0 else "regular",
            color=colors[idx] if idx == 0 else pal["muted"],
            ha="right",
            va="center",
        )

    out_single = OUT_DIR / "raincloud_single.pdf"
    fig.savefig(out_single)
    plt.close(fig)

    # --- 2. Two-column (3.35 x 2.15 in) ---
    fig, ax = plt.subplots(
        figsize=figure_size(tokens, span="two-col", height_in=2.15),
        layout="constrained",
    )
    labels_compact = ["Quorum\nPacing", "Adaptive\nBatch", "Static\nLeader", "Uncapped\nRaft"]
    raincloud(
        ax,
        groups,
        labels_compact,
        tokens,
        seed=42,
        colors=colors,
        highlight=0,
        slo=(75.0, "75 ms SLO"),
        compact=True,
    )
    ax.set_xlim(12, 158)
    ax.set_xticks([25, 50, 75, 100, 125, 150])
    ax.tick_params(axis="x", labelsize=6.8)
    ax.tick_params(axis="y", labelsize=6.8)
    ax.set_xlabel("Commit latency (ms)", fontsize=7.4)
    ax.spines["bottom"].set_bounds(25, 150)

    out_twocol = OUT_DIR / "raincloud_twocol.pdf"
    fig.savefig(out_twocol)
    plt.close(fig)


def make_zoom_inset(tokens: dict) -> None:
    """Generate single-column (6.1x2.55) crossover curves with zoom inset, offset spines & halos."""
    pal = tokens["palette"]
    s_cols = tokens["series"]
    halo = halo_effect(tokens, lw=2.6)

    x = np.linspace(10.0, 90.0, 320)
    # Smooth realistic queueing curves with a subtle crossover between Paced & Adaptive at ~46.5k ops/s.
    y_paced = 23.0 + 0.16 * (x - 10.0) + 0.0045 * np.maximum(0.0, x - 35.0) ** 2 + 2.5 * np.exp((x - 86.0) / 10.0)
    y_adapt = 18.5 + 0.24 * (x - 10.0) + 0.0220 * np.maximum(0.0, x - 40.0) ** 2 + 5.0 * np.exp((x - 82.0) / 9.5)
    y_static = 27.0 + 0.34 * (x - 10.0) + 0.0360 * np.maximum(0.0, x - 32.0) ** 2
    y_raft = 32.0 + 0.48 * (x - 10.0) + 0.0560 * np.maximum(0.0, x - 28.0) ** 2

    # Find exact crossover between Quorum Pacing and Adaptive Batch
    diff = y_adapt - y_paced
    cross_idx = int(np.argmin(np.abs(diff[x > 25.0]))) + int(np.sum(x <= 25.0))
    cx, cy = float(x[cross_idx]), float(y_paced[cross_idx])

    fig, ax = plt.subplots(
        figsize=figure_size(tokens, span="single", height_in=2.55),
        layout="constrained",
    )

    series_spec = [
        ("Uncapped Raft", y_raft, s_cols[1], ":", 1.15, 2.2),
        ("Static Leader", y_static, s_cols[3], "-.", 1.15, 2.4),
        ("Adaptive Batch", y_adapt, s_cols[2], "--", 1.25, 3.0),
        ("Quorum Pacing", y_paced, s_cols[0], "-", 1.85, 4.0),
    ]

    for name, yv, col, ls, lw, zo in series_spec:
        pe_list = halo_effect(tokens, lw=3.2) if name == "Quorum Pacing" else None
        ax.plot(x, yv, color=col, linestyle=ls, linewidth=lw, zorder=zo, path_effects=pe_list)

    # SLO reference line — label placed in open right margin aligned with series labels
    ax.axhline(75.0, color=pal["warn"], linestyle="--", linewidth=0.8, alpha=0.85, zorder=1.5)
    ax.text(
        91.6,
        75.0,
        "75 ms SLO",
        fontsize=7.1,
        color=pal["warn"],
        fontweight="bold",
        va="center",
        ha="left",
        path_effects=halo,
        zorder=5,
    )

    ax.set_xlim(10, 108)
    ax.set_ylim(10, 175)
    ax.set_xticks([10, 25, 40, 55, 70, 85])
    ax.set_yticks([25, 50, 75, 100, 125, 150, 175])
    ax.set_xlabel("Offered throughput (k ops/s)")
    # Horizontal y-title above top tick (Tufte / editorial craft)
    ax.set_title("P99 commit latency (ms)", loc="left", fontsize=8.0, fontweight="bold", color=pal["ink"], pad=6)
    despine_offset(ax, offset_pt=4.5, trim=True)

    # Clean direct curve labels (zero collisions): top-exiting curves sit at their own exit x;
    # right-exiting curves sit in the right margin.
    x_raft_exit = float(x[np.argmin(np.abs(y_raft - 172.0))])
    x_static_exit = float(x[np.argmin(np.abs(y_static - 172.0))])
    ax.text(
        x_raft_exit - 3.8,
        169.0,
        "Uncapped Raft",
        fontsize=7.3,
        color=s_cols[1],
        va="top",
        ha="right",
        path_effects=halo,
        zorder=5,
    )
    ax.text(
        x_static_exit + 1.5,
        169.0,
        "Static Leader",
        fontsize=7.3,
        color=s_cols[3],
        va="top",
        ha="left",
        path_effects=halo,
        zorder=5,
    )
    ax.text(
        91.6,
        float(y_adapt[-1]),
        "Adaptive Batch",
        fontsize=7.3,
        color=s_cols[2],
        va="center",
        ha="left",
        path_effects=halo,
        zorder=5,
    )
    ax.text(
        91.6,
        float(y_paced[-1]),
        "Quorum Pacing",
        fontsize=7.3,
        fontweight="bold",
        color=s_cols[0],
        va="center",
        ha="left",
        path_effects=halo,
        zorder=5,
    )

    # Zoomed callout inset placed in the open upper-left region above the curves.
    axins, _ = add_zoom_inset(
        ax,
        bounds=[0.07, 0.50, 0.34, 0.45],
        xlim=(32.0, 58.0),
        ylim=(23.0, 44.0),
        connectors=(0, 3),
        tokens=tokens,
    )
    for name, yv, col, ls, lw, zo in series_spec[1:]:  # plot relevant curves in inset
        axins.plot(x, yv, color=col, linestyle=ls, linewidth=lw * 0.9, zorder=zo)
    axins.scatter([cx], [cy], s=18, color=pal["ink"], edgecolor=pal["paper"], linewidth=0.7, zorder=7)
    axins.annotate(
        f"Crossover\n{cx:.0f}k ops/s",
        xy=(cx, cy),
        xytext=(51.2, 40.4),
        fontsize=6.6,
        color=pal["ink"],
        va="center",
        ha="center",
        path_effects=halo_effect(tokens, lw=2.2),
        arrowprops=dict(
            arrowstyle="-",
            color=pal["muted"],
            linewidth=0.55,
            shrinkA=2,
            shrinkB=3,
            connectionstyle="arc3,rad=-0.12",
        ),
        zorder=8,
    )
    axins.set_xticks([35, 45, 55])
    axins.set_yticks([25, 35, 42])

    out = OUT_DIR / "zoom_inset_single.pdf"
    fig.savefig(out)
    plt.close(fig)


def _build_ccdf_contour_figure(tokens: dict, *, span: str, height_in: float, out_path: Path) -> None:
    """Build dual-panel (a)/(b) Log-CCDF + 2D P99.9 operating-envelope contour composite."""
    pal = tokens["palette"]
    s_cols = tokens["series"]
    halo = halo_effect(tokens, lw=2.5)
    is_full = span == "full"

    fig, axs = plt.subplot_mosaic(
        [["a", "b"]],
        figsize=figure_size(tokens, span=span, height_in=height_in),
        gridspec_kw={"width_ratios": [1.02, 1.12]},
        layout="constrained",
    )

    # ---------------- Panel (a): Log-scale Tail CCDF (n = 200,000 ops/curve) ----------------
    ax_a = axs["a"]
    rng = np.random.default_rng(777)
    n_ops = 200_000

    ccdf_models = [
        ("Quorum Pacing", rng.lognormal(np.log(28.0), 0.21, n_ops), s_cols[0], "-", 1.75, 4.0),
        ("Adaptive Batch", rng.lognormal(np.log(40.0), 0.25, n_ops), s_cols[2], "--", 1.15, 3.0),
        (
            "Static Leader",
            np.concatenate([
                rng.lognormal(np.log(44.0), 0.18, int(n_ops * 0.85)),
                rng.lognormal(np.log(82.0), 0.20, int(n_ops * 0.15)),
            ]),
            s_cols[3],
            "-.",
            1.15,
            2.5,
        ),
        ("Uncapped Raft", rng.lognormal(np.log(55.0), 0.34, n_ops), s_cols[1], ":", 1.2, 2.0),
    ]

    # Sample logarithmically-spaced quantile indices for smooth lightweight vector curves
    q_probs = np.concatenate([
        np.linspace(0.0, 0.98, 120, endpoint=False),
        1.0 - np.geomspace(2e-2, 5e-5, 180),
    ])
    ccdf_y = 1.0 - q_probs

    for name, samples, col, ls, lw, zo in ccdf_models:
        xs = np.quantile(samples, q_probs)
        ax_a.plot(xs, ccdf_y, color=col, linestyle=ls, linewidth=lw, zorder=zo)

    ax_a.set_yscale("log")
    ax_a.set_xlim(15, 175)
    ax_a.set_ylim(1e-4, 1.05)
    ax_a.set_xticks([25, 50, 75, 100, 125, 150])
    ax_a.set_yticks([1.0, 1e-1, 1e-2, 1e-3, 1e-4])
    ax_a.set_xlabel("Commit latency (ms)")
    ax_a.set_ylabel("Tail probability $P(L > x)$")
    ax_a.set_title("Tail latency CCDF", pad=5)
    ax_a.grid(True, axis="y", color=pal["rule"], linewidth=0.35, alpha=0.55)
    ax_a.grid(False, axis="x")

    # P99 & P99.9 quantile guide labels
    for y_ref, lbl in [(1e-2, "P99"), (1e-3, "P99.9")]:
        ax_a.axhline(y_ref, color=pal["rule"], linestyle=":", linewidth=0.65, zorder=1)
        ax_a.text(
            173,
            y_ref * 1.15,
            lbl,
            fontsize=6.5,
            color=pal["muted"],
            ha="right",
            va="bottom",
            path_effects=halo_effect(tokens, lw=2.0),
        )

    # 75 ms SLO line
    ax_a.axvline(75.0, color=pal["warn"], linestyle="--", linewidth=0.8, zorder=1.8)
    ax_a.text(
        77.5,
        0.55,
        "75 ms SLO",
        fontsize=6.6,
        color=pal["warn"],
        fontweight="bold",
        va="center",
        ha="left",
        path_effects=halo,
        zorder=5,
    )

    # Clean direct annotations positioned in open space around each curve
    ax_a.text(
        50.0, 5.2e-4, "Quorum\nPacing",
        fontsize=6.8, fontweight="bold", color=s_cols[0], ha="right", va="center",
        path_effects=halo, zorder=6,
    )
    ax_a.annotate(
        "Adaptive",
        xy=(82.5, 2.5e-3), xytext=(94.0, 3.8e-4),
        fontsize=6.7, color=s_cols[2], ha="left", va="center",
        path_effects=halo,
        arrowprops=dict(arrowstyle="-", color=s_cols[2], lw=0.55, shrinkA=1, shrinkB=2),
        zorder=6,
    )
    ax_a.annotate(
        "Static",
        xy=(136.0, 8.5e-4), xytext=(126.0, 2.2e-4),
        fontsize=6.7, color=s_cols[3], ha="right", va="center",
        path_effects=halo,
        arrowprops=dict(arrowstyle="-", color=s_cols[3], lw=0.55, shrinkA=1, shrinkB=2),
        zorder=6,
    )
    ax_a.annotate(
        "Uncapped\nRaft",
        xy=(121.0, 1.1e-2), xytext=(135.0, 3.8e-2),
        fontsize=6.7, color=s_cols[1], ha="left", va="bottom",
        path_effects=halo,
        arrowprops=dict(arrowstyle="-", color=s_cols[1], lw=0.55, shrinkA=1, shrinkB=2),
        zorder=6,
    )

    # ---------------- Panel (b): 2D P99.9 Operating Envelope Contour Map ----------------
    ax_b = axs["b"]
    load = np.linspace(10.0, 80.0, 140)      # k ops/s
    jitter = np.linspace(2.0, 20.0, 140)     # WAN RTT jitter sigma (ms)
    L, J = np.meshgrid(load, jitter)

    # Smooth monotone physical model of P99.9 latency (ms), spanning ~30 to ~138 ms
    Z = (
        20.0
        + 0.42 * L
        + 1.95 * J
        + 0.0085 * np.maximum(0.0, L - 22.0) ** 2
        + 0.017 * L * J
    )

    # Light-to-dark Crameri batlow ramp from tokens.json: calm cream at low latency -> deep navy at overload.
    cmap = get_cmap(tokens, kind="sequential", reverse=False)
    levels_fill = np.linspace(25.0, 145.0, 25)
    cf = ax_b.contourf(L, J, Z, levels=levels_fill, cmap=cmap, extend="max", alpha=0.92)

    iso_levels = [45, 60, 95, 115]
    cs = ax_b.contour(L, J, Z, levels=iso_levels, colors="#161a1d", linewidths=0.55, alpha=0.55)
    # Highlight 75 ms SLO contour boundary prominently with white casing + warn dash
    cs_slo = ax_b.contour(L, J, Z, levels=[75], colors=[pal["warn"]], linewidths=1.45, linestyles="--")
    for coll in cs_slo.collections if hasattr(cs_slo, "collections") else [cs_slo]:
        coll.set_path_effects(halo_effect(tokens, lw=2.6))

    # Manually place one label per contour level well inside the plot interior (exact contour match).
    manual_iso = [
        (20.0, 8.2),   # on 45 ms contour
        (33.0, 9.8),   # on 60 ms contour
        (56.0, 12.0),  # on 95 ms contour
        (67.5, 14.5),  # on 115 ms contour
    ]
    clbls = ax_b.clabel(
        cs,
        fmt="%d ms",
        inline=True,
        inline_spacing=3,
        fontsize=6.5,
        manual=manual_iso,
        colors=pal["ink"],
    )
    for t in clbls:
        t.set_path_effects(halo_effect(tokens, lw=2.2))

    clbl_slo = ax_b.clabel(
        cs_slo,
        fmt="75 ms SLO",
        inline=True,
        inline_spacing=4,
        fontsize=6.8,
        manual=[(45.0, 10.6)],
        colors=pal["warn"],
    )
    for t in clbl_slo:
        t.set_fontweight("bold")
        t.set_path_effects(halo_effect(tokens, lw=2.5))

    ax_b.set_xlim(10, 80)
    ax_b.set_ylim(2, 20)
    ax_b.set_xticks([10, 25, 40, 55, 70])
    ax_b.set_yticks([4, 8, 12, 16, 20])
    ax_b.set_xlabel("Offered throughput (k ops/s)")
    ax_b.set_ylabel("WAN RTT jitter $\\sigma$ (ms)")
    ax_b.set_title("P99.9 operating envelope (ms)", pad=5)
    ax_b.grid(False)
    for sp in ("top", "right"):
        ax_b.spines[sp].set_visible(True)
        ax_b.spines[sp].set_linewidth(0.45)
        ax_b.spines[sp].set_edgecolor(pal["rule"])

    cbar = fig.colorbar(cf, ax=ax_b, pad=0.025, aspect=22 if is_full else 20)
    cbar.set_ticks([40, 75, 110, 140])
    cbar.outline.set_linewidth(0.5)
    cbar.outline.set_edgecolor(pal["muted"])
    cbar.ax.tick_params(labelsize=6.8, length=2.4, width=0.5, pad=2.5)
    cbar.set_label("P99.9 (ms)", fontsize=7.2, labelpad=4)

    label_panels(fig, axs, style="paren", dx_pt=-22.0 if is_full else -20.0, dy_pt=4.5, tokens=tokens)

    fig.savefig(out_path)
    plt.close(fig)


def make_ccdf_contours(tokens: dict) -> None:
    """Generate single-column (6.1x2.55) and full-span (7.0x2.45) composite PDFs."""
    _build_ccdf_contour_figure(
        tokens, span="single", height_in=2.55, out_path=OUT_DIR / "ccdf_contour_single.pdf"
    )
    _build_ccdf_contour_figure(
        tokens, span="full", height_in=2.45, out_path=OUT_DIR / "ccdf_contour_full.pdf"
    )


def main(argv: list[str] | None = None) -> None:
    global OUT_DIR
    parser = argparse.ArgumentParser(description="Generate two-column gallery Type 42 vector PDFs.")
    parser.add_argument("--out-dir", type=Path, default=ROOT / "figures", help="Output directory for PDFs")
    args = parser.parse_args(argv)
    OUT_DIR = args.out_dir
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    tokens = load_tokens()
    apply_style(tokens)

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        make_rainclouds(tokens)
        make_zoom_inset(tokens)
        make_ccdf_contours(tokens)

    findfont_warns = [w for w in caught if "findfont" in str(w.message).lower()]
    if findfont_warns:
        for w in findfont_warns:
            print(f"[WARN] {w.message}", file=sys.stderr)
        raise SystemExit(1)

    for pdf in sorted(OUT_DIR.glob("*.pdf")):
        print(f"generated: {pdf.name} ({pdf.stat().st_size:,} bytes)")
    if caught:
        print(f"non-findfont warnings: {len(caught)}")
        for w in caught:
            print(f"  - {w.category.__name__}: {w.message}")


if __name__ == "__main__":
    main()

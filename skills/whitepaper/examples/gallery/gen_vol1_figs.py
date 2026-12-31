"""Generate the 3 Tier-3 exact-width Type 42 vector PDFs for Volume 1:
  1. figures/bump_ranks.pdf      (6.10 in x 2.50 in) — Sigmoidal Bump Chart (PchipInterpolator)
  2. figures/ridgeline_load.pdf  (6.10 in x 2.70 in) — 6-Load Overlapping KDE Ridgeline / Joyplot
  3. figures/qq_beeswarm.pdf     (6.10 in x 2.50 in) — Dual-Panel Q-Q Diagnostic + Half-Violin/Beeswarm

Run from inside `vol1/`:
    uv run --no-project --with matplotlib --with numpy --with scipy python3 gen_vol1_figs.py
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.stats import gaussian_kde, norm

ROOT = Path(__file__).resolve().parent
RESOURCES = Path(__file__).resolve().parents[2] / "resources"
sys.path.insert(0, str(RESOURCES))

from figure_style import (
    apply_style,
    despine_offset,
    figure_size,
    get_cmap,
    halo_effect,
    label_panels,
    load_tokens,
)

FIG_DIR = ROOT / "figures"


def make_bump_chart(tokens: dict) -> Path:
    """Figure 10: Sigmoidal Bump Chart across 6 evaluation quarters (6.10 x 2.50 in)."""
    pal = tokens["palette"]
    series = tokens["series"]
    fig, ax = plt.subplots(
        figsize=figure_size(tokens, span="single", height_in=2.50),
        layout="constrained",
    )

    quarters = ["Q1 '25", "Q2 '25", "Q3 '25", "Q4 '25", "Q1 '26", "Q2 '26"]
    xs = np.arange(len(quarters), dtype=float)
    x_fine = np.linspace(xs[0], xs[-1], 320)

    # Ranks 1 (best, top) through 6 (bottom) across 6 quarters
    models = [
        ("Paced-Quorum",  [5, 4, 2, 2, 1, 1], pal["accent"], True,  "-",  "o"),
        ("Hedged-Raft",   [2, 2, 3, 1, 2, 2], series[2],     False, "--", "s"),
        ("EPaxos-Opt",    [1, 1, 1, 3, 3, 3], series[3],     False, "-.", "^"),
        ("Batch-Raft",    [3, 3, 4, 4, 4, 4], series[4],     False, ":",  "D"),
        ("Raft-Sync",     [4, 5, 5, 5, 6, 5], series[1],     False, "--", "v"),
        ("Paxos-WAN",     [6, 6, 6, 6, 5, 6], "#8c96a0",     False, ":",  "P"),
    ]

    ax.grid(False)
    for qx in xs:
        ax.axvline(qx, color=pal["rule"], linewidth=0.45, alpha=0.55, zorder=1)

    # Draw non-focus trajectories first, then focal trajectory on top with white halo casing
    for pass_focus in (False, True):
        for name, ranks, col, is_focus, ls, mk in models:
            if is_focus != pass_focus:
                continue
            y_pts = np.asarray(ranks, dtype=float)
            interp = PchipInterpolator(xs, y_pts)
            y_smooth = interp(x_fine)

            lw = 2.25 if is_focus else 1.25
            alpha = 1.0 if is_focus else 0.78
            z_base = 5 if is_focus else 3

            # White casing under curves so crossings stay razor-clean
            ax.plot(
                x_fine, y_smooth,
                color=pal["paper"],
                linewidth=lw + 2.2,
                solid_capstyle="round",
                zorder=z_base - 0.1,
            )
            ax.plot(
                x_fine, y_smooth,
                color=col,
                linewidth=lw,
                linestyle=ls,
                alpha=alpha,
                solid_capstyle="round",
                zorder=z_base,
            )
            ax.scatter(
                xs, y_pts,
                s=34 if is_focus else 20,
                color=col,
                marker=mk,
                edgecolors=pal["paper"],
                linewidths=0.9,
                alpha=alpha,
                zorder=z_base + 0.5,
            )

            # Direct left and right rank labels
            weight = "bold" if is_focus else "normal"
            txt_col = col if is_focus else pal["ink"]
            ax.text(
                xs[0] - 0.16, y_pts[0],
                f"{name}  #{int(y_pts[0])}",
                ha="right", va="center",
                fontsize=7.3 if is_focus else 7.0,
                fontweight=weight,
                color=txt_col,
                zorder=6,
            )
            ax.text(
                xs[-1] + 0.16, y_pts[-1],
                f"#{int(y_pts[-1])}  {name}",
                ha="left", va="center",
                fontsize=7.3 if is_focus else 7.0,
                fontweight=weight,
                color=txt_col,
                zorder=6,
            )

    ax.set_xlim(-1.42, len(quarters) - 1 + 1.42)
    ax.set_ylim(6.55, 0.45)  # Rank 1 at top
    ax.set_xticks(xs)
    ax.set_xticklabels(quarters)
    ax.set_yticks([])
    for sp in ("top", "right", "left"):
        ax.spines[sp].set_visible(False)
    ax.spines["bottom"].set_color(pal["muted"])
    ax.spines["bottom"].set_bounds(xs[0], xs[-1])
    ax.set_title("Quarterly P99.9 Latency Rank Trajectories (Rank 1 = Lowest Tail)", pad=7.0)

    out = FIG_DIR / "bump_ranks.pdf"
    fig.savefig(out)
    plt.close(fig)
    return out


def make_ridgeline(tokens: dict) -> Path:
    """Figure 11: 6-Load Overlapping KDE Ridgeline / Joyplot (6.10 x 2.70 in)."""
    pal = tokens["palette"]
    st = tokens["strokes_pt"]
    cmap = get_cmap(tokens, "sequential")

    fig, ax = plt.subplots(
        figsize=figure_size(tokens, span="single", height_in=2.70),
        layout="constrained",
    )

    rng = np.random.default_rng(2026)
    loads = [10, 20, 30, 40, 50, 60]
    x_grid = np.linspace(12.0, 142.0, 420)
    dy = 0.85  # Vertical spacing between ridges (with intentional gentle overlap)
    ridge_scale = 1.28

    ax.grid(False)
    ax.grid(True, axis="x", color=pal["rule"], linewidth=st["grid"], alpha=0.55)
    ax.set_axisbelow(True)

    # Generate realistic latency distributions showing bimodal tail emergence at >= 40k ops/s
    specs = [
        # (load_kops, main_mean, main_sd, tail_weight, tail_mean, tail_sd)
        (10, 26.0, 4.2, 0.03, 52.0,  6.0),
        (20, 30.5, 4.8, 0.06, 61.0,  7.5),
        (30, 35.8, 5.5, 0.12, 72.0,  8.5),
        (40, 41.2, 6.4, 0.22, 86.0,  9.5),
        (50, 47.0, 7.2, 0.34, 99.0, 10.5),
        (60, 53.5, 8.0, 0.45, 111.0, 11.2),
    ]

    n_rows = len(specs)
    # Top row = 10k, bottom row = 60k so viewer reads increasing load downward
    # Draw top-to-bottom with increasing zorder so lower ridges cleanly overlap upper tails
    for idx, (load, m1, s1, w2, m2, s2) in enumerate(specs):
        y_base = (n_rows - 1 - idx) * dy
        n_samp = 2500
        n_tail = int(n_samp * w2)
        s_main = rng.normal(m1, s1, n_samp - n_tail)
        s_tail = rng.normal(m2, s2, n_tail)
        vals = np.clip(np.concatenate([s_main, s_tail]), 14.0, 140.0)
        p99 = float(np.percentile(vals, 99))

        kde = gaussian_kde(vals, bw_method=0.28)
        dens = kde(x_grid)
        dens_norm = dens / np.max(dens) * ridge_scale

        # Color mapped smoothly along Crameri batlow-aligned ramp
        col = cmap(0.18 + 0.72 * (idx / (n_rows - 1)))
        z = 2 + idx * 1.2

        # Opaque paper mask below ridge so overlapping curves never bleed through
        ax.fill_between(
            x_grid, y_base, y_base + dens_norm,
            color=pal["paper"], linewidth=0, zorder=z,
        )
        ax.fill_between(
            x_grid, y_base, y_base + dens_norm,
            color=col, alpha=0.58, linewidth=0, zorder=z + 0.1,
        )
        # White halo rim + crisp colored top contour
        ax.plot(
            x_grid, y_base + dens_norm,
            color=pal["paper"], linewidth=2.2, zorder=z + 0.2,
        )
        ax.plot(
            x_grid, y_base + dens_norm,
            color=col, linewidth=1.15, zorder=z + 0.3,
        )
        ax.plot(
            [x_grid[0], x_grid[-1]], [y_base, y_base],
            color=pal["rule"], linewidth=0.55, zorder=z + 0.35,
        )

        # Left load label & right P99 callout
        is_high = load >= 50
        ax.text(
            x_grid[0] - 2.2, y_base + 0.08,
            f"{load}k ops/s",
            ha="right", va="bottom",
            fontsize=7.3,
            fontweight="bold" if is_high else "normal",
            color=pal["ink"],
            zorder=20,
        )
        ax.text(
            x_grid[-1] + 2.0, y_base + 0.08,
            f"P99: {p99:.0f} ms",
            ha="left", va="bottom",
            fontsize=7.0,
            fontweight="bold" if is_high else "normal",
            color=pal["warn"] if p99 > 75.0 else pal["muted"],
            zorder=20,
        )

    # 75 ms SLO dashed reference line spanning all ridges
    slo_x = 75.0
    ax.axvline(slo_x, color=pal["warn"], linewidth=st["diagram"], linestyle="--", zorder=18)
    ax.text(
        slo_x + 1.8, (n_rows - 1) * dy + ridge_scale * 0.92,
        "75 ms SLO",
        color=pal["warn"],
        fontsize=7.2,
        fontweight="bold",
        ha="left", va="top",
        path_effects=halo_effect(tokens, lw=2.5),
        zorder=22,
    )

    # Subtle callout in open whitespace above the 20k flat tail, pointing to bimodal hump at 60k ops/s
    ax.annotate(
        "Bimodal tail hump\n(queueing + GC stalls)",
        xy=(111.0, 0.52),
        xytext=(113.0, 3.62),
        ha="center", va="bottom",
        fontsize=6.9,
        color=pal["ink"],
        bbox=dict(boxstyle="round,pad=0.25", facecolor=pal["paper"], edgecolor="none", alpha=0.92),
        arrowprops=dict(arrowstyle="-|>", color=pal["muted"], lw=0.75, connectionstyle="arc3,rad=-0.10"),
        zorder=25,
    )

    ax.set_xlim(12.0, 142.0)
    ax.set_ylim(-0.18, (n_rows - 1) * dy + ridge_scale + 0.25)
    ax.set_xlabel("Commit Latency (ms)")
    ax.set_yticks([])
    for sp in ("top", "right", "left"):
        ax.spines[sp].set_visible(False)
    ax.spines["bottom"].set_color(pal["muted"])
    ax.set_title("Latency Density Evolution Across Offered Load (10k–60k ops/s)", pad=6.0)
    # Expand xlim slightly to enclose the left/right text cleanly while trimming bottom spine
    ax.set_xlim(-5.0, 162.0)
    ax.spines["bottom"].set_bounds(20.0, 140.0)
    ax.set_xticks([20, 40, 60, 80, 100, 120, 140])

    out = FIG_DIR / "ridgeline_load.pdf"
    fig.savefig(out)
    plt.close(fig)
    return out


def _beeswarm_offsets(vals: np.ndarray, bin_width: float, dot_step: float, max_dx: float) -> np.ndarray:
    """Deterministic greedy 1D beeswarm horizontal packing (non-overlapping points)."""
    order = np.argsort(vals)
    xs = np.zeros(len(vals), dtype=float)
    placed_y: list[float] = []
    placed_x: list[float] = []

    for idx in order:
        y = float(vals[idx])
        # Find nearby already-placed points in y
        candidates = [0.0]
        for k in range(1, 25):
            d = k * dot_step
            if d > max_dx:
                break
            candidates.append(d)
        chosen = 0.0
        for cand in candidates:
            ok = True
            for py, px in zip(placed_y, placed_x):
                if abs(y - py) < bin_width and abs(cand - px) < dot_step * 0.92:
                    ok = False
                    break
            if ok:
                chosen = cand
                break
        xs[idx] = chosen
        placed_y.append(y)
        placed_x.append(chosen)
    return xs


def make_qq_beeswarm(tokens: dict) -> Path:
    """Figure 12: Dual-Panel Q-Q Tail Diagnostic + Half-Violin/Beeswarm (6.10 x 2.50 in)."""
    pal = tokens["palette"]
    series = tokens["series"]
    st = tokens["strokes_pt"]

    fig, (ax_qq, ax_bs) = plt.subplots(
        1, 2,
        figsize=figure_size(tokens, span="single", height_in=2.50),
        gridspec_kw={"width_ratios": [1.0, 1.15]},
        layout="constrained",
    )

    rng = np.random.default_rng(77)

    # --- Panel (a): Normal Q-Q Tail Diagnostic ---
    n_qq = 220
    # Paced-Quorum: near-Gaussian with mild right skew
    paced_samp = np.sort(rng.normal(32.0, 7.2, n_qq) + rng.exponential(2.2, n_qq))
    # Raft-Sync: heavy right tail (mixture with straggler pauses)
    raft_core = rng.normal(42.0, 10.5, int(n_qq * 0.84))
    raft_tail = rng.lognormal(mean=4.48, sigma=0.25, size=n_qq - len(raft_core))
    raft_samp = np.sort(np.concatenate([raft_core, raft_tail]))

    probs = (np.arange(1, n_qq + 1) - 0.5) / n_qq
    z_theo = norm.ppf(probs)
    # Standardize each sample by its robust median & IQR-scaled SD so deviations appear in sigma units
    def robust_z(arr: np.ndarray) -> np.ndarray:
        med = np.median(arr)
        iqr_sd = (np.percentile(arr, 75) - np.percentile(arr, 25)) / 1.349
        return (arr - med) / iqr_sd

    z_paced = robust_z(paced_samp)
    z_raft = robust_z(raft_samp)

    # 45-degree Gaussian reference line
    ref_line = np.linspace(-2.8, 3.0, 60)
    ax_qq.plot(ref_line, ref_line, color=pal["muted"], linewidth=0.9, linestyle="--", zorder=2)

    # Subsample slightly in dense middle while keeping all upper-tail points sharp
    ax_qq.scatter(
        z_raft, z_raft * 0 + z_raft, alpha=0.0,
    )
    ax_qq.scatter(
        z_theo, z_raft,
        s=11, color=series[1], marker="s", alpha=0.68, edgecolors="none",
        zorder=3, label="Raft-Sync",
    )
    ax_qq.scatter(
        z_theo, z_paced,
        s=12, color=pal["accent"], marker="o", alpha=0.82, edgecolors="none",
        zorder=4, label="Paced-Quorum",
    )

    ax_qq.text(
        0.95, 5.15, "Raft-Sync\n(heavy tail)",
        color=series[1], fontsize=7.0, fontweight="bold", ha="right", va="top",
        path_effects=halo_effect(tokens, lw=2.4), zorder=6,
    )
    ax_qq.text(
        2.78, 1.35, "Paced-Quorum",
        color=pal["accent"], fontsize=7.0, fontweight="bold", ha="right", va="top",
        path_effects=halo_effect(tokens, lw=2.4), zorder=6,
    )
    ax_qq.text(
        0.15, -1.85, "Gaussian 45° ref",
        color=pal["muted"], fontsize=6.6, style="italic", ha="left", va="center",
        path_effects=halo_effect(tokens, lw=2.0), zorder=6,
    )

    ax_qq.set_xlim(-2.85, 2.95)
    ax_qq.set_ylim(-2.8, 6.25)
    ax_qq.set_xlabel("Theoretical Normal Quantile ($z$)")
    ax_qq.set_ylabel("Empirical Robust Quantile ($z$)")
    ax_qq.set_title("Normal Q-Q Tail Diagnostic")
    despine_offset(ax_qq, offset_pt=4.0, trim=False)

    # --- Panel (b): Half-Violin + Deterministic Beeswarm ---
    n_bs = 70
    g_raft = np.clip(
        np.concatenate([rng.normal(46.0, 9.5, 56), rng.normal(94.0, 11.0, 14)]),
        22.0, 124.0,
    )
    g_hedged = np.clip(
        np.concatenate([rng.normal(35.0, 6.8, 63), rng.normal(66.0, 7.0, 7)]),
        18.0, 90.0,
    )
    g_paced = np.clip(rng.normal(27.5, 5.8, n_bs), 14.0, 56.0)

    bs_groups = [
        ("Raft-Sync",    g_raft,   series[1],     False),
        ("Hedged-Raft",  g_hedged, series[2],     False),
        ("Paced-Quorum", g_paced,  pal["accent"], True),
    ]

    for idx, (lbl, vals, col, is_focus) in enumerate(bs_groups):
        xc = float(idx)
        # Left half-KDE violin
        ys = np.linspace(float(np.min(vals)) - 2.0, float(np.max(vals)) + 2.0, 180)
        dens = gaussian_kde(vals, bw_method=0.35)(ys)
        w_kde = dens / np.max(dens) * 0.34
        ax_bs.fill_betweenx(
            ys, xc - w_kde - 0.03, xc - 0.03,
            color=col, alpha=0.28 if is_focus else 0.18, linewidth=0, zorder=2.5,
        )
        ax_bs.plot(
            xc - w_kde - 0.03, ys,
            color=col, linewidth=1.1 if is_focus else 0.85, zorder=3,
        )
        ax_bs.plot(
            [xc - 0.03, xc - 0.03], [ys[0], ys[-1]],
            color=col, linewidth=0.45, alpha=0.55, zorder=2.8,
        )

        # IQR bar + median dot along center spine
        q25, q50, q75 = np.percentile(vals, [25, 50, 75])
        ax_bs.plot([xc - 0.03, xc - 0.03], [q25, q75], color=pal["ink"], linewidth=2.2, zorder=4)
        ax_bs.scatter([xc - 0.03], [q50], s=18, color=pal["paper"], edgecolors=pal["ink"], linewidths=1.0, zorder=4.5)

        # Right beeswarm (packed raw observations)
        dx = _beeswarm_offsets(vals, bin_width=3.6, dot_step=0.052, max_dx=0.36)
        ax_bs.scatter(
            xc + 0.04 + dx, vals,
            s=8.5, color=col, alpha=0.72 if is_focus else 0.56,
            edgecolors="none", zorder=3.5,
        )

    # 75 ms SLO horizontal dashed reference line
    ax_bs.axhline(75.0, color=pal["warn"], linewidth=st["diagram"], linestyle="--", zorder=4)
    ax_bs.text(
        2.42, 77.5, "75 ms SLO",
        color=pal["warn"], fontsize=6.9, fontweight="bold", ha="right", va="bottom",
        path_effects=halo_effect(tokens, lw=2.3), zorder=6,
    )

    ax_bs.set_xticks([0, 1, 2])
    ax_bs.set_xticklabels(["Raft-Sync", "Hedged-Raft", "Paced-Quorum"])
    for i, tl in enumerate(ax_bs.get_xticklabels()):
        if i == 2:
            tl.set_fontweight("bold")
            tl.set_color(pal["accent"])
    ax_bs.set_xlim(-0.50, 2.52)
    ax_bs.set_ylim(10.0, 130.0)
    ax_bs.set_ylabel("Commit Latency (ms)")
    ax_bs.set_title("Half-Violin + Beeswarm ($n = 70$/protocol)")
    despine_offset(ax_bs, offset_pt=4.0, trim=False)

    label_panels(fig, [ax_qq, ax_bs], style="paren", dx_pt=-22.0, dy_pt=6.0, tokens=tokens)

    out = FIG_DIR / "qq_beeswarm.pdf"
    fig.savefig(out)
    plt.close(fig)
    return out


def main(argv: list[str] | None = None) -> None:
    global FIG_DIR
    parser = argparse.ArgumentParser(description="Generate Volume 1 Type 42 vector PDFs.")
    parser.add_argument("--out-dir", type=Path, default=ROOT / "figures", help="Output directory for PDFs")
    args = parser.parse_args(argv)
    FIG_DIR = args.out_dir
    FIG_DIR.mkdir(parents=True, exist_ok=True)

    tokens = load_tokens()
    apply_style(tokens, font_family="serif")
    outputs = [
        make_bump_chart(tokens),
        make_ridgeline(tokens),
        make_qq_beeswarm(tokens),
    ]
    for p in outputs:
        print(f"Generated {p.name} ({p.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()

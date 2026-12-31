"""Generate all 10 exact-width (6.10 in) Type 42 vector PDFs for Volume 2.

Run from inside ``viz-compendium/vol2/``:
    uv run --no-project --with matplotlib --with numpy --with scipy python3 gen_vol2_figs.py
"""
from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent
RESOURCES = Path(__file__).resolve().parents[2] / "resources"
sys.path.insert(0, str(RESOURCES))

from figure_style import (  # noqa: E402
    apply_style,
    despine_offset,
    figure_size,
    get_cmap,
    halo_effect,
    label_panels,
    load_tokens,
)

OUT_DIR = ROOT / "figures"


# ---------------------------------------------------------------------------
# Fig 1: Log-Log Scaling Law & Chinchilla IsoFLOP Envelope
# ---------------------------------------------------------------------------
def make_fig01_scaling_isoflop(tokens: dict) -> None:
    pal = tokens["palette"]
    s_cols = tokens["series"]
    halo = halo_effect(tokens, lw=2.4)

    fig, axs = plt.subplot_mosaic(
        [["a", "b"]],
        figsize=figure_size(tokens, span="single", height_in=2.55),
        gridspec_kw={"width_ratios": [1.0, 1.05]},
        layout="constrained",
    )

    # Panel (a): Log-log power-law compute scaling with slope triangle alpha = -0.34
    ax_a = axs["a"]
    rng = np.random.default_rng(101)
    C_line = np.geomspace(1e18, 1e23, 200)
    alpha = 0.34
    A = 1.35 * (1e18 ** alpha)
    L_red = A * (C_line ** (-alpha))

    C_pts = np.geomspace(1.4e18, 6.5e22, 22)
    L_pts = A * (C_pts ** (-alpha)) * np.exp(rng.normal(0.0, 0.045, size=len(C_pts)))
    # Slightly suboptimal runs above frontier
    C_sub = np.geomspace(3e18, 4e22, 18)
    L_sub = A * (C_sub ** (-alpha)) * rng.uniform(1.08, 1.30, size=len(C_sub))

    ax_a.scatter(C_sub, L_sub, s=11, color=pal["rule"], edgecolors=pal["muted"], linewidths=0.35, zorder=2)
    ax_a.scatter(C_pts, L_pts, s=15, color=s_cols[0], edgecolors=pal["paper"], linewidths=0.45, zorder=4)
    ax_a.plot(C_line, L_red, color=s_cols[0], linewidth=1.6, zorder=3)

    # Geometric slope triangle cleanly below the fitted power law (generous margin from y-spine)
    c1, c2 = 2.5e19, 2.5e21
    y_top = A * (c1 ** (-alpha)) * 0.66
    y_bot = y_top * ((c2 / c1) ** (-alpha))
    ax_a.plot([c1, c1, c2, c1], [y_top, y_bot, y_bot, y_top], color=pal["ink"], linewidth=0.75, zorder=4)
    ax_a.text(
        np.sqrt(c1 * c2),
        y_bot * 0.80,
        "2 decades",
        fontsize=6.4,
        color=pal["muted"],
        ha="center",
        va="top",
        path_effects=halo,
    )
    ax_a.text(
        c1 * 0.76,
        np.sqrt(y_top * y_bot),
        "$\\alpha = -0.34$",
        fontsize=6.8,
        fontweight="bold",
        color=pal["ink"],
        ha="right",
        va="center",
        path_effects=halo,
    )
    ax_a.text(
        2.5e20,
        0.52,
        "Frontier fit",
        fontsize=6.8,
        fontweight="bold",
        color=s_cols[0],
        ha="left",
        va="bottom",
        path_effects=halo,
    )

    ax_a.set_xscale("log")
    ax_a.set_yscale("log")
    ax_a.set_xlim(8e17, 1.4e23)
    ax_a.set_ylim(0.020, 1.85)
    ax_a.set_xticks([1e18, 1e20, 1e22])
    ax_a.set_yticks([0.03, 0.1, 0.3, 1.0])
    ax_a.set_yticklabels(["0.03", "0.10", "0.30", "1.00"])
    ax_a.set_xlabel("Training compute $C$ (FLOPs)")
    ax_a.set_ylabel("Reducible loss $L - E$")
    ax_a.set_title("Compute scaling law", pad=5)
    ax_a.grid(True, which="major", axis="y", color=pal["rule"], linewidth=0.35, alpha=0.55)
    ax_a.grid(False, axis="x")

    # Panel (b): Chinchilla IsoFLOP U-curves + compute-optimal envelope
    ax_b = axs["b"]
    budgets = [
        (1e19, "$10^{19}$", 1.1e8, 2.74, s_cols[4], ":"),
        (1e20, "$10^{20}$", 3.5e8, 2.40, s_cols[3], "-."),
        (1e21, "$10^{21}$", 1.1e9, 2.13, s_cols[2], "--"),
        (1e22, "$10^{22}$", 3.5e9, 1.92, s_cols[0], "-"),
    ]
    opt_N, opt_L = [], []
    for C_val, lbl, n_opt, l_min, col, ls in budgets:
        # Symmetric U-curve in log10(N) around n_opt
        log_span = np.linspace(-0.78, 0.78, 80)
        Ns = n_opt * (10.0 ** log_span)
        Ls = l_min + 0.36 * (log_span ** 2) + 0.05 * (log_span ** 3)
        ax_b.plot(Ns, Ls, color=col, linestyle=ls, linewidth=1.35 if C_val == 1e22 else 1.1, zorder=3)
        opt_N.append(n_opt)
        opt_L.append(l_min)
        # Direct curve label on left tail for first 3 budgets, right tail for 10^22 (zero overlap)
        if C_val == 1e22:
            ax_b.text(
                Ns[-2],
                Ls[-2] + 0.04,
                lbl,
                fontsize=6.6,
                color=col,
                fontweight="bold",
                ha="center",
                va="bottom",
                path_effects=halo,
                zorder=5,
            )
        else:
            ax_b.text(
                Ns[3],
                Ls[3] + 0.03,
                lbl,
                fontsize=6.5,
                color=col,
                ha="center",
                va="bottom",
                path_effects=halo,
                zorder=5,
            )

    ax_b.plot(opt_N, opt_L, color=pal["warn"], linestyle="--", linewidth=1.25, zorder=4)
    ax_b.scatter(
        opt_N, opt_L, s=26, color=pal["warn"], edgecolor=pal["paper"], linewidth=0.65, zorder=5
    )
    ax_b.annotate(
        "Compute-optimal\n$N_{\\mathrm{opt}} \\propto C^{0.50}$",
        xy=(opt_N[2], opt_L[2]),
        xytext=(1.7e8, 1.88),
        fontsize=6.6,
        fontweight="bold",
        color=pal["warn"],
        ha="center",
        va="center",
        path_effects=halo,
        arrowprops=dict(arrowstyle="-", color=pal["warn"], lw=0.6, shrinkA=2, shrinkB=4, connectionstyle="arc3,rad=0.14"),
        zorder=6,
    )

    ax_b.set_xscale("log")
    ax_b.set_xlim(1.3e7, 2.8e10)
    ax_b.set_ylim(1.75, 3.12)
    ax_b.set_xticks([3e7, 3e8, 3e9, 2e10])
    ax_b.set_xticklabels(["30M", "300M", "3B", "20B"])
    ax_b.set_yticks([1.8, 2.1, 2.4, 2.7, 3.0])
    ax_b.set_xlabel("Model parameters $N$")
    ax_b.set_ylabel("Validation loss $L$")
    ax_b.set_title("IsoFLOP parameter envelope", pad=5)

    label_panels(fig, axs, style="paren", dx_pt=-20.0, dy_pt=4.5, tokens=tokens)
    fig.savefig(OUT_DIR / "fig01_scaling_isoflop.pdf")
    plt.close(fig)


# ---------------------------------------------------------------------------
# Fig 2: Roofline Performance Model
# ---------------------------------------------------------------------------
def make_fig02_roofline(tokens: dict) -> None:
    pal = tokens["palette"]
    s_cols = tokens["series"]
    halo = halo_effect(tokens, lw=2.4)

    fig, ax = plt.subplots(
        figsize=figure_size(tokens, span="single", height_in=2.55),
        layout="constrained",
    )

    bw = 3.35         # TB/s = TFLOP/s per (FLOP/byte)
    peak = 989.0      # FP16 Tensor Core TFLOP/s
    ridge = peak / bw # ~295.2 FLOPs/byte

    ai = np.geomspace(0.25, 1400.0, 400)
    roof = np.minimum(bw * ai, peak)

    ax.fill_between(ai, 1.0, roof, color=pal["accent_soft"], alpha=0.55, zorder=1)
    ax.plot(ai, roof, color=pal["ink"], linewidth=1.65, zorder=3)
    ax.plot([ridge, ridge], [1.0, peak], color=pal["muted"], linestyle=":", linewidth=0.8, zorder=2)
    ax.scatter([ridge], [peak], s=20, color=pal["ink"], zorder=4)

    # Roof labels
    ax.text(
        13.5,
        bw * 13.5 * 1.52,
        "HBM3e bandwidth ceiling (3.35 TB/s)",
        fontsize=6.9,
        fontweight="bold",
        color=pal["ink"],
        rotation=26.5,
        rotation_mode="anchor",
        ha="center",
        va="bottom",
        path_effects=halo,
        zorder=5,
    )
    ax.text(
        460.0,
        peak * 1.16,
        "FP16 Tensor peak: 989 TFLOP/s",
        fontsize=6.9,
        fontweight="bold",
        color=pal["ink"],
        ha="center",
        va="bottom",
        path_effects=halo,
        zorder=5,
    )
    ax.text(
        ridge * 1.10,
        2.6,
        f"Ridge\n{ridge:.0f} F/B",
        fontsize=6.6,
        color=pal["muted"],
        ha="left",
        va="bottom",
        path_effects=halo,
        zorder=5,
    )

    # Regime banners at bottom
    ax.text(12.0, 1.55, "Memory-bound regime", fontsize=6.7, fontstyle="italic", color=pal["muted"], ha="left")
    ax.text(680.0, 1.55, "Compute-bound", fontsize=6.7, fontstyle="italic", color=pal["muted"], ha="center")

    kernels = [
        # name, ai, tflops, color, marker, text_xy, ha, bold
        ("KV Decode", 1.1, 2.9, s_cols[1], "s", (0.38, 7.2), "left", False),
        ("RMSNorm", 3.1, 8.2, s_cols[3], "s", (0.45, 28.0), "left", False),
        ("SwiGLU", 14.0, 36.0, s_cols[2], "s", (24.0, 15.0), "left", False),
        ("FlashAttn-2", 132.0, 340.0, s_cols[0], "o", (12.0, 420.0), "left", True),
        ("Grouped GEMM", 370.0, 520.0, s_cols[2], "D", (125.0, 95.0), "center", False),
        ("Dense Prefill", 760.0, 815.0, s_cols[0], "o", (760.0, 260.0), "center", False),
    ]

    for name, kx, ky, col, mk, (tx, ty), ha, is_bold in kernels:
        ax.scatter(
            [kx], [ky],
            s=36 if is_bold else 24,
            marker=mk,
            color=col,
            edgecolor=pal["paper"],
            linewidth=0.75,
            zorder=6,
        )
        ax.annotate(
            f"{name} ({ky:.0f})" if ky >= 10 else f"{name} ({ky:.1f})",
            xy=(kx, ky),
            xytext=(tx, ty),
            fontsize=6.9,
            fontweight="bold" if is_bold else "regular",
            color=col if is_bold else pal["ink"],
            ha=ha,
            va="center",
            path_effects=halo,
            arrowprops=dict(arrowstyle="-", color=pal["muted"], lw=0.55, shrinkA=2, shrinkB=4),
            zorder=7,
        )

    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(0.3, 1400.0)
    ax.set_ylim(1.2, 1850.0)
    ax.set_xticks([0.5, 2, 8, 32, 128, 512])
    ax.set_xticklabels(["0.5", "2", "8", "32", "128", "512"])
    ax.set_yticks([2, 10, 50, 250, 1000])
    ax.set_yticklabels(["2", "10", "50", "250", "1,000"])
    ax.set_xlabel("Arithmetic intensity (FLOPs / byte)")
    ax.set_ylabel("Attained performance (TFLOP/s)")
    ax.set_title("H100 SXM FP16 roofline across inference & training kernels", pad=5)
    ax.grid(True, which="major", axis="y", color=pal["rule"], linewidth=0.35, alpha=0.5)
    ax.grid(False, axis="x")

    fig.savefig(OUT_DIR / "fig02_roofline.pdf")
    plt.close(fig)


# ---------------------------------------------------------------------------
# Fig 3: Broken-Axis / Split-Scale Comparison
# ---------------------------------------------------------------------------
def make_fig03_broken_axis(tokens: dict) -> None:
    pal = tokens["palette"]
    s_cols = tokens["series"]

    names = [
        "Quorum Pacing",
        "Adaptive Batch",
        "Hedged Read",
        "Static Leader",
        "Sync Raft",
        "Unmitigated GC Pause",
    ]
    vals = [24.8, 33.4, 39.1, 47.6, 54.2, 1420.0]
    y_pos = np.arange(len(names))[::-1]

    fig, (ax_l, ax_r) = plt.subplots(
        1, 2,
        sharey=True,
        figsize=figure_size(tokens, span="single", height_in=2.35),
        gridspec_kw={"width_ratios": [3.2, 1.15], "wspace": 0.05},
        layout="constrained",
    )

    bar_colors = [s_cols[0], pal["muted"], pal["muted"], pal["muted"], pal["muted"], pal["warn"]]
    bar_alphas = [1.0, 0.45, 0.45, 0.45, 0.45, 0.92]

    for ax in (ax_l, ax_r):
        ax.grid(False)
        ax.grid(True, axis="x", color=pal["rule"], linewidth=0.35, alpha=0.55)
        ax.set_axisbelow(True)
        for y, v, col, a in zip(y_pos, vals, bar_colors, bar_alphas):
            ax.barh(y, v, height=0.56, color=col, alpha=a, edgecolor="none", zorder=3)

    ax_l.set_xlim(0, 68)
    ax_r.set_xlim(1320, 1515)
    ax_l.set_xticks([0, 15, 30, 45, 60])
    ax_r.set_xticks([1350, 1420, 1490])
    ax_r.set_xticklabels(["1,350", "1,420", "1,490"])

    # Direct value labels
    for i, (y, v) in enumerate(zip(y_pos, vals)):
        if v < 100:
            ax_l.text(
                v + 1.2, y, f"{v:.1f} ms",
                fontsize=7.2,
                fontweight="bold" if i == 0 else "regular",
                color=s_cols[0] if i == 0 else pal["ink"],
                va="center", ha="left",
            )
        else:
            ax_r.text(
                v + 8.0, y, "1,420 ms",
                fontsize=7.3, fontweight="bold", color=pal["warn"],
                va="center", ha="left",
            )

    ax_l.set_yticks(y_pos)
    ax_l.set_yticklabels(names)
    for idx, lbl in enumerate(ax_l.get_yticklabels()):
        if idx in (0, 5):
            lbl.set_fontweight("bold")
            lbl.set_color(s_cols[0] if idx == 0 else pal["warn"])
        else:
            lbl.set_color(pal["ink"])
    ax_l.tick_params(axis="y", length=0, pad=5)
    ax_r.tick_params(axis="y", length=0, left=False)
    ax_l.spines["right"].set_visible(False)
    ax_r.spines["left"].set_visible(False)
    ax_l.spines["left"].set_linewidth(0.65)
    ax_l.set_ylim(-0.6, len(names) - 0.35)

    # Diagonal break slashes on bottom spine and across the broken outlier bar
    d_x, d_y = 0.015, 0.032
    kw = dict(transform=ax_l.transAxes, color=pal["muted"], clip_on=False, linewidth=0.9)
    ax_l.plot((1 - d_x, 1 + d_x), (-d_y, +d_y), **kw)
    kw_r = dict(transform=ax_r.transAxes, color=pal["muted"], clip_on=False, linewidth=0.9)
    d_xr = d_x * (3.2 / 1.15)
    ax_r.plot((-d_xr, +d_xr), (-d_y, +d_y), **kw_r)

    # Subtle break slashes across the interrupted outlier bar at y=0
    y_bar_frac = (0.0 - (-0.6)) / (len(names) - 0.35 - (-0.6))
    for offset in (-0.010, 0.010):
        ax_l.plot((1 - d_x, 1 + d_x), (y_bar_frac - 0.065 + offset, y_bar_frac + 0.065 + offset),
                  transform=ax_l.transAxes, color=pal["paper"], clip_on=False, linewidth=2.2, zorder=6)
        ax_l.plot((1 - d_x, 1 + d_x), (y_bar_frac - 0.065 + offset, y_bar_frac + 0.065 + offset),
                  transform=ax_l.transAxes, color=pal["warn"], clip_on=False, linewidth=0.85, zorder=7)

    fig.supxlabel("P99.9 commit latency (ms) — split linear axis", fontsize=8.0, color=pal["ink"])
    ax_l.set_title("Main operating scale (0–65 ms)", pad=5)
    ax_r.set_title("Outlier regime", pad=5)

    fig.savefig(OUT_DIR / "fig03_broken_axis.pdf")
    plt.close(fig)


# ---------------------------------------------------------------------------
# Fig 4: Joint 2D Hexbin + Marginal Densities (25,000 requests)
# ---------------------------------------------------------------------------
def make_fig04_hexbin_marginals(tokens: dict) -> None:
    pal = tokens["palette"]
    s_cols = tokens["series"]
    halo = halo_effect(tokens, lw=2.3)

    rng = np.random.default_rng(202604)
    n_main = 20_000
    n_burst = 5_000

    # Primary steady regime + secondary congestion knee plume (total = 25,000 points)
    q_main = np.clip(rng.gamma(shape=4.5, scale=5.5, size=n_main), 1.0, 72.0)
    lat_main = 18.0 + 0.55 * q_main + 0.014 * np.maximum(0.0, q_main - 22.0) ** 2 + rng.normal(0, 4.2, n_main)

    q_burst = np.clip(rng.normal(loc=54.0, scale=9.5, size=n_burst), 26.0, 79.0)
    lat_burst = 30.0 + 0.85 * q_burst + 0.022 * np.maximum(0.0, q_burst - 30.0) ** 2 + rng.normal(0, 9.0, n_burst)

    q = np.concatenate([q_main, q_burst])
    lat = np.clip(np.concatenate([lat_main, lat_burst]), 10.0, 148.0)

    fig, axs = plt.subplot_mosaic(
        [["top", ".", "."], ["main", "right", "cbar"]],
        figsize=figure_size(tokens, span="single", height_in=2.85),
        gridspec_kw={
            "width_ratios": [4.3, 0.95, 0.16],
            "height_ratios": [0.85, 3.6],
            "wspace": 0.04,
            "hspace": 0.04,
        },
        layout="constrained",
    )

    ax_m = axs["main"]
    ax_t = axs["top"]
    ax_r = axs["right"]
    ax_c = axs["cbar"]

    cmap = get_cmap(tokens, kind="sequential", reverse=False)
    hb = ax_m.hexbin(
        q, lat,
        gridsize=34,
        extent=(0, 80, 10, 150),
        cmap=cmap,
        bins="log",
        mincnt=2,
        linewidths=0.15,
        edgecolors="none",
        zorder=2,
    )
    ax_m.axhline(75.0, color=pal["warn"], linestyle="--", linewidth=0.85, zorder=4)
    ax_m.text(
        3.0, 78.5, "75 ms SLO",
        fontsize=6.9, fontweight="bold", color=pal["warn"],
        va="bottom", ha="left", path_effects=halo, zorder=5,
    )
    ax_m.annotate(
        "Congestion knee\n($n = 25{,}000$ ops)",
        xy=(52.0, 86.0),
        xytext=(10.0, 122.0),
        fontsize=6.9,
        color=pal["ink"],
        va="center",
        ha="left",
        path_effects=halo,
        arrowprops=dict(arrowstyle="-", color=pal["muted"], lw=0.6, shrinkA=2, shrinkB=4, connectionstyle="arc3,rad=-0.12"),
        zorder=6,
    )

    ax_m.set_xlim(0, 80)
    ax_m.set_ylim(10, 150)
    ax_m.set_xticks([0, 20, 40, 60, 80])
    ax_m.set_yticks([25, 50, 75, 100, 125, 150])
    ax_m.set_xlabel("In-flight queue depth (ops)")
    ax_m.set_ylabel("Commit latency (ms)")
    ax_m.grid(True, axis="y", color=pal["rule"], linewidth=0.3, alpha=0.45)

    # Top marginal histogram (queue depth)
    ax_t.hist(q, bins=32, range=(0, 80), color=pal["accent_soft"], edgecolor=s_cols[0], linewidth=0.7)
    ax_t.set_xlim(0, 80)
    ax_t.set_xticks([])
    ax_t.set_yticks([])
    ax_t.grid(False)
    for sp in ("top", "right", "left"):
        ax_t.spines[sp].set_visible(False)
    ax_t.set_title("Joint queue–latency density with marginal distributions", pad=4)

    # Right marginal histogram (latency)
    ax_r.hist(lat, bins=30, range=(10, 150), orientation="horizontal",
              color=pal["accent_soft"], edgecolor=s_cols[0], linewidth=0.7)
    ax_r.axhline(75.0, color=pal["warn"], linestyle="--", linewidth=0.75, alpha=0.8)
    ax_r.set_ylim(10, 150)
    ax_r.set_xticks([])
    ax_r.set_yticks([])
    ax_r.grid(False)
    for sp in ("top", "right", "bottom"):
        ax_r.spines[sp].set_visible(False)

    cbar = fig.colorbar(hb, cax=ax_c)
    cbar.outline.set_linewidth(0.5)
    cbar.outline.set_edgecolor(pal["muted"])
    cbar.ax.tick_params(labelsize=6.6, length=2.2, width=0.5, pad=2.0)
    cbar.set_label("$\\log_{10}(\\mathrm{count})$", fontsize=7.0, labelpad=3)

    fig.savefig(OUT_DIR / "fig04_hexbin_marginals.pdf")
    plt.close(fig)


# ---------------------------------------------------------------------------
# Fig 5: Annotated Needle-in-a-Haystack (NIAH) Retrieval Heatmap
# ---------------------------------------------------------------------------
def make_fig05_niah_heatmap(tokens: dict) -> None:
    pal = tokens["palette"]

    ctx_labels = ["4k", "8k", "16k", "32k", "64k", "128k", "256k", "512k"]
    depth_labels = ["0%", "20%", "40%", "60%", "80%", "100%"]

    # Realistic recall (%) matrix exhibiting mild "lost-in-the-middle" dip at 256k-512k
    M = np.array([
        [100, 100, 100, 100, 100,  99,  98,  95],
        [100, 100, 100,  99,  98,  96,  91,  84],
        [100, 100,  99,  98,  96,  92,  83,  72],
        [100, 100,  99,  97,  95,  90,  80,  68],
        [100, 100, 100,  99,  98,  95,  89,  81],
        [100, 100, 100, 100,  99,  98,  96,  93],
    ], dtype=float)

    fig, ax = plt.subplots(
        figsize=figure_size(tokens, span="single", height_in=2.45),
        layout="constrained",
    )

    # Higher recall = darker deep navy/teal; degradation = warm pale amber/cream
    cmap = get_cmap(tokens, kind="sequential", reverse=False)
    norm = plt.Normalize(vmin=62.0, vmax=100.0)
    im = ax.imshow(M, cmap=cmap, norm=norm, aspect="auto")

    # Crisp white cell borders
    ax.set_xticks(np.arange(len(ctx_labels)))
    ax.set_xticklabels(ctx_labels)
    ax.set_yticks(np.arange(len(depth_labels)))
    ax.set_yticklabels(depth_labels)
    ax.set_xticks(np.arange(-0.5, len(ctx_labels), 1), minor=True)
    ax.set_yticks(np.arange(-0.5, len(depth_labels), 1), minor=True)
    ax.grid(which="minor", color=pal["paper"], linestyle="-", linewidth=1.2)
    ax.grid(which="major", visible=False)
    ax.tick_params(which="minor", bottom=False, left=False)
    ax.tick_params(which="major", length=2.5, pad=3.0)

    for (r, c), val in np.ndenumerate(M):
        rgba = cmap(norm(val))
        lum = 0.2126 * rgba[0] + 0.7152 * rgba[1] + 0.0722 * rgba[2]
        txt_col = pal["paper"] if lum < 0.42 else pal["ink"]
        ax.text(
            c, r, f"{int(val)}",
            ha="center", va="center",
            fontsize=7.2,
            fontweight="bold" if val < 85 else "regular",
            color=txt_col,
        )

    for sp in ax.spines.values():
        sp.set_visible(True)
        sp.set_linewidth(0.5)
        sp.set_edgecolor(pal["rule"])

    ax.set_xlabel("Context window length (tokens)")
    ax.set_ylabel("Needle depth")
    ax.set_title("Needle-in-a-Haystack exact-match recall (%) across context and depth", pad=5)

    cbar = fig.colorbar(im, ax=ax, pad=0.025, aspect=20)
    cbar.set_ticks([65, 75, 85, 95, 100])
    cbar.outline.set_linewidth(0.5)
    cbar.outline.set_edgecolor(pal["muted"])
    cbar.ax.tick_params(labelsize=6.8, length=2.4, width=0.5, pad=2.5)
    cbar.set_label("Recall (%)", fontsize=7.2, labelpad=4)

    fig.savefig(OUT_DIR / "fig05_niah_heatmap.pdf")
    plt.close(fig)


# ---------------------------------------------------------------------------
# Fig 6: Diverging Lower-Triangle Correlation / Ablation Matrix
# ---------------------------------------------------------------------------
def make_fig06_corr_matrix(tokens: dict) -> None:
    pal = tokens["palette"]

    vars_lbl = [
        "P99 Lat.",
        "Queue Depth",
        "WAN Jitter",
        "Batch Size",
        "Hedge Rate",
        "CPU Util.",
        "Goodput",
    ]
    R = np.array([
        [ 1.00,  0.84,  0.71, -0.38, -0.62,  0.49, -0.76],
        [ 0.84,  1.00,  0.52, -0.24, -0.44,  0.67, -0.61],
        [ 0.71,  0.52,  1.00, -0.11,  0.34,  0.18, -0.53],
        [-0.38, -0.24, -0.11,  1.00,  0.29, -0.31,  0.58],
        [-0.62, -0.44,  0.34,  0.29,  1.00,  0.21,  0.47],
        [ 0.49,  0.67,  0.18, -0.31,  0.21,  1.00, -0.27],
        [-0.76, -0.61, -0.53,  0.58,  0.47, -0.27,  1.00],
    ], dtype=float)

    n = len(vars_lbl)
    mask = np.triu(np.ones((n, n), dtype=bool), k=0)
    R_masked = np.ma.array(R, mask=mask)

    fig, ax = plt.subplots(
        figsize=figure_size(tokens, span="single", height_in=2.75),
        layout="constrained",
    )

    cmap = get_cmap(tokens, kind="diverging", reverse=False)
    cmap.set_bad(color=pal["paper"])
    norm = plt.Normalize(vmin=-1.0, vmax=1.0)
    im = ax.imshow(R_masked, cmap=cmap, norm=norm, aspect="auto")

    # Draw subtle cell borders ONLY around lower-triangle cells
    for r in range(1, n):
        for c in range(r):
            rect = mpatches.Rectangle(
                (c - 0.5, r - 0.5), 1.0, 1.0,
                fill=False, edgecolor=pal["paper"], linewidth=1.3, zorder=3,
            )
            ax.add_patch(rect)
            val = R[r, c]
            rgba = cmap(norm(val))
            lum = 0.2126 * rgba[0] + 0.7152 * rgba[1] + 0.0722 * rgba[2]
            txt_col = pal["paper"] if lum < 0.48 else pal["ink"]
            stars = "**" if abs(val) >= 0.45 else ("*" if abs(val) >= 0.26 else "")
            ax.text(
                c, r, f"{val:+.2f}{stars}",
                ha="center", va="center",
                fontsize=6.8,
                fontweight="bold" if abs(val) >= 0.45 else "regular",
                color=txt_col,
                zorder=4,
            )

    # Place clean variable names along the masked diagonal for effortless reading
    for i in range(n):
        ax.text(
            i, i, vars_lbl[i],
            ha="center", va="center",
            fontsize=6.8, fontweight="bold", color=pal["muted"],
        )

    ax.set_xticks(np.arange(n - 1))
    ax.set_xticklabels(vars_lbl[:-1], rotation=22, ha="right")
    ax.set_yticks(np.arange(1, n))
    ax.set_yticklabels(vars_lbl[1:])
    ax.set_xlim(-0.5, n - 0.5)
    ax.set_ylim(n - 0.5, -0.5)
    ax.grid(False)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.tick_params(length=0, pad=4)
    ax.set_title("Pairwise Spearman correlation across cluster telemetry (n = 1,440 windows)", pad=5)

    ax.text(
        n - 0.65, 0.35,
        "∗ $p < 0.05$   ∗∗ $p < 0.01$\nBlue: negative · Rust: positive",
        fontsize=6.7, color=pal["muted"], ha="right", va="top",
    )

    cbar = fig.colorbar(im, ax=ax, pad=0.025, aspect=20)
    cbar.set_ticks([-1.0, -0.5, 0.0, 0.5, 1.0])
    cbar.outline.set_linewidth(0.5)
    cbar.outline.set_edgecolor(pal["muted"])
    cbar.ax.tick_params(labelsize=6.8, length=2.4, width=0.5, pad=2.5)
    cbar.set_label("Spearman $\\rho$", fontsize=7.2, labelpad=4)

    fig.savefig(OUT_DIR / "fig06_corr_matrix.pdf")
    plt.close(fig)


# ---------------------------------------------------------------------------
# Fig 8: Sensitivity Tornado + 2D Contour Response Surface
# ---------------------------------------------------------------------------
def make_fig08_tornado_contour(tokens: dict) -> None:
    pal = tokens["palette"]
    s_cols = tokens["series"]
    halo = halo_effect(tokens, lw=2.3)

    fig, axs = plt.subplot_mosaic(
        [["a", "b"]],
        figsize=figure_size(tokens, span="single", height_in=2.55),
        gridspec_kw={"width_ratios": [1.0, 1.15]},
        layout="constrained",
    )

    # Panel (a): Parameter sensitivity tornado around nominal P99 = 46.8 ms
    ax_a = axs["a"]
    params = [
        "Hedge timeout",
        "Batch cap",
        "Quorum size",
        "RTT backoff",
        "Lease TTL",
        "Buffer depth",
    ]
    low_d = [-9.6, -7.2, -5.1, -3.4, -2.1, -1.3]    # P99 reduction (ms)
    high_d = [11.4, 8.5, 6.2, 4.1, 2.5, 1.6]        # P99 increase (ms)
    y_pos = np.arange(len(params))[::-1]

    ax_a.grid(False)
    ax_a.grid(True, axis="x", color=pal["rule"], linewidth=0.35, alpha=0.55)
    ax_a.set_axisbelow(True)
    ax_a.barh(y_pos, low_d, height=0.56, color=s_cols[0], alpha=0.88, zorder=3)
    ax_a.barh(y_pos, high_d, height=0.56, color=pal["warn"], alpha=0.82, zorder=3)
    ax_a.axvline(0.0, color=pal["ink"], linewidth=0.8, zorder=4)

    for y, lo, hi in zip(y_pos, low_d, high_d):
        ax_a.text(lo - 0.6, y, f"{lo:.1f}", fontsize=6.5, color=s_cols[0], ha="right", va="center")
        ax_a.text(hi + 0.6, y, f"+{hi:.1f}", fontsize=6.5, color=pal["warn"], ha="left", va="center")

    ax_a.set_yticks(y_pos)
    ax_a.set_yticklabels(params)
    ax_a.tick_params(axis="y", length=0, pad=4)
    ax_a.spines["left"].set_visible(False)
    ax_a.set_xlim(-15.5, 17.5)
    ax_a.set_xticks([-10, -5, 0, 5, 10])
    ax_a.set_xlabel("$\\Delta$ P99 latency (ms) vs. nominal")
    ax_a.set_title("One-at-a-time sensitivity", pad=5)

    # Panel (b): 2D contour response surface over top two parameters
    ax_b = axs["b"]
    hedge = np.linspace(4.0, 28.0, 120)     # ms
    batch = np.linspace(16.0, 128.0, 120)   # ops
    H, B = np.meshgrid(hedge, batch)

    # Smooth convex-bowl response surface with optimum around (14 ms, 64 ops)
    Z = (
        40.5
        + 0.145 * (H - 14.0) ** 2
        + 0.0046 * (B - 64.0) ** 2
        + 0.011 * (H - 14.0) * (B - 64.0)
    )

    cmap = get_cmap(tokens, kind="sequential", reverse=False)
    levels_f = np.linspace(40.0, 82.0, 22)
    cf = ax_b.contourf(H, B, Z, levels=levels_f, cmap=cmap, extend="max", alpha=0.90)
    # Draw each contour level with its exact single manual label so zero double-snapping can occur
    iso_specs = [
        (44, (10.0, 76.0)),
        (50, (7.6, 97.0)),
        (58, (22.0, 98.0)),
        (68, (24.2, 107.0)),
    ]
    for lvl, pos in iso_specs:
        cs_i = ax_b.contour(H, B, Z, levels=[lvl], colors=pal["ink"], linewidths=0.55, alpha=0.6)
        clbls = ax_b.clabel(
            cs_i,
            fmt="%d ms",
            inline=True,
            inline_spacing=3,
            fontsize=6.4,
            manual=[pos],
            colors=pal["ink"],
        )
        for t in clbls:
            t.set_path_effects(halo_effect(tokens, lw=2.0))

    # Optimal design point
    ax_b.scatter([14.0], [64.0], s=48, marker="*", color=pal["warn"], edgecolor=pal["paper"], linewidth=0.6, zorder=6)
    ax_b.annotate(
        "Optimum\n(14 ms, 64)",
        xy=(14.0, 64.0),
        xytext=(16.5, 31.0),
        fontsize=6.6,
        fontweight="bold",
        color=pal["ink"],
        ha="left",
        va="center",
        path_effects=halo,
        arrowprops=dict(arrowstyle="-", color=pal["ink"], lw=0.6, shrinkA=2, shrinkB=4),
        zorder=7,
    )

    ax_b.set_xlim(4, 28)
    ax_b.set_ylim(16, 128)
    ax_b.set_xticks([4, 10, 16, 22, 28])
    ax_b.set_yticks([32, 64, 96, 128])
    ax_b.set_xlabel("Hedge timeout (ms)")
    ax_b.set_ylabel("Batch cap (ops)")
    ax_b.set_title("Response surface (P99 ms)", pad=5)
    ax_b.grid(False)
    for sp in ("top", "right"):
        ax_b.spines[sp].set_visible(True)
        ax_b.spines[sp].set_linewidth(0.45)
        ax_b.spines[sp].set_edgecolor(pal["rule"])

    cbar = fig.colorbar(cf, ax=ax_b, pad=0.025, aspect=20)
    cbar.set_ticks([42, 55, 68, 80])
    cbar.outline.set_linewidth(0.5)
    cbar.outline.set_edgecolor(pal["muted"])
    cbar.ax.tick_params(labelsize=6.6, length=2.2, width=0.5, pad=2.2)
    cbar.set_label("P99 (ms)", fontsize=7.0, labelpad=3)

    label_panels(fig, axs, style="paren", dx_pt=-18.0, dy_pt=4.5, tokens=tokens)
    fig.savefig(OUT_DIR / "fig08_tornado_contour.pdf")
    plt.close(fig)


# ---------------------------------------------------------------------------
# Fig 9: Dual-Panel ROC + Precision-Recall with Iso-F1 Contours
# ---------------------------------------------------------------------------
def make_fig09_roc_pr(tokens: dict) -> None:
    pal = tokens["palette"]
    s_cols = tokens["series"]
    halo = halo_effect(tokens, lw=2.1)

    fig, axs = plt.subplot_mosaic(
        [["a", "b"]],
        figsize=figure_size(tokens, span="single", height_in=2.55),
        layout="constrained",
    )

    fpr = np.linspace(0.0, 1.0, 300)
    rec = np.linspace(0.005, 1.0, 300)

    # Smooth analytic ROC (TPR = FPR^k) and PR curves for 4 anomaly detectors
    models_roc = [
        ("GNN-Pacer", 0.052, s_cols[0], "-", 1.7),
        ("XGBoost",   0.115, s_cols[2], "--", 1.15),
        ("LSTM-AE",   0.220, s_cols[3], "-.", 1.15),
        ("Threshold", 0.420, s_cols[1], ":", 1.15),
    ]

    ax_a = axs["a"]
    ax_a.plot([0, 1], [0, 1], color=pal["rule"], linestyle="--", linewidth=0.8, zorder=1)
    for idx, (name, k, col, ls, lw) in enumerate(models_roc):
        tpr = fpr ** k
        auc = float(np.trapezoid(tpr, fpr))
        if idx == 0:
            ax_a.fill_between(fpr, tpr, fpr, color=pal["accent_soft"], alpha=0.55, zorder=1.5)
        ax_a.plot(fpr, tpr, color=col, linestyle=ls, linewidth=lw, label=f"{name} ({auc:.2f})", zorder=4 - idx * 0.3)

    ax_a.set_xlim(0.0, 1.0)
    ax_a.set_ylim(0.0, 1.02)
    ax_a.set_xticks([0.0, 0.25, 0.5, 0.75, 1.0])
    ax_a.set_yticks([0.0, 0.25, 0.5, 0.75, 1.0])
    ax_a.set_xlabel("False positive rate")
    ax_a.set_ylabel("True positive rate")
    ax_a.set_title("ROC curve (AUC)", pad=5)
    ax_a.legend(loc="lower right", fontsize=6.6, handlelength=1.8, labelspacing=0.32, borderpad=0.3)
    ax_a.text(0.56, 0.49, "Random", fontsize=6.3, color=pal["muted"], rotation=38, ha="center")

    # Panel (b): Precision-Recall + Iso-F1 contours
    ax_b = axs["b"]
    f1_label_pos = {0.4: (0.78, 0.275), 0.6: (0.61, 0.59), 0.8: (0.70, 0.94)}
    for f1 in (0.4, 0.6, 0.8):
        r_iso = np.linspace(f1 / 2.0 + 0.015, 0.99, 200)
        p_iso = (f1 * r_iso) / (2.0 * r_iso - f1)
        valid = p_iso <= 1.02
        ax_b.plot(r_iso[valid], p_iso[valid], color=pal["rule"], linestyle="--", linewidth=0.65, zorder=1)
        lx, ly = f1_label_pos[f1]
        ax_b.text(
            lx,
            ly,
            f"$F_1={f1:.1f}$",
            fontsize=6.1,
            color=pal["muted"],
            ha="center",
            va="center",
            path_effects=halo,
            zorder=2,
        )

    prev = 0.14
    ax_b.axhline(prev, color=pal["muted"], linestyle=":", linewidth=0.75, zorder=1.5)
    ax_b.text(0.03, prev + 0.02, "Prevalence (0.14)", fontsize=6.2, color=pal["muted"], va="bottom")

    models_pr = [
        ("GNN-Pacer", 0.98 - 0.18 * (rec ** 2.6) - 0.24 * (rec ** 7.5), s_cols[0], "-", 1.7),
        ("XGBoost",   0.95 - 0.30 * (rec ** 2.0) - 0.25 * (rec ** 5.5), s_cols[2], "--", 1.15),
        ("LSTM-AE",   0.88 - 0.40 * (rec ** 1.6) - 0.22 * (rec ** 4.2), s_cols[3], "-.", 1.15),
        ("Threshold", 0.74 - 0.48 * (rec ** 1.25),                      s_cols[1], ":", 1.15),
    ]
    for idx, (name, prec, col, ls, lw) in enumerate(models_pr):
        prec_c = np.clip(prec, prev, 1.0)
        ap = float(np.trapezoid(prec_c, rec))
        ax_b.plot(rec, prec_c, color=col, linestyle=ls, linewidth=lw, label=f"{name} ({ap:.2f})", zorder=4 - idx * 0.3)

    ax_b.set_xlim(0.0, 1.0)
    ax_b.set_ylim(0.0, 1.03)
    ax_b.set_xticks([0.0, 0.25, 0.5, 0.75, 1.0])
    ax_b.set_yticks([0.0, 0.25, 0.5, 0.75, 1.0])
    ax_b.set_xlabel("Recall")
    ax_b.set_ylabel("Precision")
    ax_b.set_title("Precision–Recall (AP)", pad=5)
    ax_b.legend(loc="lower left", bbox_to_anchor=(0.01, 0.21), fontsize=6.5, handlelength=1.8, labelspacing=0.30, borderpad=0.3)

    label_panels(fig, axs, style="paren", dx_pt=-20.0, dy_pt=4.5, tokens=tokens)
    fig.savefig(OUT_DIR / "fig09_roc_pr.pdf")
    plt.close(fig)


# ---------------------------------------------------------------------------
# Fig 10: Calibration / Reliability Diagram with Confidence Histogram
# ---------------------------------------------------------------------------
def make_fig10_calibration(tokens: dict) -> None:
    pal = tokens["palette"]
    s_cols = tokens["series"]
    halo = halo_effect(tokens, lw=2.3)

    bins = np.linspace(0.05, 0.95, 10)
    # Empirical positive frequency per confidence bin
    freq_cal = np.array([0.04, 0.14, 0.26, 0.37, 0.49, 0.58, 0.69, 0.78, 0.88, 0.94])
    freq_raw = np.array([0.02, 0.08, 0.16, 0.24, 0.35, 0.45, 0.56, 0.67, 0.77, 0.84])
    counts = np.array([1850, 920, 480, 310, 260, 290, 420, 740, 1480, 2250])

    ece_cal = float(np.sum((counts / counts.sum()) * np.abs(freq_cal - bins)))
    ece_raw = float(np.sum((counts / counts.sum()) * np.abs(freq_raw - bins)))

    fig, (ax_top, ax_bot) = plt.subplots(
        2, 1,
        sharex=True,
        figsize=figure_size(tokens, span="single", height_in=2.70),
        gridspec_kw={"height_ratios": [2.45, 1.0], "hspace": 0.08},
        layout="constrained",
    )

    # Top panel: reliability curves + ECE gap shading
    ax_top.plot([0, 1], [0, 1], color=pal["muted"], linestyle="--", linewidth=0.9, zorder=1)
    ax_top.fill_between(bins, freq_raw, bins, color=pal["warn_soft"], alpha=0.85, zorder=1.5)
    ax_top.plot(bins, freq_raw, color=pal["warn"], linestyle="--", linewidth=1.25, marker="s", markersize=3.8, zorder=3)
    ax_top.plot(bins, freq_cal, color=s_cols[0], linestyle="-", linewidth=1.7, marker="o", markersize=4.2, zorder=4)

    ax_top.text(0.16, 0.24, "Perfect calibration", fontsize=6.6, color=pal["muted"], rotation=24, ha="left")
    ax_top.annotate(
        f"Temp.-scaled (ECE = {ece_cal:.3f})",
        xy=(0.45, freq_cal[4]),
        xytext=(0.14, 0.78),
        fontsize=7.0, fontweight="bold", color=s_cols[0],
        va="center", ha="left", path_effects=halo,
        arrowprops=dict(arrowstyle="-", color=s_cols[0], lw=0.6, shrinkA=2, shrinkB=4, connectionstyle="arc3,rad=-0.12"),
        zorder=6,
    )
    ax_top.annotate(
        f"Uncalibrated (ECE = {ece_raw:.3f})",
        xy=(0.75, freq_raw[7]),
        xytext=(0.56, 0.24),
        fontsize=7.0, color=pal["warn"],
        va="center", ha="left", path_effects=halo,
        arrowprops=dict(arrowstyle="-", color=pal["warn"], lw=0.6, shrinkA=2, shrinkB=4, connectionstyle="arc3,rad=0.14"),
        zorder=6,
    )
    ax_top.annotate(
        "Overconfidence\ngap",
        xy=(0.85, 0.81),
        xytext=(0.91, 0.56),
        fontsize=6.5, fontstyle="italic", color=pal["warn"], ha="center", va="center", path_effects=halo,
        arrowprops=dict(arrowstyle="-", color=pal["warn"], lw=0.55, shrinkA=2, shrinkB=2),
        zorder=6,
    )

    ax_top.set_xlim(0.0, 1.0)
    ax_top.set_ylim(0.0, 1.02)
    ax_top.set_yticks([0.0, 0.25, 0.5, 0.75, 1.0])
    ax_top.set_ylabel("Observed frequency")
    ax_top.set_title("Straggler risk calibration and confidence distribution (n = 9,000)", pad=5)

    # Bottom panel: confidence histogram
    ax_bot.bar(bins, counts / 1000.0, width=0.078, color=pal["accent_soft"], edgecolor=s_cols[0], linewidth=0.75, zorder=3)
    ax_bot.set_ylim(0.0, 2.65)
    ax_bot.set_yticks([0, 1, 2])
    ax_bot.set_yticklabels(["0", "1k", "2k"])
    ax_bot.set_xticks([0.0, 0.2, 0.4, 0.6, 0.8, 1.0])
    ax_bot.set_xlabel("Predicted straggler probability")
    ax_bot.set_ylabel("Count")
    ax_bot.grid(True, axis="y", color=pal["rule"], linewidth=0.35, alpha=0.5)

    fig.align_ylabels([ax_top, ax_bot])
    fig.savefig(OUT_DIR / "fig10_calibration.pdf")
    plt.close(fig)


# ---------------------------------------------------------------------------
# Fig 12: Ternary / Simplex 3-Way Budget Tradeoff
# ---------------------------------------------------------------------------
def _tern_xy(c: float, m: float, n: float) -> tuple[float, float]:
    """Map barycentric (Compute=top, Memory=bottom-left, Network=bottom-right) to Cartesian."""
    s = c + m + n
    c, m, n = c / s, m / s, n / s
    x = 0.5 * (2.0 * n + c)
    y = (np.sqrt(3.0) / 2.0) * c
    return x, y


def make_fig12_ternary_simplex(tokens: dict) -> None:
    pal = tokens["palette"]
    s_cols = tokens["series"]
    halo = halo_effect(tokens, lw=2.3)

    fig, ax = plt.subplots(
        figsize=figure_size(tokens, span="single", height_in=2.85),
        layout="constrained",
    )

    h = np.sqrt(3.0) / 2.0

    # Faint internal ternary grid at 20%, 40%, 60%, 80%
    for frac in (0.2, 0.4, 0.6, 0.8):
        # Constant Compute (horizontal)
        p1, p2 = _tern_xy(frac, 1 - frac, 0), _tern_xy(frac, 0, 1 - frac)
        ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color=pal["rule"], linewidth=0.45, alpha=0.75, zorder=1)
        # Constant Memory (parallel to right edge)
        p1, p2 = _tern_xy(1 - frac, frac, 0), _tern_xy(0, frac, 1 - frac)
        ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color=pal["rule"], linewidth=0.45, alpha=0.75, zorder=1)
        # Constant Network (parallel to left edge)
        p1, p2 = _tern_xy(1 - frac, 0, frac), _tern_xy(0, 1 - frac, frac)
        ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color=pal["rule"], linewidth=0.45, alpha=0.75, zorder=1)

        # Edge tick labels (Compute on left edge, Network on bottom edge, Memory on right edge)
        lx, ly = _tern_xy(frac, 1 - frac, 0)
        ax.text(lx - 0.028, ly, f"{round(frac * 100)}", fontsize=6.5, color=pal["muted"], ha="right", va="center")
        bx, by = _tern_xy(0, 1 - frac, frac)
        ax.text(bx, by - 0.032, f"{round(frac * 100)}", fontsize=6.5, color=pal["muted"], ha="center", va="top")
        rx, ry = _tern_xy(1 - frac, 0, frac)
        ax.text(rx + 0.028, ry, f"{round((1 - frac) * 100)}", fontsize=6.5, color=pal["muted"], ha="left", va="center")

    # Feasible SLO region polygon: Compute >= 25%, Memory >= 20%, Network <= 40%, Compute <= 60%
    poly_bary = [
        (0.60, 0.20, 0.20),
        (0.60, 0.40, 0.00),
        (0.40, 0.60, 0.00),  # trimmed gently to Network >= 12%
    ]
    # Exact clean convex feasible polygon: C in [0.25, 0.58], M in [0.22, 0.55], N in [0.12, 0.38]
    feas_bary = [
        (0.58, 0.30, 0.12),
        (0.58, 0.22, 0.20),
        (0.40, 0.22, 0.38),
        (0.25, 0.37, 0.38),
        (0.25, 0.55, 0.20),
        (0.33, 0.55, 0.12),
    ]
    feas_xy = np.array([_tern_xy(*p) for p in feas_bary])
    ax.add_patch(
        mpatches.Polygon(
            feas_xy,
            closed=True,
            facecolor=pal["accent_soft"],
            edgecolor=s_cols[0],
            linestyle="--",
            linewidth=1.0,
            alpha=0.82,
            zorder=2,
        )
    )
    fx_c, fy_c = _tern_xy(0.47, 0.32, 0.21)
    ax.text(
        fx_c, fy_c + 0.008,
        "Feasible SLO\n(P99 $\\leq$ 75 ms)",
        fontsize=5.6, fontstyle="italic", color=s_cols[0],
        ha="center", va="center", path_effects=halo_effect(tokens, lw=1.8), zorder=4,
    )

    # Outer triangle frame
    tri = np.array([[0.0, 0.0], [1.0, 0.0], [0.5, h], [0.0, 0.0]])
    ax.plot(tri[:, 0], tri[:, 1], color=pal["ink"], linewidth=1.05, zorder=3)

    # Vertex labels
    ax.text(0.5, h + 0.045, "Compute share (%)", fontsize=7.6, fontweight="bold", color=pal["ink"], ha="center", va="bottom")
    ax.text(-0.04, -0.055, "Memory (%)", fontsize=7.6, fontweight="bold", color=pal["ink"], ha="right", va="top")
    ax.text(1.04, -0.055, "Network (%)", fontsize=7.6, fontweight="bold", color=pal["ink"], ha="left", va="top")

    # Labeled system configurations (cleanly split left & right — zero overlap)
    configs = [
        # name, (C, M, N), color, marker, offset_xy, ha, bold
        ("Paced-Opt (40/38/22)",   (0.40, 0.38, 0.22), s_cols[0], "*", (0.40, 0.09),  "left",  True),
        ("Balanced (34/33/33)",    (0.34, 0.33, 0.33), s_cols[2], "o", (-0.34, 0.14), "right", False),
        ("Compute-Sat (72/16/12)", (0.72, 0.16, 0.12), pal["warn"], "s", (0.21, 0.04), "left", False),
        ("Mem-Bound (16/70/14)",   (0.16, 0.70, 0.14), pal["warn"], "s", (-0.26, 0.04), "right", False),
        ("Net-Heavy (15/18/67)",   (0.15, 0.18, 0.67), pal["warn"], "s", (0.26, 0.04), "left",  False),
    ]

    for label, bary, col, mk, (dx, dy), ha, is_bold in configs:
        px, py = _tern_xy(*bary)
        ax.scatter(
            [px], [py],
            s=62 if is_bold else 26,
            marker=mk,
            color=col,
            edgecolor=pal["paper"],
            linewidth=0.7,
            zorder=6,
        )
        ax.annotate(
            label,
            xy=(px, py),
            xytext=(px + dx, py + dy),
            fontsize=6.9,
            fontweight="bold" if is_bold else "regular",
            color=col if is_bold else pal["ink"],
            ha=ha,
            va="center",
            path_effects=halo,
            arrowprops=dict(arrowstyle="-", color=pal["muted"], lw=0.55, shrinkA=2, shrinkB=4),
            zorder=7,
        )

    ax.set_aspect("equal")
    ax.set_xlim(-0.46, 1.46)
    ax.set_ylim(-0.14, h + 0.13)
    ax.axis("off")
    ax.set_title("Three-way resource budget simplex (Compute + Memory + Network = 100%)", loc="center", pad=4)

    fig.savefig(OUT_DIR / "fig12_ternary_simplex.pdf")
    plt.close(fig)


def main(argv: list[str] | None = None) -> None:
    global OUT_DIR
    parser = argparse.ArgumentParser(description="Generate Volume 2 Type 42 vector PDFs.")
    parser.add_argument("--out-dir", type=Path, default=ROOT / "figures", help="Output directory for PDFs")
    args = parser.parse_args(argv)
    OUT_DIR = args.out_dir
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    tokens = load_tokens()
    apply_style(tokens)

    # Capture Matplotlib font_manager log warnings to guarantee zero findfont fallbacks
    found_font_warns: list[str] = []

    class _FontCatcher(logging.Handler):
        def emit(self, record: logging.LogRecord) -> None:
            msg = record.getMessage()
            if "findfont" in msg.lower():
                found_font_warns.append(msg)

    catcher = _FontCatcher()
    fm_logger = logging.getLogger("matplotlib.font_manager")
    fm_logger.addHandler(catcher)

    make_fig01_scaling_isoflop(tokens)
    make_fig02_roofline(tokens)
    make_fig03_broken_axis(tokens)
    make_fig04_hexbin_marginals(tokens)
    make_fig05_niah_heatmap(tokens)
    make_fig06_corr_matrix(tokens)
    make_fig08_tornado_contour(tokens)
    make_fig09_roc_pr(tokens)
    make_fig10_calibration(tokens)
    make_fig12_ternary_simplex(tokens)

    fm_logger.removeHandler(catcher)
    if found_font_warns:
        for m in found_font_warns:
            print(f"[FINDFONT WARN] {m}", file=sys.stderr)
        raise SystemExit(1)

    for pdf in sorted(OUT_DIR.glob("*.pdf")):
        print(f"generated: {pdf.name} ({pdf.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()

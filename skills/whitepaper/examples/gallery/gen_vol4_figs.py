"""Generate exact-width Type 42 vector PDFs for Volume 4 (Math, Tables & Editorial).

Figures produced inside ``figures/``:
  1. ``phase_portrait.pdf``     (6.10 in x 2.55 in) — Vector field + SGD vs. Momentum trajectories
  2. ``loss_landscape_3d.pdf``  (6.10 in x 2.65 in) — Dual 3D sharp vs. flat loss surfaces + base contours

Run from inside ``vol4/``:
  uv run --no-project --with matplotlib --with numpy python3 gen_vol4_figs.py
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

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


def make_phase_portrait(tokens: dict, out_path: Path) -> None:
    """Ill-conditioned quadratic phase portrait comparing Vanilla SGD vs. Momentum."""
    pal = tokens["palette"]
    cmap = get_cmap(tokens, "sequential")
    halo = halo_effect(tokens, lw=2.6)

    # Anisotropic quadratic loss: f(w1, w2) = 0.5 * (a * w1^2 + b * w2^2)
    a, b = 0.22, 3.0

    def grad(w: np.ndarray) -> np.ndarray:
        return np.array([a * w[0], b * w[1]])

    # Grid for contours and negative-gradient streamplot
    x = np.linspace(-4.2, 1.4, 240)
    y = np.linspace(-1.75, 1.75, 180)
    X, Y = np.meshgrid(x, y)
    Z = 0.5 * (a * X**2 + b * Y**2)
    U, V = -a * X, -b * Y

    # Simulate Vanilla SGD (step size near stability boundary 2/b = 0.667)
    w_sgd = [np.array([-3.7, 1.28])]
    lr_sgd = 0.605
    for _ in range(18):
        w_cur = w_sgd[-1]
        w_sgd.append(w_cur - lr_sgd * grad(w_cur))
    w_sgd = np.array(w_sgd)

    # Simulate Heavy-Ball Momentum
    w_mom = [np.array([-3.7, 1.28])]
    v_mom = np.zeros(2)
    lr_mom, beta = 0.24, 0.72
    for _ in range(22):
        g = grad(w_mom[-1])
        v_mom = beta * v_mom - lr_mom * g
        w_mom.append(w_mom[-1] + v_mom)
    w_mom = np.array(w_mom)

    fig, ax = plt.subplots(
        figsize=figure_size(tokens, span="single", height_in=2.55),
        layout="constrained",
    )

    # Soft filled loss contours + crisp level curves
    levels = [0.12, 0.35, 0.75, 1.4, 2.3, 3.5, 5.0, 6.8]
    cf = ax.contourf(X, Y, Z, levels=levels, cmap=cmap, alpha=0.22, extend="max", zorder=1)
    ax.contour(X, Y, Z, levels=levels, colors=pal["rule"], linewidths=0.55, alpha=0.85, zorder=1.5)

    # Subtle negative-gradient streamplot
    ax.streamplot(
        X, Y, U, V,
        density=1.15,
        color="#9aa3ab",
        linewidth=0.55,
        arrowsize=0.65,
        arrowstyle="->",
        zorder=2,
    )

    # Vanilla SGD trajectory (warn rust dashed + open circles)
    ax.plot(
        w_sgd[:, 0], w_sgd[:, 1],
        color=pal["warn"],
        linestyle="--",
        linewidth=1.3,
        marker="o",
        markersize=3.2,
        markerfacecolor=pal["paper"],
        markeredgecolor=pal["warn"],
        markeredgewidth=0.9,
        zorder=4,
    )

    # Heavy-Ball Momentum trajectory (accent blue solid + filled circles)
    ax.plot(
        w_mom[:, 0], w_mom[:, 1],
        color=pal["accent"],
        linestyle="-",
        linewidth=1.75,
        marker="o",
        markersize=3.0,
        markerfacecolor=pal["accent"],
        markeredgecolor=pal["paper"],
        markeredgewidth=0.45,
        zorder=5,
    )

    # Start & Optimum markers
    ax.scatter(
        [-3.7], [1.28],
        s=36, facecolor=pal["ink"], edgecolor=pal["paper"], linewidth=0.9, zorder=6,
    )
    ax.scatter(
        [0.0], [0.0],
        s=85, marker="*", facecolor=pal["accent"], edgecolor=pal["paper"], linewidth=0.6, zorder=6.5,
    )

    # Crisp direct annotations with white halos
    ax.annotate(
        r"Start $w_0$",
        xy=(-3.7, 1.28),
        xytext=(-3.95, 1.48),
        fontsize=7.6,
        fontweight="bold",
        color=pal["ink"],
        path_effects=halo,
        zorder=7,
    )
    ax.annotate(
        "Vanilla SGD\n(oscillates across ravine)",
        xy=(w_sgd[4, 0], w_sgd[4, 1]),
        xytext=(-2.45, 1.15),
        fontsize=7.6,
        fontweight="bold",
        color=pal["warn"],
        path_effects=halo,
        arrowprops=dict(arrowstyle="->", color=pal["warn"], lw=0.75, shrinkA=2, shrinkB=5),
        zorder=7,
    )
    ax.annotate(
        r"Momentum ($\beta = 0.72$)" + "\n(damped descent)",
        xy=(w_mom[4, 0], w_mom[4, 1]),
        xytext=(-2.15, -1.42),
        fontsize=7.6,
        fontweight="bold",
        color=pal["accent"],
        path_effects=halo,
        arrowprops=dict(arrowstyle="->", color=pal["accent"], lw=0.85, shrinkA=2, shrinkB=5),
        zorder=7,
    )
    ax.annotate(
        r"Optimum $w^\star$",
        xy=(0.0, 0.0),
        xytext=(0.35, -0.58),
        fontsize=7.6,
        fontweight="bold",
        color=pal["ink"],
        path_effects=halo,
        arrowprops=dict(arrowstyle="->", color=pal["ink"], lw=0.75, shrinkA=2, shrinkB=5),
        zorder=7,
    )

    ax.set_xlim(-4.15, 1.35)
    ax.set_ylim(-1.7, 1.7)
    ax.set_xlabel(r"Low-curvature weight $w_1$")
    ax.set_ylabel(r"High-curvature weight $w_2$")
    ax.set_title(r"Phase portrait of $-\nabla f(w)$ on ill-conditioned basin ($\kappa = 13.6$)")
    ax.grid(False)
    despine_offset(ax, offset_pt=4.5, trim=True)

    cbar = fig.colorbar(cf, ax=ax, pad=0.02, aspect=22, shrink=0.92)
    cbar.set_label(r"Loss $f(w_1, w_2)$", fontsize=7.6, color=pal["ink"])
    cbar.ax.tick_params(labelsize=7.0, colors=pal["muted"], width=0.55, length=2.5)
    cbar.outline.set_edgecolor(pal["rule"])
    cbar.outline.set_linewidth(0.55)

    fig.savefig(out_path)
    plt.close(fig)


def make_loss_landscape_3d(tokens: dict, out_path: Path) -> None:
    """Dual 3D loss landscape surfaces with projected base contours (sharp vs. flat)."""
    pal = tokens["palette"]
    cmap = get_cmap(tokens, "sequential")
    halo = halo_effect(tokens, lw=2.4)

    fig = plt.figure(
        figsize=figure_size(tokens, span="single", height_in=2.68),
        layout="constrained",
    )
    ax1 = fig.add_subplot(1, 2, 1, projection="3d")
    ax2 = fig.add_subplot(1, 2, 2, projection="3d")

    u = np.linspace(-2.0, 2.0, 72)
    v = np.linspace(-2.0, 2.0, 72)
    U, V = np.meshgrid(u, v)
    R2 = U**2 + V**2

    # (a) Sharp minimum: narrow deep Gaussian funnel + high-frequency rim ripples
    Z_sharp = 2.25 * (1.0 - np.exp(-1.55 * R2)) + 0.16 * np.sin(2.4 * U) * np.cos(2.4 * V) + 0.35
    # (b) Flat minimum: broad super-Gaussian basin with smooth low-curvature plateau
    Z_flat = 1.95 * (1.0 - np.exp(-0.18 * (R2**1.7))) + 0.05 * np.sin(1.3 * U) * np.cos(1.3 * V) + 0.35

    z_floor = -0.55
    z_top = 2.95

    configs = [
        (ax1, Z_sharp, "(a) Sharp minimum (narrow basin)", pal["warn"], r"$\lambda_{\max} = 6.2$"),
        (ax2, Z_flat, "(b) Flat minimum (SAM / wide basin)", pal["accent"], r"$\lambda_{\max} = 0.9$"),
    ]

    for idx, (ax, Z, title, marker_col, eig_lbl) in enumerate(configs):
        # Clean white 3D panes — zero default Matplotlib grey box
        for axis in (ax.xaxis, ax.yaxis, ax.zaxis):
            axis.pane.fill = False
            axis.pane.set_edgecolor(pal["rule"])
            axis.pane.set_linewidth(0.45)
            axis._axinfo["grid"]["color"] = pal["rule"]
            axis._axinfo["grid"]["linewidth"] = 0.4
            axis._axinfo["grid"]["linestyle"] = ":"

        # Projected base contours on floor z = z_floor (extend="both" avoids white corner holes)
        ax.contourf(
            U, V, Z,
            zdir="z",
            offset=z_floor,
            levels=np.linspace(0.25, 2.85, 11),
            cmap=cmap,
            alpha=0.52,
            extend="both",
        )
        ax.contour(
            U, V, Z,
            zdir="z",
            offset=z_floor,
            levels=np.linspace(0.45, 2.55, 6),
            colors=pal["muted"],
            linewidths=0.4,
            alpha=0.55,
        )

        # Smooth 3D surface
        ax.plot_surface(
            U, V, Z,
            cmap=cmap,
            vmin=0.25,
            vmax=2.85,
            rstride=2,
            cstride=2,
            linewidth=0.18,
            edgecolor=(0.1, 0.12, 0.15, 0.18),
            antialiased=True,
            alpha=0.92,
        )

        # Minimum point highlight
        ax.scatter(
            [0.0], [0.0], [float(Z[36, 36]) + 0.04],
            color=marker_col,
            edgecolor=pal["paper"],
            s=28,
            linewidth=0.7,
            zorder=10,
        )

        ax.view_init(elev=27, azim=-52)
        ax.set_box_aspect((1.0, 1.0, 0.85), zoom=0.88)
        ax.set_xlim(-2.0, 2.0)
        ax.set_ylim(-2.0, 2.0)
        ax.set_zlim(z_floor, z_top)
        ax.set_xticks([-2, 0, 2])
        ax.set_yticks([-2, 0, 2])
        ax.set_zticks([0, 1, 2])
        ax.set_xlabel(r"Dir. $\delta_1$", fontsize=7.4, labelpad=1.5)
        ax.set_ylabel(r"Dir. $\delta_2$", fontsize=7.4, labelpad=1.5)
        ax.set_zlabel(r"$\mathcal{L}$" if idx == 0 else "", fontsize=7.4, labelpad=0.2)
        ax.tick_params(labelsize=6.8, pad=0.5, colors=pal["muted"])
        ax.set_title(title, loc="left", fontsize=8.0, fontweight="bold", pad=2.0)

        # Curvature annotation badge in top-right of each 3D axes
        ax.text2D(
            0.96, 0.90,
            eig_lbl,
            transform=ax.transAxes,
            ha="right",
            va="top",
            fontsize=7.3,
            fontweight="bold",
            color=marker_col,
            path_effects=halo,
        )

    fig.savefig(out_path)
    plt.close(fig)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Generate Volume 4 Type 42 vector PDFs.")
    parser.add_argument("--out-dir", type=Path, default=ROOT / "figures", help="Output directory for PDFs")
    args = parser.parse_args(argv)
    fig_dir = args.out_dir
    fig_dir.mkdir(parents=True, exist_ok=True)

    tokens = load_tokens()
    apply_style(tokens, font_family="serif")
    make_phase_portrait(tokens, fig_dir / "phase_portrait.pdf")
    make_loss_landscape_3d(tokens, fig_dir / "loss_landscape_3d.pdf")
    print("Generated phase_portrait.pdf and loss_landscape_3d.pdf")


if __name__ == "__main__":
    main()

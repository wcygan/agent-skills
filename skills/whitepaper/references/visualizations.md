# Visualizations for typeset whitepapers

## Decide what the picture shows

Write the caption first, as the one thing a reader should see, then choose the
form that makes it visible. If the figure would hold sentences, use a table, a
list, or prose. Boxes of text joined by arrows are the usual failure mode:
labels are a few words, and explanation goes in the caption or body.

Show each fact once. Don't chart numbers that a table beside it already shows
unless the chart reveals a shape and the table adds values the chart lacks.
Never invent data, dates, or proportions to make a picture. If positions are
illustrative, say so in the caption.

### Chooser by analytical intent

#### Comparisons & Rankings

| The reader needs to | Form | Tool / Helper | Tier |
| --- | --- | --- | --- |
| Compare a few amounts on zero baseline | Horizontal bars | `bar-chart` (`figures.typ`) | 1 |
| Compare 2–3 quantiles (P50/P99/P99.9) | Dumbbell range plot | `range-plot` (`figures.typ`) | 1 |
| Decompose additive stages | Horizontal stacked bars | `stacked-bar` (`figures.typ`) | 1 |
| Show before/after shifts across items | 2-column slopegraph | `slopegraph` (`figures.typ`) | 1 |
| Rank 6–12 systems with minimal ink | Cleveland lollipop | `lollipop-chart` (`figures-extended.typ`) | 1 |
| Show signed ±% ablation deltas around 0 | Diverging tornado bar | `tornado-chart` (`figures-extended.typ`) | 1 |
| Bridge baseline to final step-by-step | Waterfall bridge | `waterfall-chart` (`figures-extended.typ`) | 1 |
| Compare KPIs against qualitative targets | Stephen Few bullet chart | `bullet-chart` (`figures-extended.typ`) | 1 |
| Encode two shares (width × height) | Marimekko mosaic | `marimekko-chart` (`figures-extended.typ`) | 1 |
| Show exact unit proportions (out of 100) | 10×10 waffle grid | `waffle-chart` (`figures-extended.typ`) | 1 |
| Track rank changes across 4+ epochs | Sigmoidal bump chart | Python (`PchipInterpolator` + `figure_style.py`) | 3 |
| Show a 20× outlier without crushing baselines | Split / broken linear axis | Python (`figure_style.py`) | 3 |

#### Distributions & Uncertainty

| The reader needs to | Form | Tool / Helper | Tier |
| --- | --- | --- | --- |
| Follow trends with 50% / 95% intervals | Line + graded ribbons | `line-chart` / `band-chart` (`plots.typ`) | 2 |
| Compare empirical distributions + max gap | ECDF + KS annotation | `ecdf-ks-chart` (`plots.typ`) | 2 |
| Report stratified bootstrap CIs (IQM/Med) | Multi-panel `rliable` plot | `rliable-chart` (`plots.typ`) | 2 |
| Pool effect sizes across regions/studies | Forest plot + diamond | `forest-plot` (`figures-extended.typ`) | 1 |
| Expose skew, multimodality & raw points | Raincloud (KDE + box + rain) | `raincloud` (`figure_style.py`) | 3 |
| Track distribution shift across 5+ regimes | Ridgeline / joyplot | Python (`figure_style.py`) | 3 |
| Diagnose tail departure from normality | Q-Q + violin/beeswarm | Python (`figure_style.py`) | 3 |
| Inspect 10k+ bivariate points | 2D hexbin + marginals | Python (`figure_style.py`) | 3 |
| Audit probability calibration & ECE | Reliability + confidence hist | Python (`figure_style.py`) | 3 |

#### Scaling, Tradeoffs & Matrices

| The reader needs to | Form | Tool / Helper | Tier |
| --- | --- | --- | --- |
| Show a 2D frontier (latency vs. overhead) | Pareto scatter + frontier | `pareto-plot` (`plots.typ`) | 2 |
| Cure a 4–6-line spaghetti plot | Small multiples + ghost curves | `small-multiples` (`plots.typ`) | 2 |
| Track part-to-whole composition over time | Stacked area w/ in-band labels | `stacked-area` (`plots.typ`) | 2 |
| Prove power-law exponents & IsoFLOP optima | Log-log scaling + slope triangle | Python (`figure_style.py`) | 3 |
| Separate bandwidth- vs. compute-bound ops | Log-log hardware roofline | Python (`figure_style.py`) | 3 |
| Resolve a subtle crossover in global context | Callout zoom inset lens | `add_zoom_inset` (`figure_style.py`) | 3 |
| Display 2D recall/ablation grids (NIAH) | Sequential annotated heatmap | `get_cmap(..., "sequential")` (`figure_style.py`) | 3 |
| Show signed pairwise correlations | Masked lower-triangle matrix | `get_cmap(..., "diverging")` (`figure_style.py`) | 3 |
| Rank sensitivity + 2D interaction basin | Tornado + contour surface | `label_panels` + `get_cmap` (`figure_style.py`) | 3 |
| Evaluate imbalanced classifiers | Dual ROC + PR w/ iso-$F_1$ | `label_panels` (`figure_style.py`) | 3 |
| Map 3-way constrained budget shares (100%) | Equilateral ternary simplex | Python (`figure_style.py`) | 3 |

#### Architectures, Protocols & Math

| The reader needs to | Form | Tool / Helper | Tier |
| --- | --- | --- | --- |
| Trace 5–8 connected stages, FSM, or DAG | Directed node-edge flow | `flow`, `step`, `link` (`plots.typ`) | 2 |
| Show message order, stalls & timeouts | Space-time sequence diagram | `sequence-diagram` (`plots.typ`) or `chronos:0.3.0` | 2 |
| Schedule overlapping GPU/RPC lanes | Multi-lane pipeline waterfall | `pipeline-schedule` (`figures-extended.typ`) | 1 |
| Pair a chart with numbered margin callouts | Tufte `① ② ③` hero figure | `tufte-callout-figure` (`plots.typ`) | 2 |
| Annotate protocol headers or equations | Bitfields / term callouts | Optional `@preview/bytefield:0.0.9`, `mannot:0.4.0` | 2 |
| Draw neural blocks, tiling, LSM, or Sankey | Bespoke technical schematic | `@preview/cetz:0.5.3` (see `examples/gallery/vol3_figures.typ`) | 2 |
| Show vector fields or 3D loss landscapes | Streamplot / 3D surface | Python (`figure_style.py`) | 3 |

#### Tables & Roadmaps

| The reader needs to | Form | Tool / Helper | Tier |
| --- | --- | --- | --- |
| Look up exact metrics side-by-side | Booktabs table | `#booktabs` (`tokens.typ`) | 1 |
| Add visual magnitude, trend, or status in cells | Inline micro-visuals | `micro-bar`, `harvey-ball` (`tokens.typ`); `sparkline`, `heat-cell` (`figures.typ`) | 1 |
| Plot dated spans & milestones to scale | Calendar swimlane timeline | `timeline` (`figures.typ`) | 1 |
| Show daily SLA uptime across weeks | 26-week calendar heatmap | `calendar-heatmap` (`figures-extended.typ`) | 1 |

## Use the ready-made parts

Ready-made helpers size themselves to the column, keep labels apart, and share
the page's type and color. Hand-placed `place()` and `line()` coordinates drift
away from the data and break when column width changes.

- **Tier 1 — Pure Typst, zero packages:** [figures.typ](../resources/figures.typ)
  (core charts and inline table visuals) and
  [figures-extended.typ](../resources/figures-extended.typ) (specialized charts)
  compile offline instantaneously.
- **Tier 2 — Typst packages:** [plots.typ](../resources/plots.typ) pins
  `@preview/lilaq:0.7.0`, `@preview/fletcher:0.5.8`, and `@preview/cetz:0.5.3`
  (cached after first compile). If offline without cache, fall back to Tier 1 or
  Tier 3 and note it. Apply `#show: plot-theme` before any custom `lq.diagram`.
  For wide floats in a two-column paper, set `placement: top, scope: "parent"`.

```typst
#import "resources/figures.typ": bar-chart, range-plot, stacked-bar, sparkline, heat-cell
#import "resources/plots.typ": line-chart, pareto-plot, small-multiples, flow, step, link

#figure(
  placement: top,
  alt: "Quorum pacing cuts p99 latency from 189.4 ms to 49.2 ms, below the 100 ms target.",
  caption: [Quorum pacing meets the 100 ms target ($p_(99)$ at 50k ops/s, $n = 10^6$).],
  bar-chart(
    (([Baseline], 189.4), ([Quorum pacing], 49.2)),
    highlight: 1, unit: "ms", reference: (100, [100 ms target]),
  ),
) <fig-target>
```

### Curated optional Universe packages

Keep niche domain packages out of `plots.typ` so ordinary papers stay lean, and
import them only when the figure needs them (always pin exact versions):

- `@preview/bytefield:0.0.9` — network/RPC packet headers and memory bitfields.
- `@preview/chronos:0.3.0` — UML sequence diagrams with `alt`/`else`/`loop` boxes.
- `@preview/mannot:0.4.0` — color-matched callout arrows on multi-term equations.
- `@preview/subpar:0.2.2` — subfigure grids with individual `(a)`/`(b)` references
  (pass `columns: (auto, auto)` when pairing with `#show: lq.layout`).
- `@preview/zero:0.7.1` — scientific number and uncertainty formatting (`1.23 ± 0.04`).

Skip legacy `cetz-plot` (superseded by Lilaq `0.7.0`) and WASM diagram bridges
(`diagraph`, `merman`, `pintorita`) whose embedded fonts drift from body prose.

## Use Python for heavy statistics & exact-width vector PDFs

For large samples ($n > 10^3$), KDE/rainclouds, zoom insets, contour surfaces,
or specialized scientific plots, generate vector figures at exact 1:1 column
width with [figure_style.py](../resources/figure_style.py). Never shrink a
larger canvas to fit. Use `layout="constrained"` and save **without**
`bbox_inches="tight"` (which mutates the physical width).

- **PDF vs. SVG export:** On Typst 0.14+/0.15+, prefer **`#image("fig.pdf")`**
  exported with `pdf.fonttype = 42` and `STIXGeneral` (`apply_style(tokens)`),
  which preserves exact glyph metrics and math parity with zero `findfont`
  warnings. Export **`.svg`** (`svg.fonttype = "none"`) instead when compiling
  with strict **PDF/A-3** or **PDF/UA-1** targets, where Typst disallows
  embedded PDF images.
- **Included craft helpers:** `get_cmap(tokens, "sequential"|"diverging")`
  (Crameri `batlow`/`vik`-aligned), `label_panels(fig, axs, style="paren"|"nature"|"science")`
  (`ScaledTranslation` physical offsets + `align_ylabels`), `halo_effect(tokens)`,
  `despine_offset(ax, offset_pt=5, trim=False)`, `add_zoom_inset(...)`, and
  `raincloud(...)`.

```python
from figure_style import apply_style, figure_size, load_tokens, label_panels, halo_effect

tokens = load_tokens("resources/tokens.json")
apply_style(tokens)  # STIXGeneral + mathtext.fontset="stix", y-only grid, Type 42
fig, axs = plt.subplot_mosaic([["a", "b"]], figsize=figure_size(tokens, span="single", height_in=2.55), layout="constrained")
...
label_panels(fig, axs, style="paren", tokens=tokens)
fig.savefig("figures/scaling.pdf")  # Keep exact 6.10 in width
```

## Keep visual craft uniform across tiers

- **4-tier stroke ladder:** horizontal gridlines `0.35 pt` (quiet `rule`, behind
  data) < axes and outward ticks `0.65 pt` (`muted`, top/right spines off) <
  reference/secondary lines `0.85–1.1 pt` (dashed/muted) < focal data
  `1.4–1.8 pt` (`accent`).
- **Grayscale & luminance discipline:** The five categorical hues in
  `tokens.json` (`series`) sit in a narrow dark luminance band ($Y \in [0.08, 0.18]$),
  so **never rely on color alone**—always back up hue with line dash, weight,
  marker shape, or direct endpoint labels. Use `stacked_ramp` for stacked bars
  and `sequential_stops` / `diverging_stops` for heatmaps and contours (never
  `jet`, `rainbow`, or red-green maps).
- **Runnable references:** See [quorum-whitepaper.typ](../examples/quorum-whitepaper.typ),
  `examples/registers/` (4 register templates), and `examples/gallery/`
  (`00-gallery-index.typ`, `vol1`–`vol4`, `two-col-gallery.typ`, and
  `build_gallery.py`) for 48 verified publication-grade examples.

## Look at each figure on its own

A page overview hides figure defects. Run `check_whitepaper.py --figures-dir`
and open every close-up at full resolution. Fix anything that fails these:

- The caption's claim is the first thing you notice. One accent marks the
  subject; context stays quiet.
- No label touches a line, a mark, a border, or another label. Every arrow
  starts and ends cleanly on its target.
- Bars start at zero, time is to scale, and compared panels share aligned axes.
- Units, sample size, and period appear in the figure or caption, with variance
  or confidence intervals where they could change the conclusion.
- It survives grayscale printing: dash, weight, shape, or a direct label backs
  up color, and cell text flips light/dark for contrast.
- `alt` states what the figure shows for readers who can't see it.

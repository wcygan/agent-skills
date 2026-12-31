// ============================================================================
// vol2-scaling-tradeoffs-matrices.typ
// Compendium Volume 2: Scaling Laws, Multi-Objective Tradeoffs & Matrices
// 12 publication-grade visualizations (10 exact-width Type 42 Matplotlib PDFs
// + 2 native Lilaq 0.7.0 Typst visualizations) in whitepaper register (6.1 in).
// ============================================================================

#import "../../resources/whitepaper-template.typ": whitepaper
#import "../../resources/tokens.typ": colors, metric-strip
#import "../../resources/plots.typ": small-multiples, stacked-area

#show: whitepaper.with(
  title: "Scaling Laws, Multi-Objective Tradeoffs, and Evaluation Matrices",
  subtitle: "Compendium Volume 2: Twelve publication-grade patterns spanning power-law envelopes, hardware rooflines, dense matrices, and simplex budgets",
  authors: (
    (name: "Editorial & Scientific Visualization Group", affiliation: "Typst & Vector Graphics Compendium"),
  ),
  date: "December 2026",
  doc-id: "COMPENDIUM VOL. 2 · SCALING, TRADEOFFS & MATRICES",
  register: "whitepaper",
  columns: 1,
  abstract: [
    Quantitative systems and machine-learning papers succeed or fail on whether their core empirical figures remain legible at exact print column width without visual distortion. Volume 2 of the forty-eight-visualization compendium demonstrates twelve high-impact scientific forms spanning log-log power-law scaling, hardware rooflines, split-axis outliers, joint 2D densities, retrieval and correlation matrices, multi-facet ghost-curve grids, response surfaces, classifier calibration, diurnal composition, and three-way simplex budgets. Every figure shares one token palette, STIX/Libertinus serif parity, perceptual Crameri colormaps, and redundant grayscale-safe coding.
  ],
  bib: bibliography("refs.bib"),
)

#metric-strip((
  (label: "Volume Scope", value: "12 Figures", note: "10 Python PDF · 2 Lilaq"),
  (label: "Column Parity", value: "6.10 in", note: "1:1 Type 42 vector PDFs"),
  (label: "Color Standard", value: "Crameri", note: "batlow & vik perceptual maps"),
  (label: "Craft Floor", value: "0 Warnings", note: "Grayscale-safe · direct labels"),
))

= Scaling Laws, Hardware Roofs, and Extreme Outliers

Empirical scaling studies and hardware characterizations span several orders of magnitude, making linear axes useless unless regimes are transformed or cleanly split @tufte2001visual. Figures 1 through 3 demonstrate three complementary techniques for multi-decade data: dual log-log power laws with explicit slope geometry, two-regime hardware rooflines, and honest split-linear axes for extreme tail outliers.

== Compute Scaling and IsoFLOP Envelopes

Power-law fits on logarithmic coordinates invite eyeballing errors unless the fitted exponent is anchored geometrically. @fig:scaling pairs a compute-scaling frontier on the left with four fixed-compute IsoFLOP U-curves on the right @wilke2019fundamentals. Placing the geometric slope triangle cleanly below the frontier makes the exponent $alpha = -0.34$ directly verifiable over two compute decades, while direct budget labels and a dashed compute-optimal trajectory reveal how optimal parameter count scales as $N_"opt" prop C^0.50$.

#figure(
  placement: top,
  alt: "Two-panel scaling figure: panel (a) shows log-log reducible loss versus training compute with a slope triangle of alpha equals minus 0.34; panel (b) shows four Chinchilla IsoFLOP U-curves from 10^19 to 10^22 FLOPs connected by a compute-optimal frontier.",
  caption: [Dual-panel compute scaling law and IsoFLOP parameter envelope, anchoring the fitted exponent ($alpha = -0.34$) with an explicit slope triangle and compute-optimal frontier.],
  image("figures/fig01_scaling_isoflop.pdf", width: 100%),
) <fig:scaling>

== Hardware Roofline Performance Bounds

Comparing heterogeneous GPU kernels by raw throughput alone hides whether a workload is limited by off-chip memory bandwidth or tensor arithmetic. @fig:roofline plots six inference and training kernels on an H100 SXM FP16 roofline whose 3.35 TB/s HBM3e bandwidth ramp meets the 989 TFLOP/s compute ceiling at a ridge point of 295 FLOPs/byte. Distinct marker shapes reinforce memory-bound versus compute-bound membership in grayscale, and white-haloed direct labels eliminate any need for a detached legend.

#figure(
  placement: top,
  alt: "Log-log roofline performance model for an H100 SXM GPU showing the 3.35 TB/s HBM3e bandwidth ceiling, 989 TFLOP/s FP16 compute peak, ridge at 295 FLOPs per byte, and six labeled kernels from KV Decode to Dense Prefill.",
  caption: [H100 SXM FP16 roofline model contrasting memory-bound decode kernels against compute-bound prefill and grouped GEMM operations around the 295 FLOPs/byte ridge.],
  image("figures/fig02_roofline.pdf", width: 100%),
) <fig:roofline>

== Split-Scale Axes for Extreme Tail Outliers

When a single failure mode exceeds normal latencies by more than twentyfold, a unified linear axis crushes every baseline into an indistinguishable sliver while a logarithmic axis obscures small relative gains @dean2013tail. @fig:broken uses a horizontal split linear axis marked with matching diagonal break slashes across both the bottom spine and the interrupted outlier bar, preserving millimeter precision across the 24.8–54.2 ms normal regime while honestly reporting the 1,420 ms unmitigated garbage-collection pause.

#figure(
  placement: none,
  alt: "Horizontal split-axis bar chart comparing five consensus configurations between 24.8 ms and 54.2 ms on the left linear panel against a 1,420 ms unmitigated GC pause on the right outlier panel separated by diagonal break slashes.",
  caption: [Split-scale P99.9 commit latency comparison preserving linear resolution across 24.8–54.2 ms baselines while exposing a 1,420 ms garbage-collection outlier without scale distortion.],
  image("figures/fig03_broken_axis.pdf", width: 100%),
) <fig:broken>

= Joint Densities, Retrieval Grids, and Correlation Matrices

Once sample sizes reach tens of thousands of observations or evaluations span two-dimensional parameter grids, overplotted scatter marks and rainbow heatmaps introduce perceptual artifacts @crameri2020misuse. Figures 4 through 6 apply hexagonal binning with marginals, sequential perceptual ramps, and masked diverging matrices to keep high-density evidence readable in both color and monochrome print.

== Joint 2D Hexbin Density with Marginal Distributions

Scatter plots of 25,000 requests saturate into solid blobs that hide where queueing behavior transitions from steady state into congestion. @fig:hexbin aggregates all 25,000 operations into logarithmically colored hexagonal bins paired with aligned top and right marginal histograms. The perceptual Crameri sequential ramp immediately reveals both the dense low-latency core below 30 in-flight operations and the secondary congestion plume crossing the 75 ms SLO threshold.

#figure(
  placement: top,
  alt: "Hexbin joint density plot of 25,000 operations showing in-flight queue depth versus commit latency with aligned top and right marginal histograms, a 75 ms SLO line, and an annotated congestion knee.",
  caption: [Joint 2D hexagonal density and marginal histograms across 25,000 requests, exposing the nonlinear queueing knee where commit latency breaches the 75 ms SLO.],
  image("figures/fig04_hexbin_marginals.pdf", width: 100%),
) <fig:hexbin>

== Annotated Long-Context Retrieval Heatmaps

Long-context Needle-in-a-Haystack (NIAH) evaluations routinely suffer from glaring red-green palettes that exclude color-vision-deficient readers and obscure mid-range recall drops. @fig:niah maps exact-match recall across context lengths from 4k to 512k tokens and document depths from 0% to 100% using a monotonic Crameri `batlow`-aligned ramp. Automatic luminance-based ink inversion keeps every cell value legible, isolating the 68–83% mid-depth degradation at 256k–512k tokens.

#figure(
  placement: none,
  alt: "Annotated Needle-in-a-Haystack heatmap across context lengths from 4k to 512k tokens and needle depths from 0% to 100% using a perceptual sequential colormap, showing 99 to 100% recall up to 64k and a dip to 68% at 512k and 60% depth.",
  caption: [Needle-in-a-Haystack exact-match recall heatmap with perceptually uniform sequential shading and automatic light/dark cell contrast across context lengths and document depths.],
  image("figures/fig05_niah_heatmap.pdf", width: 100%),
) <fig:niah>

== Masked Diverging Correlation Matrices

A full square correlation matrix repeats every off-diagonal entry twice and wastes visual ink on trivial unit diagonals. @fig:corr masks the upper triangle, places variable names directly along the diagonal for low-friction lookup, and encodes Spearman rank correlations with a zero-centered Crameri `vik` diverging ramp. Bold significance markers ($p < 0.05$ and $p < 0.01$) confirm that queue depth ($rho = +0.84$) and WAN jitter ($rho = +0.71$) drive P99 latency while aggressive hedging and batching restore goodput.

#figure(
  placement: top,
  alt: "Lower-triangle Spearman correlation matrix across seven cluster telemetry metrics using a zero-centered blue-to-rust diverging colormap with annotated coefficients and significance stars.",
  caption: [Lower-triangle Spearman correlation matrix across 1,440 telemetry windows using a zero-centered diverging palette, diagonal variable labels, and explicit significance markers.],
  image("figures/fig06_corr_matrix.pdf", width: 100%),
) <fig:corr>

= Multi-Facet Workloads and Parameter Sensitivity

Evaluating a mechanism across six heterogeneous workloads or tuning coupled control parameters requires layouts that preserve cross-panel comparability without cluttering a single axis @tufte2001visual. Figures 7 and 8 combine native Typst Lilaq small multiples with a dual-panel Python sensitivity and response-surface analysis.

== Three-by-Two Small Multiples with Ghost Reference Curves

Plotting six workload sweeps on one set of axes creates an unreadable spaghetti hairball, yet separating them onto independent scales destroys comparison. @fig:multiples uses native Lilaq `0.7.0` with `#show: lq.layout` spine synchronization to render a 3#sym.times 2 shared-axis grid where each panel highlights its focal workload in accent blue while repeating all five peer curves as muted `#d5d9de` ghosts. White-backed endpoint pills prevent peak values from colliding with peer traces or the 75 ms SLO threshold.

#let workload-x = (10, 20, 30, 40, 50, 60)
#let workload-panels = (
  (tag: "(a)", title: [OLTP Write],      y: (19.2, 24.0, 30.5, 39.0, 48.2, 58.4)),
  (tag: "(b)", title: [Point Read],      y: (12.0, 14.8, 18.2, 22.5, 27.6, 33.8)),
  (tag: "(c)", title: [Analytics Scan],  y: (26.0, 34.5, 44.0, 56.2, 69.5, 84.1)),
  (tag: "(d)", title: [Fan-Out RPC],     y: (22.5, 29.0, 36.8, 46.5, 58.0, 71.2)),
  (tag: "(e)", title: [Burst Ingest],    y: (24.0, 33.0, 45.2, 60.4, 78.0, 96.5)),
  (tag: "(f)", title: [Failover Drill],  y: (28.5, 35.0, 42.6, 51.0, 60.2, 68.4)),
)

#figure(
  placement: top,
  alt: "Three-by-two small multiples grid of P99 commit latency across six workloads from 10k to 60k ops/s, highlighting each focal workload in blue against muted grey ghost curves of the five peer workloads and a 75 ms SLO dashed line.",
  caption: [Native Lilaq 3#sym.times 2 small multiples comparing six cluster workloads on locked shared axes, pairing each focal trace with muted peer ghost curves and a 75 ms SLO ceiling.],
  small-multiples(
    workload-x,
    workload-panels,
    columns: 3,
    x-label: [Offered load (k ops/s)],
    y-label: [P99 commit latency (ms)],
    ylim: (0, 110),
    panel-height: 76pt,
    reference: (75.0, [75 ms SLO]),
    ghost-note: [Muted curves: peer workloads],
  ),
) <fig:multiples>

== One-at-a-Time Sensitivity and 2D Response Surface

Multi-parameter tuning studies benefit from pairing a global one-at-a-time screening ranker with a joint interaction surface over the dominant pair. @fig:tornado ranks six controller parameters in panel (a) by their signed P99 latency swing around nominal operation, showing that hedge timeout ($-9.6$ to $+11.4$ ms) and batch cap ($-7.2$ to $+8.5$ ms) dominate total variance. Panel (b) maps their coupled contour basin, isolating the smooth optimum at a 14 ms hedge timeout and 64-operation batch cap.

#figure(
  placement: top,
  alt: "Two-panel sensitivity figure: panel (a) is a horizontal tornado chart ranking six controller parameters by signed P99 latency delta; panel (b) is a 2D contour response surface over hedge timeout and batch cap marking the optimum at 14 ms and 64 ops.",
  caption: [Coupled parameter sensitivity analysis combining a signed one-at-a-time tornado chart with the joint two-dimensional P99 response surface and optimal operating point.],
  image("figures/fig08_tornado_contour.pdf", width: 100%),
) <fig:tornado>

= Classifier Evaluation, Temporal Composition, and Budget Tradeoffs

Production adaptive controllers increasingly rely on learned straggler predictors alongside explicit capacity-planning budgets. Figures 9 through 12 cover classifier discrimination under class imbalance, probability calibration diagnostics, native Typst diurnal composition bands, and three-way resource simplex geometry.

== ROC and Precision–Recall with Iso-$F_1$ Contours

Under rare-event straggler prevalence (14%), Receiver Operating Characteristic (ROC) curves can make weak classifiers look deceptively strong because large true-negative counts depress the false-positive rate @wilke2019fundamentals. @fig:roc-pr pairs ROC (AUC) directly beside Precision–Recall (AP) with dashed iso-$F_1$ reference curves ($F_1 in {0.4, 0.6, 0.8}$) and the 0.14 prevalence floor. Redundant line styles preserve clear separation across all four detectors even when printed in grayscale, showing GNN-Pacer sustaining 0.90 average precision versus 0.52 for static thresholds.

#figure(
  placement: top,
  alt: "Dual-panel classifier evaluation: panel (a) shows ROC curves with AUC values from 0.70 to 0.95; panel (b) shows Precision-Recall curves with dashed iso-F1 contours at 0.4, 0.6, and 0.8 and a 0.14 prevalence baseline.",
  caption: [Dual-panel straggler-detector evaluation pairing ROC (AUC) with Precision–Recall (AP) and iso-$F_1$ contours to expose performance separation under 14% event prevalence.],
  image("figures/fig09_roc_pr.pdf", width: 100%),
) <fig:roc-pr>

== Reliability Diagram with Confidence Histogram

High AUC alone does not guarantee that predicted probabilities can safely drive hedged-request cost thresholds; overconfident scores trigger unnecessary replica fan-out. @fig:calibration aligns a reliability curve directly above its ten-bin confidence histogram on one shared horizontal axis. Shading the overconfidence gap makes temperature scaling's reduction in Expected Calibration Error (from $"ECE" = 0.079$ to $0.018$) visually immediate while the lower histogram confirms where prediction mass concentrates.

#figure(
  placement: top,
  alt: "Stacked reliability diagram and confidence histogram across 9,000 predictions comparing temperature-scaled probabilities (ECE 0.018) against uncalibrated probabilities (ECE 0.079) with shaded overconfidence gap.",
  caption: [Probability calibration reliability diagram aligned with its sample-count confidence histogram, highlighting how temperature scaling collapses overconfidence error from 0.079 to 0.018.],
  image("figures/fig10_calibration.pdf", width: 100%),
) <fig:calibration>

== Diurnal Resource Composition via Native Stacked Bands

Tracking how fixed cluster capacity shifts across competing workloads over a 24-hour cycle requires continuous part-to-whole composition without forcing readers to cross-reference a detached color key. @fig:stream uses `stacked-area` from `resources/plots.typ` (Lilaq `0.7.0` `lq.fill-between` bands styled from `tokens.json`) with direct in-band labels placed inside each layer's widest horizontal pocket. Overnight maintenance windows absorb 26–32% of CPU for background compaction while throttling cleanly to 7% during peak daytime serving.

#let diurnal-hours = (0, 2, 4, 6, 8, 10, 12, 14, 16, 18, 20, 22, 24)
#let diurnal-layers = (
  (
    label: [Online Serving],
    y: (24, 21, 19, 24, 38, 50, 56, 58, 55, 48, 39, 31, 25),
    fill: rgb("#1d4f91").lighten(10%),
    ink: colors.paper,
    lx: 14.0, ly: 28.0, bold: true,
  ),
  (
    label: [Quorum Replication],
    y: (14, 13, 12, 14, 18, 21, 22, 22, 21, 20, 18, 16, 15),
    fill: rgb("#285d6c").lighten(18%),
    ink: colors.paper,
    lx: 14.0, ly: 69.0, bold: false,
  ),
  (
    label: [Background Compaction],
    y: (29, 32, 31, 24, 14, 8, 7, 7, 8, 11, 16, 22, 28),
    fill: rgb("#c98a5b").lighten(14%),
    ink: colors.ink,
    lx: 3.8, ly: 48.0, bold: false,
  ),
  (
    label: [Idle Headroom],
    y: (33, 34, 38, 38, 30, 21, 15, 13, 16, 21, 27, 31, 32),
    fill: rgb("#e6e2d8"),
    ink: colors.muted,
    lx: 4.5, ly: 83.0, bold: false,
  ),
)

#figure(
  placement: none,
  alt: "Native Lilaq stacked area chart showing 24-hour cluster CPU allocation across Online Serving, Quorum Replication, Background Compaction, and Idle Headroom summing to 100%, with direct in-band labels.",
  caption: [Native Lilaq 24-hour diurnal cluster CPU allocation showing background compaction yielding smoothly to peak online serving and quorum replication with direct in-band labels.],
  stacked-area(
    diurnal-hours,
    diurnal-layers,
    x-label: [Hour of day (UTC)],
    y-label: [Cluster CPU allocation share (%)],
    xlim: (0, 24),
    x-ticks: ((0, [00:00]), (6, [06:00]), (12, [12:00]), (18, [18:00]), (24, [24:00])),
    height: 155pt,
  ),
) <fig:stream>

== Three-Way Resource Budget Simplex

When total deployment cost or latency budget partitions across three constrained shares summing to 100%—compute, memory, and network—paired bar charts obscure feasible operating envelopes. @fig:ternary projects five architectural configurations onto an equilateral barycentric simplex with 20% gridlines and a shaded convex feasible SLO region ($"P99" <= 75$ ms). Direct coordinate annotations immediately distinguish the optimal balanced pacing point (`40/38/22`) inside the feasible basin from unbalanced compute-, memory-, or network-saturated deployments outside it.

#figure(
  placement: top,
  alt: "Equilateral ternary simplex diagram mapping Compute, Memory, and Network budget shares summing to 100%, with a shaded feasible SLO region containing Paced-Opt (40/38/22) and Balanced (34/33/33), and three infeasible corner configurations outside.",
  caption: [Three-way resource budget simplex mapping compute, memory, and network shares onto a shaded feasible SLO basin ($"P99" <= 75$ ms) alongside five labeled cluster configurations.],
  image("figures/fig12_ternary_simplex.pdf", width: 100%),
) <fig:ternary>

= Summary of Tier Choices

Across all twelve figures in Volume 2, two structural principles keep visual craft uniform at exact 6.10 in print width: native Lilaq `0.7.0` handles data-driven multi-panel grids (@fig:multiples) and clean diurnal stacked bands (@fig:stream) with zero external build steps, while exact-width Type 42 Matplotlib PDFs driven by `resources/figure_style.py` handle high-sample density binning, perceptual Crameri colormaps, split-axis breaks, contour surfaces, and barycentric simplex geometry without post-hoc rescaling @bringhurst2012elements.

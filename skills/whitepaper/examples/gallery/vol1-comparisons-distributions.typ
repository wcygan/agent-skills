// Volume 1: Comparisons, Rankings & Distributions (12 Publication Visualizations)
// Part of the 48-Visualization Typst & LaTeX Whitepaper Compendium.

#import "../../resources/whitepaper-template.typ": whitepaper
#import "../../resources/tokens.typ": colors, callout, metric-strip
#import "../../resources/figures-extended.typ": (
  lollipop-chart,
  tornado-chart,
  waterfall-chart,
  forest-plot,
  bullet-chart,
  marimekko-chart,
  waffle-chart,
)
#import "../../resources/plots.typ": ecdf-ks-chart, rliable-chart

#show: whitepaper.with(
  title: "Comparisons, Rankings & Distributions",
  subtitle: "Volume 1 of the Publication Visualization Compendium: Twelve Statistical Patterns in Pure Typst, Lilaq, and Python Vector PDFs",
  authors: (
    (name: "Systems Visualization Working Group", affiliation: "Distributed Consensus & Performance Lab"),
  ),
  date: "December 2026",
  doc-id: "Compendium · Vol. 1 of 4",
  register: "whitepaper",
  columns: 1,
  abstract: [
    Quantitative research papers live or die by how clearly they compare competing systems, attribute improvements to individual mechanisms, and expose distributional tails rather than hiding them behind bar-chart means. This volume presents twelve distinct, publication-grade visualization patterns spanning magnitude rankings, signed ablation deltas, cumulative bridges, meta-analytic effect intervals, KPI target gauges, variable-width mosaics, unit-proportion grids, empirical distribution functions, stratified bootstrap summaries, rank trajectories, ridgeline densities, and quantile diagnostics. Every chart shares one typographic and color-token contract across pure Typst (Tier 1), Lilaq (Tier 2), and exact-width Type 42 Matplotlib PDFs (Tier 3).
  ],
  bib: bibliography("refs.bib"),
)

#metric-strip((
  (label: "Visualizations", value: "12", note: "Zero duplicate chart idioms"),
  (label: "Tier Split", value: "7 / 2 / 3", note: "Pure Typst · Lilaq · Python PDF"),
  (label: "Target Width", value: "6.10 in", note: "1:1 physical column geometry"),
  (label: "Color Safety", value: "WCAG AA+", note: "Grayscale & Crameri batlow/vik"),
))

= Magnitude, Delta, and Attribution Comparisons

When comparing distributed consensus engines across wide-area networks @lamport1998part @ongaro2014raft @moraru2013epaxos, ordinary bar charts carry unnecessary ink weight while obscuring differences in sign, cumulative attribution, and regional variance. Four pure-Typst comparison idioms resolve these failure modes without external dependencies.

== Ranked Throughput via Cleveland Lollipop Plots

Cleveland dot and lollipop plots replace thick rectangular bars with crisp hairlines and circular endpoints, letting readers scan eight competing protocols with minimal visual clutter @bringhurst2012elements. In @fig:lollipop, `Paced-Quorum` sustains 78.4 kops/s across a five-region mesh, exceeding the 60.0 kops/s cluster capacity goal and outperforming synchronous Raft by 61%.

#figure(
  placement: none,
  alt: "Cleveland lollipop plot ranking eight distributed consensus protocols by sustained throughput from 34.2 to 78.4 kops/s against a 60 kops/s capacity goal.",
  caption: [Sustained five-region throughput across eight consensus implementations; `Paced-Quorum` leads at 78.4 kops/s above the 60.0 kops/s target.],
  lollipop-chart(
    (
      ([Paced-Quorum], 78.4),
      ([Hedged-Raft], 67.2),
      ([EPaxos-Opt], 59.6),
      ([Multi-Paxos], 54.8),
      ([Batch-Raft], 51.4),
      ([Raft-Sync], 48.6),
      ([Paxos-WAN], 41.2),
      ([Chain-Rep], 34.2),
    ),
    highlight: 0,
    unit: "kops/s",
    reference: (60.0, [60 kops/s goal]),
  ),
) <fig:lollipop>

== Signed Ablation Deltas via Diverging Tornado Charts

Single-direction bars hide regressions when evaluating individual protocol toggles. @fig:tornado centers seven ablation changes around a strong zero spine, encoding throughput gains in `accent` navy and regressions in `warn` rust so reviewers immediately distinguish net contributors (adaptive hedge pacing at +24.8%) from harmful simplifications (disabling lease reads at −18.6%).

#figure(
  placement: none,
  alt: "Diverging tornado bar chart showing signed throughput percentage deltas across seven protocol ablations ranging from minus 18.6 percent to plus 24.8 percent.",
  caption: [Signed throughput change relative to the `Raft-Sync` baseline across seven isolated ablations, contrasting `accent` gains against `warn` regressions.],
  tornado-chart(
    (
      ([Adaptive Hedge Pacing], 24.8),
      ([Pipelined Log Append], 18.2),
      ([Quorum Fast-Path], 12.6),
      ([Zero-Copy Framing], 7.4),
      ([Strict Per-Op Fsync], -6.8),
      ([Global Clock Barrier], -12.4),
      ([Disable Leader Leases], -18.6),
    ),
    positive-label: [Throughput Gain],
    negative-label: [Throughput Regression],
  ),
) <fig:tornado>

== Cumulative Attribution via Waterfall Bridges

When a system combines several optimizations to tame tail latency @dean2013tail, readers need to verify that individual savings add cleanly to the headline improvement. @fig:waterfall traces the cumulative P99.9 commit-latency bridge from an unoptimized 241 ms baseline through pacing (−78 ms), straggler hedging (−64 ms), and adaptive batching (−44 ms) down to 55 ms—crossing comfortably below the 75 ms SLO threshold.

#figure(
  placement: top,
  alt: "Waterfall bridge chart stepping cumulative P99.9 latency from 241 ms baseline down by 78 ms pacing, 64 ms hedging, and 44 ms batching to 55 ms final below a 75 ms SLO line.",
  caption: [Cumulative P99.9 latency reduction bridge from 241 ms baseline to 55 ms final, with dotted step connectors verifying exact additive attribution.],
  waterfall-chart(
    (
      (label: [Baseline\ Raft-Sync], value: 241, kind: "total"),
      (label: [Adaptive\ Pacing], value: -78, kind: "delta"),
      (label: [Straggler\ Hedging], value: -64, kind: "delta"),
      (label: [Dynamic\ Batching], value: -44, kind: "delta"),
      (label: [Final\ Paced-Q], value: 55, kind: "total"),
    ),
    reference: (75.0, [75 ms SLO]),
  ),
) <fig:waterfall>

== Multi-Region Effect Sizes via Forest Plots

Reporting a single aggregate speedup conceals geographic heterogeneity across WAN topologies @corbett2012spanner. Borrowed from clinical meta-analysis, @fig:forest plots the P99.9 latency reduction and 95% confidence interval for six independent regional deployments alongside inverse-variance sample weights, summarizing the cross-region effect in the bottom pooled diamond (−76.4 ms, 95% CI [−82.8, −70.0] ms).

#figure(
  placement: none,
  alt: "Forest plot of P99.9 latency reductions with 95 percent confidence intervals across six geographic deployments and a pooled accent summary diamond at minus 76.4 ms.",
  caption: [Regional P99.9 latency reductions versus `Raft-Sync` with 95% confidence intervals, sample-weighted squares, and inverse-variance pooled summary diamond.],
  forest-plot(
    (
      (label: [US-East (VA)], est: -68.4, lo: -78.2, hi: -58.6, weight: 24.5),
      (label: [EU-West (IE)], est: -74.2, lo: -85.6, hi: -62.8, weight: 21.0),
      (label: [AP-East (TYO)], est: -86.5, lo: -99.4, hi: -73.6, weight: 17.8),
      (label: [EU-Central (DE)], est: -71.0, lo: -84.2, hi: -57.8, weight: 15.2),
      (label: [US-West (OR)], est: -64.8, lo: -79.0, hi: -50.6, weight: 12.6),
      (label: [SA-East (SP)], est: -94.2, lo: -112.4, hi: -76.0, weight: 8.9),
    ),
    (label: [Pooled Effect], est: -76.4, lo: -82.8, hi: -70.0),
    xlim: (-120, 10),
  ),
) <fig:forest>

= Targets, Proportions, and Unit Composition

Executive summaries and operational audits frequently evaluate heterogeneous service-level objectives and categorical incident breakdowns. Three compact pure-Typst layouts convey target attainment and joint proportions without resorting to space-wasting gauges or unreadable pie charts.

== Multi-SLO Attainment via Stephen Few Bullet Charts

Stephen Few's bullet chart packs qualitative performance bands (poor, acceptable, good), an actual measurement bar, and a perpendicular target tick into a single compact strip. @fig:bullet scores four production SLOs on normalized 0–100% attainment scales with explicit native-unit readouts on the right; three metrics clear their SLO targets while cross-region failover recovery (82% of budget) remains just short of its 88% target.

#figure(
  placement: top,
  alt: "Stephen Few bullet chart evaluating four production SLO metrics against poor, acceptable, and good bands with actual performance bars and target ticks.",
  caption: [Operational SLO scorecard using Stephen Few bullet gauges; three targets are exceeded while failover recovery trails its 88% benchmark.],
  bullet-chart((
    (label: [Tail Headroom], sub: [100 − P99/SLO], actual: 91, target: 80, max: 100, bands: (55, 78, 100), display: [44.6 ms], target-display: [≤ 75 ms], met: true),
    (label: [Sustained Rate], sub: [Cluster kops/s], actual: 88, target: 75, max: 100, bands: (50, 75, 100), display: [78.4k], target-display: [≥ 60k], met: true),
    (label: [Quorum Efficiency], sub: [Useful WAN bytes], actual: 94, target: 85, max: 100, bands: (60, 82, 100), display: [94.2%], target-display: [≥ 85%], met: true),
    (label: [Failover Recovery], sub: [Sub-500 ms budget], actual: 82, target: 88, max: 100, bands: (55, 80, 100), display: [540 ms], target-display: [≤ 500 ms], met: false),
  )),
) <fig:bullet>

== Joint Traffic Share and SLA Mix via Marimekko Mosaics

Standard 100% stacked columns treat a tiny region identically to the primary traffic hub. @fig:marimekko encodes regional request share directly in column width (US-East carries 34% of global traffic versus SA-East at 8%) while stacking SLA compliance tiers vertically, revealing that although SA-East has the highest breach rate (14%), US-East and AP-East generate a larger absolute volume of elevated-latency requests.

#figure(
  placement: none,
  alt: "Marimekko variable-width mosaic chart mapping five regions by traffic share on the x-axis and SLA compliance tiers on the y-axis.",
  caption: [Joint distribution of global request volume (column width) and SLA latency tier (column height) across five deployment regions.],
  marimekko-chart(
    (
      (name: [US-East], share: 34, segments: (74, 21, 5)),
      (name: [EU-West], share: 26, segments: (68, 25, 7)),
      (name: [AP-East], share: 19, segments: (58, 32, 10)),
      (name: [EU-Cent.], share: 13, segments: (64, 28, 8)),
      (name: [SA-East], share: 8, segments: (52, 34, 14)),
    ),
    ([Fast (\< 50 ms)], [On-SLO (50–75 ms)], [Breach (> 75 ms)]),
  ),
) <fig:marimekko>

== Discrete Incident Taxonomy via 10×10 Waffle Grids

When sample counts are small or percentages represent concrete operational events, unit-square waffle grids anchor proportional judgment far more accurately than circular wedges. @fig:waffle classifies 100 recorded tail-latency incidents into four root causes using our grayscale-safe `stacked_ramp` tokens, showing that host garbage-collection pauses (44%) and WAN link congestion (27%) account for nearly three-quarters of all tail excursions.

#figure(
  placement: none,
  alt: "10 by 10 unit proportion waffle grid classifying 100 tail-latency incidents into GC stalls 44 percent, WAN congestion 27 percent, leader stepdowns 17 percent, and disk fsync spikes 12 percent.",
  caption: [Root-cause composition of 100 consecutive tail-latency incidents encoded as a 10×10 unit grid with direct counts.],
  waffle-chart((
    (label: [Host GC / CPU Stall], count: 44, note: [Single-replica pause > 40 ms]),
    (label: [WAN Congestion], count: 27, note: [Cross-ocean queue buildup]),
    (label: [Leader Stepdown], count: 17, note: [Lease expiry & election]),
    (label: [Disk Fsync Spike], count: 12, note: [NVMe compaction jitter]),
  )),
) <fig:waffle>

= Distributions, Bootstrap Intervals, and Rank Dynamics

Means and point estimates fail whenever latency distributions exhibit heavy tails, multimodality, or run-to-run evaluation variance @dean2013tail. The final five visualizations combine Tier 2 Lilaq (`0.7.0`) native plots with Tier 3 Matplotlib Type 42 vector PDFs to inspect complete empirical distributions, stratified bootstrap confidence intervals, and longitudinal rank dynamics.

== Empirical CDF Comparison with Kolmogorov–Smirnov Separation

An empirical cumulative distribution function displays every quantile simultaneously without bin-width artifacts. Built natively in Lilaq (`0.7.0`), @fig:ecdf compares `Paced-Quorum` against `Raft-Sync` across the full latency support and marks the exact supremum vertical separation directly in document math typography: $D_"KS" = 0.46$ ($p < 10^(-4)$) at 44 ms, while 99.4% of `Paced-Quorum` commits finish within the 75 ms SLO compared to 83.2% under `Raft-Sync`.

#figure(
  placement: top,
  alt: "Empirical CDF comparison plot in Lilaq showing Paced-Quorum shifted left of Raft-Sync with a vertical Kolmogorov-Smirnov gap annotation D_KS equals 0.46 at 44 ms.",
  caption: [Empirical cumulative latency distributions in Lilaq (`0.7.0`) highlighting the maximum Kolmogorov–Smirnov separation $D_"KS" = 0.46$ at $x = 44$ ms.],
  ecdf-ks-chart(
    (12, 16, 20, 24, 28, 32, 36, 40, 44, 50, 56, 62, 68, 75, 84, 96, 115, 140),
    (0.00, 0.04, 0.14, 0.30, 0.48, 0.64, 0.76, 0.84, 0.89, 0.94, 0.97, 0.985, 0.991, 0.994, 0.997, 0.999, 1.00, 1.00),
    (14, 20, 26, 32, 38, 44, 50, 58, 66, 75, 85, 96, 108, 120, 132, 142),
    (0.00, 0.02, 0.08, 0.18, 0.31, 0.43, 0.54, 0.66, 0.76, 0.83, 0.89, 0.94, 0.97, 0.988, 0.996, 1.00),
    ks-x: 44.0,
    ks-y-lo: 0.43,
    ks-y-hi: 0.89,
    ks-val: "0.46",
    slo-ms: 75.0,
  ),
) <fig:ecdf>

== Stratified Bootstrap Intervals (`rliable` Style)

Following the NeurIPS evaluation methodology popularized by `rliable`, @fig:rliable aligns three complementary aggregate metrics—Interquartile Mean (IQM), Median normalized score, and Optimality Gap (lower is better)—across five consensus algorithms using `#show: lq.layout` so inner plot spines align exactly across panels. Non-overlapping 95% stratified bootstrap intervals confirm that `Paced-Quorum` achieves both the highest IQM (0.93) and the smallest optimality gap (0.07).

#figure(
  placement: none,
  alt: "Three-panel rliable-style horizontal stratified bootstrap 95 percent interval plot comparing five algorithms across IQM, Median, and Optimality Gap.",
  caption: [Stratified 95% bootstrap confidence intervals across five algorithms for IQM (higher better), Median (higher better), and Optimality Gap (lower better).],
  rliable-chart(
    ([Paced-Quorum], [Hedged-Raft], [EPaxos-Opt], [Raft-Sync], [Paxos-WAN]),
    (
      (
        title: [IQM ↑],
        xlim: (0.45, 1.00),
        ticks: (0.5, 0.7, 0.9),
        intervals: ((0.90, 0.93, 0.96), (0.81, 0.84, 0.87), (0.72, 0.76, 0.80), (0.60, 0.64, 0.68), (0.51, 0.55, 0.59)),
      ),
      (
        title: [Median ↑],
        xlim: (0.45, 1.00),
        ticks: (0.5, 0.7, 0.9),
        intervals: ((0.89, 0.92, 0.95), (0.80, 0.83, 0.87), (0.70, 0.75, 0.79), (0.58, 0.63, 0.68), (0.49, 0.54, 0.59)),
      ),
      (
        title: [Opt. Gap ↓],
        xlim: (0.00, 0.52),
        ticks: (0.0, 0.2, 0.4),
        intervals: ((0.04, 0.07, 0.10), (0.12, 0.16, 0.20), (0.19, 0.24, 0.28), (0.31, 0.36, 0.41), (0.40, 0.45, 0.49)),
      ),
    ),
  ),
) <fig:rliable>

== Longitudinal Rank Dynamics via Sigmoidal Bump Charts

Ordinal leaderboards evolve across releases as engineering optimizations land. Rendered at exact 6.10 in × 2.50 in dimensions with monotone cubic Hermite splines (`PchipInterpolator`) and white halo crossings, @fig:bump tracks six consensus engines over six evaluation quarters. `Paced-Quorum` climbs from rank \#5 in Q1 '25 to rank \#1 in Q1 '26 following the rollout of adaptive hedge timers, overtaking both `EPaxos-Opt` and `Hedged-Raft`.

#figure(
  placement: none,
  alt: "Sigmoidal bump chart tracking P99.9 latency ranks 1 through 6 for six consensus protocols across six quarters from Q1 25 to Q2 26, with Paced-Quorum rising from rank 5 to rank 1.",
  caption: [Quarterly P99.9 latency rank trajectories rendered with monotone cubic splines and white crossing halos; `Paced-Quorum` ascends from \#5 to \#1.],
  image("figures/bump_ranks.pdf", width: 100%),
) <fig:bump>

== Multimodality Under Load via Ridgeline Joyplots

Scalar quantiles cannot signal when a unimodal latency distribution bifurcates into a bimodal queue-and-stall mixture. @fig:ridgeline stacks six overlapping kernel-density estimates across offered loads from 10k to 60k ops/s using our Crameri `batlow`-aligned sequential ramp. Below 30k ops/s the density stays tight and unimodal; at 40k ops/s and above, a secondary mode emerges near 100–115 ms past the 75 ms SLO as straggler GC pauses compound queueing delay.

#figure(
  placement: none,
  alt: "Six-row ridgeline joyplot of overlapping KDE latency densities from 10k to 60k ops/s showing a secondary bimodal tail hump emerging past the 75 ms SLO at 40k ops/s and above.",
  caption: [Latency density evolution across offered load (10k–60k ops/s) colored with a Crameri `batlow`-aligned ramp, exposing bimodal tail emergence past 40k ops/s.],
  image("figures/ridgeline_load.pdf", width: 100%),
) <fig:ridgeline>

== Tail Normality and Raw Samples via Dual-Panel Q–Q & Beeswarm

Parametric mean-and-variance summaries assume approximate Gaussian symmetry. @fig:qq-beeswarm pairs a normal quantile–quantile diagnostic in panel (a) with a vertical half-violin and deterministic non-overlapping beeswarm ($n = 70$ per protocol) in panel (b). While `Paced-Quorum` tracks the 45° Gaussian reference closely and keeps every sampled commit below the 75 ms SLO, `Raft-Sync` departs sharply above $z = +1.2$ due to an unmitigated upper cluster of straggler stalls.

#figure(
  placement: none,
  alt: "Dual-panel figure: panel a is a normal Q-Q plot showing Raft-Sync departing sharply above the 45-degree Gaussian reference while Paced-Quorum hugs it; panel b shows vertical half-violins paired with non-overlapping beeswarm dots against a 75 ms SLO line.",
  caption: [(a) Normal Q–Q tail diagnostic quantifying heavy-tail departure from Gaussianity and (b) half-violin densities paired with deterministic beeswarm samples ($n = 70$/protocol).],
  image("figures/qq_beeswarm.pdf", width: 100%),
) <fig:qq-beeswarm>

#callout(title: "Tier Selection Summary for Volume 1", tone: "accent")[
  Seven of the twelve charts in this volume (@fig:lollipop through @fig:waffle) compile offline in pure Typst with zero external packages, matching prose typography automatically. Two statistical plots (@fig:ecdf and @fig:rliable) leverage Lilaq (`0.7.0`) for native math annotations and multi-panel spine alignment. Only the three compute-intensive smoothing, KDE, and deterministic point-packing figures (@fig:bump, @fig:ridgeline, and @fig:qq-beeswarm) use Matplotlib Type 42 vector PDFs sized 1:1 from `tokens.json`.
]

// Master Compendium Index — 48-Visualization Typst Whitepaper Compendium
// Summarizes all four verified volumes (Vol 1–Vol 4) across 2 balanced pages.

#import "../../resources/whitepaper-template.typ": whitepaper
#import "../../resources/tokens.typ": colors, fonts, strokes, space, callout, metric-strip

#let tier-badge(label, kind) = {
  let (fg, bg, bd) = if kind == "pure" {
    (colors.accent, colors.accent-soft, colors.accent.lighten(45%))
  } else if kind == "pkg" {
    (rgb("#1f5f5b"), rgb("#edf5f4"), rgb("#9bc2be"))
  } else {
    (colors.warn, colors.warn-soft, colors.warn.lighten(45%))
  }
  box(
    fill: bg,
    stroke: 0.45pt + bd,
    radius: 1.5pt,
    inset: (x: 3.2pt, y: 1.1pt),
    baseline: 8%,
    text(size: 6.5pt, weight: "semibold", fill: fg, hyphenate: false, label),
  )
}

#let index-table(rows) = {
  set text(size: 7.25pt, number-width: "tabular")
  set par(justify: false, leading: 0.48em)
  table(
    columns: (17pt, 108pt, 56pt, 1fr, 112pt),
    align: (left, left, left, left, left),
    stroke: none,
    inset: (x: 3pt, y: 2.35pt),
    table.hline(stroke: strokes.rule + colors.rule-strong),
    table.header(
      text(weight: "semibold", hyphenate: false)[Ref],
      text(weight: "semibold", hyphenate: false)[Visualization],
      text(weight: "semibold", hyphenate: false)[Tier / Engine],
      text(weight: "semibold", hyphenate: false)[Best-Use Scenario],
      text(weight: "semibold", hyphenate: false)[Skill Source],
    ),
    table.hline(stroke: strokes.hairline + colors.rule-strong),
    ..rows.map(r => (
      text(fill: colors.muted, weight: "semibold", r.at(0)),
      text(weight: "medium", fill: colors.ink, hyphenate: false, r.at(1)),
      tier-badge(r.at(2), r.at(3)),
      text(fill: colors.ink, r.at(4)),
      text(font: fonts.mono, size: 6.1pt, fill: colors.muted, hyphenate: false, r.at(5)),
    )).flatten(),
    table.hline(stroke: strokes.rule + colors.rule-strong),
  )
}

#show: whitepaper.with(
  title: "Master Visualization Compendium Index",
  subtitle: "48 Publication-Grade Technical Visuals Across Four Typst Whitepaper Volumes",
  authors: ((name: "Visualization Compendium Group", affiliation: "Typst 0.15 · Shared Token Architecture"),),
  date: "December 2026",
  doc-id: "COMPENDIUM INDEX · 00",
  register: "whitepaper",
)

#show figure: set block(above: 9pt, below: 9pt)
#set figure(gap: 5pt)

#v(-14pt)

#metric-strip((
  (label: "Verified Visuals", value: "48", note: "4 volumes · 34 vol. pages"),
  (label: "Tier 1: Pure Typst", value: "13", note: "Zero external packages"),
  (label: "Tier 2: Typst Pkgs", value: "20", note: "CeTZ · Lilaq · Fletcher · etc."),
  (label: "Tier 3: Python PDF", value: "15", note: "Exact 6.1\" Type 42 vector"),
))

#v(-6pt)

#block(below: 7pt, {
  set text(size: 8.9pt)
  set par(leading: 0.62em)
  [This index catalogs all 48 publication-grade figures and visual tables across Volumes 1–4 (@tab-vol1, @tab-vol2, @tab-vol3, and @tab-vol4), plus the companion two-column specimen (`two-col-gallery.typ`). Each volume compiles from shared `resources/tokens.json` design tokens and passes typography and visual audits with zero findings. Badges mark #tier-badge("Pure Typst", "pure"), #tier-badge("Typst Package", "pkg"), and #tier-badge("Python PDF", "py") recipes.]
})

#figure(
  placement: none,
  kind: table,
  caption: [Volume 1 (`vol1-comparisons-distributions.typ`, 9 pp.): 12 comparison, ranking, and distribution visuals (7 Pure Typst, 2 Lilaq, 3 Python PDF).],
  index-table((
    ("F1", "Cleveland Lollipop Plot", "Pure Typst", "pure", "Ranked 8-system throughput vs. goal", "resources/figures-extended.typ"),
    ("F2", "Diverging Tornado Bar", "Pure Typst", "pure", "Signed ±% ablation gains & regressions", "resources/figures-extended.typ"),
    ("F3", "Cumulative Waterfall Bridge", "Pure Typst", "pure", "Additive tail-latency reduction steps", "resources/figures-extended.typ"),
    ("F4", "Meta-Analytic Forest Plot", "Pure Typst", "pure", "Regional effects, 95% CIs & diamond", "resources/figures-extended.typ"),
    ("F5", "Stephen Few Bullet Chart", "Pure Typst", "pure", "Compact SLO KPIs vs. qualitative bands", "resources/figures-extended.typ"),
    ("F6", "Marimekko Mosaic Chart", "Pure Typst", "pure", "2D traffic share × SLA tier breakdown", "resources/figures-extended.typ"),
    ("F7", "10×10 Waffle Unit Grid", "Pure Typst", "pure", "Exact 100-incident root-cause counts", "resources/figures-extended.typ"),
    ("F8", "Empirical CDF + KS Gap", "Lilaq 0.7", "pkg", [Tail shift w/ native math $D_"KS"$ gap], "resources/plots.typ"),
    ("F9", "rliable Bootstrap Intervals", "Lilaq 0.7", "pkg", "Aligned IQM, Median & Opt. Gap CIs", "resources/plots.typ"),
    ("F10", "Sigmoidal Bump Chart", "Python PDF", "py", "Model rank trajectories over 6 quarters", "gallery/gen_vol1_figs.py"),
    ("F11", "Ridgeline / Joyplot", "Python PDF", "py", "Bimodal tail emergence across load", "gallery/gen_vol1_figs.py"),
    ("F12", "Q-Q + Violin / Beeswarm", "Python PDF", "py", "Heavy-tail normality check + raw points", "gallery/gen_vol1_figs.py"),
  )),
) <tab-vol1>

#figure(
  placement: none,
  kind: table,
  caption: [Volume 2 (`vol2-scaling-tradeoffs-matrices.typ`, 9 pp.): 12 scaling law, multi-objective tradeoff, and matrix visuals (2 Lilaq, 10 Python PDF).],
  index-table((
    ("F1", "Log-Log Scaling + IsoFLOP", "Python PDF", "py", [Power-law frontier & $alpha$ slope triangle], "gallery/gen_vol2_figs.py"),
    ("F2", "H100 FP16 Roofline Model", "Python PDF", "py", "HBM bandwidth vs. compute ceilings", "gallery/gen_vol2_figs.py"),
    ("F3", "Broken-Axis Split-Scale", "Python PDF", "py", "Isolate 10× outlier without crushing base", "gallery/gen_vol2_figs.py"),
    ("F4", "2D Hexbin + Marginals", "Python PDF", "py", "25k-point joint latency/queue density", "gallery/gen_vol2_figs.py"),
    ("F5", "NIAH Retrieval Heatmap", "Python PDF", "py", "Context-length × depth accuracy grid", "gallery/gen_vol2_figs.py"),
    ("F6", "Lower-Triangle Corr. Matrix", "Python PDF", "py", "Zero-centered Spearman r + stars", "gallery/gen_vol2_figs.py"),
    ("F7", "3×2 Ghost Small Multiples", "Lilaq 0.7", "pkg", "6 workloads vs. muted peer reference", "resources/plots.typ"),
    ("F8", "Tornado + 2D Contour", "Python PDF", "py", "Parameter sensitivity + optimal basin", "gallery/gen_vol2_figs.py"),
    ("F9", "Dual ROC + PR Curves", "Python PDF", "py", [Imbalanced AUC, AP & iso-$F_1$ lines], "gallery/gen_vol2_figs.py"),
    ("F10", "Calibration + Hist Diagram", "Python PDF", "py", "Reliability ECE gap + score histogram", "gallery/gen_vol2_figs.py"),
    ("F11", "24-Hour Stacked Area", "Lilaq 0.7", "pkg", "Diurnal cluster resource composition", "resources/plots.typ"),
    ("F12", "Ternary / Simplex Tradeoff", "Python PDF", "py", "3-way Compute/Mem/Net feasible SLO", "gallery/gen_vol2_figs.py"),
  )),
) <tab-vol2>

#pagebreak()

#figure(
  placement: none,
  kind: table,
  caption: [Volume 3 (`vol3-systems-ml-architectures.typ`, 9 pp.): 12 systems, ML, protocol, and hardware schematics (2 Pure Typst, 10 Typst Packages).],
  index-table((
    ("F1", "Transformer Pre-LN Block", "CeTZ 0.5", "pkg", "Residual highways & tensor shapes", "gallery/vol3_figures.typ"),
    ("F2", "FlashAttention HBM/SRAM", "CeTZ 0.5", "pkg", "IO-aware tiling & bandwidth gap", "gallery/vol3_figures.typ"),
    ("F3", "PagedAttention KV-Cache", "CeTZ 0.5", "pkg", "Logical-to-physical COW prefix pages", "gallery/vol3_figures.typ"),
    ("F4", "Raft Consensus FSM", "Fletcher 0.5", "pkg", "Quorum promotion & term step-down", "gallery/vol3_figures.typ"),
    ("F5", "Execution DAG Critical Path", "Fletcher 0.5", "pkg", "Critical-path latency & parallel slack", "gallery/vol3_figures.typ"),
    ("F6", "Quorum TLS 1.3 Sequence", "Chronos 0.3", "pkg", "0-RTT alt/else & bounded retry loop", "gallery/vol3_figures.typ"),
    ("F7", "32-Bit Packet Bitfield", "Bytefield 0.0.9", "pkg", "Wire-level header bits & hex offsets", "gallery/vol3_figures.typ"),
    ("F8", "6-Lane DualPipe Waterfall", "Pure Typst", "pure", "Bidirectional F/B overlap & bubbles", "gallery/vol3_figures.typ"),
    ("F9", "LSM-Tree Compaction Tiers", "CeTZ 0.5", "pkg", "MemTable flush & leveled SSTables", "gallery/vol3_figures.typ"),
    ("F10", "5-Layer Platform Stack", "Pure Typst", "pure", "Runtime tiers + cross-cutting planes", "gallery/vol3_figures.typ"),
    ("F11", "Volume-Scaled Sankey Flow", "CeTZ 0.5", "pkg", "100k req/s fan-out from ingress to SLO", "gallery/vol3_figures.typ"),
    ("F12", "Decision Tree + Leaf Bars", "CeTZ 0.5", "pkg", "Interpretable splits & class purity", "gallery/vol3_figures.typ"),
  )),
) <tab-vol3>

#figure(
  placement: none,
  kind: table,
  caption: [Volume 4 (`vol4-math-tables-editorial.typ`, 7 pp.): 12 math, domain, table, and editorial visuals (4 Pure Typst, 6 Typst Packages, 2 Python PDF).],
  index-table((
    ("F1", "Annotated ELBO Equation", "Mannot 0.4", "pkg", "Color-matched callouts on math terms", "gallery/vol4_visuals.typ"),
    ("F2", "Commutative Pullback Square", "Fletcher 0.5", "pkg", [Universal mediating morphism $exists! h$], "gallery/vol4_visuals.typ"),
    ("F3", "Phase Portrait + SGD Paths", "Python PDF", "py", "Ravine streamlines vs. Momentum path", "gallery/gen_vol4_figs.py"),
    ("F4", "Dual 3D Loss Landscapes", "Python PDF", "py", "Sharp vs. flat basins + base contours", "gallery/gen_vol4_figs.py"),
    ("F5", "Convex Projection Proof", "CeTZ 0.5", "pkg", "Tangent hyperplane & obtuse angle", "gallery/vol4_visuals.typ"),
    ("F6", "3-Set Incident Venn Diagram", "CeTZ 0.5", "pkg", "Compounding outage counts & overlaps", "gallery/vol4_visuals.typ"),
    ("F7", "Sallen-Key Filter Circuit", "CeTZ 0.5", "pkg", "IEEE op-amp schematic & cutoff math", "gallery/vol4_visuals.typ"),
    ("T1", "Flagship ML Leaderboard", "Pure Typst", "pure", "Micro-bars, sparklines & heat cells", "resources/figures.typ"),
    ("T2", "Harvey-Ball Matrix Table", "Pure Typst", "pure", "6 systems × 7 capabilities vector grid", "resources/tokens.typ"),
    ("F8", "26-Week SLA Calendar Grid", "Pure Typst", "pure", "Daily uptime matrix flagging sole dip", "resources/figures-extended.typ"),
    ("F9", "Multi-Track Rollout Timeline", "Pure Typst", "pure", "4 engineering tracks + phase gates", "resources/figures.typ"),
    ("F10", "Tufte Callout Hero Figure", "Lilaq 0.7", "pkg", "Circled plot badges + margin notes", "resources/plots.typ"),
  )),
) <tab-vol4>

#v(2pt)

#callout(title: "Tier Selection Guide & Build Command", tone: "accent")[
  #set text(size: 8.5pt)
  #set par(leading: 0.6em, spacing: 0.5em)
  *Tier 1 — Pure Typst (`resources/figures.typ`, `figures-extended.typ`, `tokens.typ`):* Choose for editorial leaderboards, bullet/lollipop/waterfall/forest/waffle charts, Harvey-ball matrices, calendar grids, timelines, and pipeline waterfalls when tabular alignment, instant compilation, and zero external packages matter most.

  *Tier 2 — Native Typst Packages (`resources/plots.typ` + optional domain packages):* Use `CeTZ 0.5.3` (ML/hardware blocks, Sankey, trees, geometry, circuits), `Lilaq 0.7.0` (math-font CDFs, small multiples, bootstrap intervals, stacked areas, Tufte heroes), `Fletcher 0.5.8` (FSMs, DAGs, commutative squares), `Chronos 0.3.0` (UML sequences), `Bytefield 0.0.9` (packet bitfields), and `Mannot 0.4.0` (equation callouts).

  *Tier 3 — Exact-Width Python Type 42 PDFs (`resources/figure_style.py`):* Reserve for KDEs, 2D hexbin/contours, Crameri scientific colormaps, phase-portrait streamlines, 3D surfaces, and simplex geometry—exported 1:1 at `6.10 in` with `pdf.fonttype = 42` and shared `tokens.json` hex colors. Build all gallery PDFs cleanly into `/tmp` via `python3 examples/gallery/build_gallery.py --out-dir /tmp/whitepaper-gallery`.
]

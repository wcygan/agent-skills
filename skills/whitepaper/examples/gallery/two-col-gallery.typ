// ============================================================================
// two-col-gallery.typ
// Two-column Research Preprint Companion (preprint register, columns: 2)
// Proves narrow 3.35 in single-column and 7.0 in full-span figure adaptation.
// ============================================================================

#import "../../resources/whitepaper-template.typ": whitepaper
#import "../../resources/tokens.typ": colors, booktabs
#import "../../resources/figures.typ": fmt1, range-plot, stacked-bar, sparkline, heat-cell
#import "../../resources/plots.typ": pareto-plot, small-multiples

#let data = json("data/gallery-data.json")
#let paced = data.protocols.find(p => p.name == "Paced-Quorum")
#let raft = data.protocols.find(p => p.name == "Raft-Sync")

#show: whitepaper.with(
  title: "Adaptive Paced Quorums Under Narrow Two-Column Geometry",
  subtitle: "Companion preprint demonstrating single-column (3.35 in) and full-span (7.0 in) publication figures",
  authors: (
    (name: "A. Rivera", affiliation: "Distributed Systems Lab", email: "arivera@dslab.org"),
    (name: "M. Chen", affiliation: "Distributed Systems Lab", email: "mchen@dslab.org"),
  ),
  date: "December 2026",
  doc-id: "PREPRINT · TWO-COLUMN GEOMETRY BENCHMARK",
  register: "preprint",
  columns: 2,
  keywords: ("Geo-replicated consensus", "Tail latency", "Two-column typography", "Vector graphics"),
  abstract: [
    Conference proceedings (SOSP, OSDI, NeurIPS, IEEE) compress prose and figures into 3.35 in columns where naive downscaling breaks legibility. Using the unified Paced-Quorum benchmark (#int(data.meta.slo_ms) ms tail SLO), this companion preprint validates responsive pure-Typst charts, compact inline table micro-visuals, narrow-column Lilaq scatter plots, exact-width 3.35 in Type 42 Matplotlib rainclouds, and 7.0 in page-spanning composites.
  ],
  bib: bibliography("refs.bib"),
)

= Introduction

Geo-replicated storage systems rely on state-machine replication protocols such as Paxos @lamport1998part, Raft @ongaro2014raft, and EPaxos @moraru2013epaxos to survive regional outages. At scale, however, transient follower stalls and wide-area jitter dominate 99th- and 99.9th-percentile commit times @dean2013tail. Paced-Quorum combines adaptive per-region pacing with bounded speculative hedging, cutting P99.9 commit latency from #fmt1(raft.p999) ms (Raft-Sync) to #fmt1(paced.p999) ms while sustaining #fmt1(paced.throughput_kops) kops/s.

Publishing these empirical results in two-column proceedings imposes strict spatial discipline @bringhurst2012elements. Every single-column figure in this paper renders natively at `3.35 in` without text shrinkage, while dense multi-panel views promote cleanly to `7.0 in` parent-scoped floats (`placement: top` or `bottom`, `scope: "parent"`).

= Narrow-Column Tail and Cost Analysis

We first examine whether narrow `3.35 in` columns preserve full quantile fidelity without crowding tick labels or legends. @fig:tc-range renders all five protocols' P50, P99, and P99.9 commit latencies with compact short labels and automatic tick thinning (`nice-bounds`), showing Paced-Quorum holding its entire tail span inside the 75 ms SLO.

#figure(
  placement: auto,
  alt: "Narrow two-column horizontal dumbbell range plot comparing P50, P99, and P99.9 commit latencies for five protocols against a 75 ms SLO line.",
  caption: [P50, P99, and P99.9 commit latencies at 3.35 in column width; only Paced-Quorum satisfies the 75 ms P99.9 SLO.],
  range-plot(
    data.protocols.map(p => (p.short, p.p50, p.p99, p.p999)),
    markers: ([P50], [P99], [P99.9]),
    highlight: 4,
    unit: "ms",
    reference: (data.meta.slo_ms, [75 ms SLO]),
    row-height: 18pt,
    gap: 6pt,
  ),
) <fig:tc-range>

To attribute latency savings inside the same narrow column, @fig:tc-stacked breaks P99 latency into four additive pipeline segments. Its top legend wraps cleanly across two lines without clipping, while interior value tags hide automatically on narrow slices where ink would collide. Wide-area RTT drops from #fmt1(data.latency_breakdown.rows.at(1).values.at(1)) ms under Raft-Sync to #fmt1(data.latency_breakdown.rows.at(4).values.at(1)) ms under Paced-Quorum.

#figure(
  placement: auto,
  alt: "Narrow two-column stacked bar chart breaking P99 commit latency into Queue & Batch, WAN RTT, Quorum Commit, and Apply & Flush for five protocols.",
  caption: [Additive P99 latency breakdown adapted for a 3.35 in column with wrapping legend and automatic narrow-slice label suppression.],
  stacked-bar(
    data.latency_breakdown.rows.map(r => (r.short, r.values)),
    data.latency_breakdown.segments,
    highlight: 4,
    unit: "ms",
    bar-height: 15pt,
    gap: 7pt,
  ),
) <fig:tc-stacked>

@tbl:tc-telemetry demonstrates that inline micro-visuals remain legible in compact two-column tables when column counts stay focused. Combining P99 latency, a 12-hour `sparkline` trend on a shared `15–170 ms` scale, and a Crameri sequential `heat-cell` for straggler SLO attainment lets readers verify temporal stability and fault tolerance in four narrow columns.

#figure(
  placement: auto,
  kind: table,
  caption: [Compact two-column telemetry pairing P99 latency, 12-hour sparklines (15–170 ms scale), and straggler SLO-attainment heat cells.],
  booktabs(
    columns: (auto, auto, auto, auto),
    align: (left, right, center, center),
    header: ([Proto.], [P99 (ms)], [12-hr], [Straggler]),
    rows: data.telemetry_table.rows.map(r => {
      let is-focus = r.name == "Paced-Quorum"
      (
        text(weight: if is-focus { "bold" } else { "regular" }, fill: if is-focus { colors.accent } else { colors.ink }, r.short),
        text(weight: if is-focus { "bold" } else { "regular" }, fmt1(r.p99_ms)),
        sparkline(
          r.sparkline,
          ylim: data.telemetry_table.sparkline_ylim,
          width: 38pt,
          height: 11pt,
          stroke-color: if is-focus { colors.accent } else { colors.muted },
        ),
        heat-cell(r.scores.at(1), data.telemetry_table.ablation_min, data.telemetry_table.ablation_max, mode: "sequential"),
      )
    }),
  ),
) <tbl:tc-telemetry>

= Full-Span Multi-Region and Tail Envelopes

Some comparisons require full page width so panels and contour labels retain readable aspect ratios. @fig:tc-multiples spans both columns (`7.0 in`) at the top of the page, rendering a 2#sym.times 2 small-multiples grid across four cross-region corridors @corbett2012spanner. Shared vertical scales and muted peer ghost curves expose why trans-Pacific (`US-West to AP-East`) and global triad quorums saturate much earlier than transatlantic clusters.

#figure(
  placement: top,
  scope: "parent",
  alt: "Full-width two-by-two small-multiples grid comparing P99 commit latency from 10 to 60 kops/s across four geo-replicated corridors with muted peer ghost curves.",
  caption: [Full-width (7.0 in) small-multiples comparison across four geo-replicated corridors with muted peer ghost curves and aligned spines.],
  small-multiples(
    data.regional_sweeps.x_kops,
    data.regional_sweeps.panels,
    columns: 2,
    x-label: [Offered load (kops/s)],
    y-label: [P99 commit latency (ms)],
    reference: (data.meta.slo_ms, [75 ms SLO]),
    panel-height: 76pt,
  ),
) <fig:tc-multiples>

Returning to narrow-column trade-off plots, @fig:tc-pareto maps WAN message amplification against P99.9 commit latency in `3.35 in` using `lilaq:0.7.0`. White-backed point annotations and proportional axis padding keep all eight protocol labels clear of the dashed Pareto frontier and the 75 ms SLO ceiling. Paced-Quorum sits at the optimal knee (`1.92×`, #fmt1(paced.p999) ms), strictly dominating Batch-Raft, Static-Hedge, and All-to-All broadcast.

#figure(
  placement: auto,
  alt: "Narrow two-column scatter plot of WAN message amplification versus P99.9 commit latency for eight protocol variants with a dashed Pareto frontier and 75 ms SLO line.",
  caption: [Two-column Pareto frontier of WAN message amplification versus P99.9 commit latency, isolating Paced-Quorum at the SLO-compliant knee.],
  pareto-plot(
    data.pareto,
    x-label: [WAN amplification (#sym.times baseline)],
    y-label: [P99.9 latency (ms)],
    reference-y: (data.meta.slo_ms, [75 ms SLO]),
    better-dir: "bl",
    height: 150pt,
  ),
) <fig:tc-pareto>

= Exact-Width Statistical Vector PDFs

High-sample empirical distributions benefit from exact-width Python export rather than shrinking a wide figure into a single column. @fig:tc-raincloud embeds `raincloud_twocol.pdf`, authored directly at `3.35 in × 2.15 in` with two-line protocol labels, half-KDE density clouds, IQR boxes, and deterministic jittered rain ($n = 1","000$ samples/protocol). Both median separation and tail skewness stay immediately readable at print scale.

#figure(
  placement: auto,
  caption: [Exact-width (3.35 in) raincloud distributions across four protocols ($n = 1","000$ each), showing tight Paced-Quorum concentration below 75 ms.],
  image(
    "figures/raincloud_twocol.pdf",
    width: 100%,
    alt: "Compact two-column raincloud plot for four consensus protocols showing half-KDE distributions, median and IQR boxes, jittered latency samples, and a 75 ms SLO reference line.",
  ),
) <fig:tc-raincloud>

Finally, @fig:tc-ccdf pairs two complementary high-sample views in a `7.0 in` top-spanning composite (`ccdf_contour_full.pdf`): panel `(a)` traces 200,000-sample log-scale Tail CCDFs down to the 99.99th percentile, while panel `(b)` maps the P99.9 latency contour surface across offered throughput and WAN RTT jitter $sigma$.

#figure(
  placement: top,
  scope: "parent",
  caption: [Full-width (7.0 in) dual-panel tail analysis combining (a) 200k-sample log-scale Tail CCDFs and (b) a Crameri-colored P99.9 operating-envelope contour map.],
  image(
    "figures/ccdf_contour_full.pdf",
    width: 100%,
    alt: "Full-width two-panel figure: panel a shows log-scale Tail CCDF curves for four consensus protocols with P99, P99.9, and 75 ms SLO markers; panel b shows a Crameri-colored contour map of P99.9 latency across offered throughput and WAN RTT jitter with a bold dashed 75 ms SLO boundary.",
  ),
) <fig:tc-ccdf>

= Conclusion

Across both narrow `3.35 in` columns and `7.0 in` full-span floats, pairing native pure-Typst charts, Lilaq scientific plots, and exact-width Type 42 Matplotlib PDFs preserves uniform serif typography, grayscale legibility, and balanced pagination without manual rescaling.

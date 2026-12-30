#import "../resources/whitepaper-template.typ": whitepaper, colors, fonts, strokes, series-colors, booktabs, micro-bar, callout, theorem, proof, metric-strip, algorithm

#let data = json("sample-data.json")
#let rows = data.benchmarks
#let peak = rows.last()
#let p99-cut-pct = calc.round((1 - peak.paced_p99_ms / peak.baseline_p99_ms) * 100)
#let p50-cut-pct = calc.round((1 - peak.paced_p50_ms / peak.baseline_p50_ms) * 100)
#let max-p99 = calc.max(..rows.map(r => r.baseline_p99_ms))

#show: whitepaper.with(
  register: "whitepaper",
  doc-id: "Technical Whitepaper · WP-2026-04",
  title: "Quorum-Paced Replication",
  subtitle: "Bounding Tail Latency Under Asymmetric WAN Jitter Without Weakening Durability",
  authors: (
    (name: "A. Patel", affiliation: "Distributed Systems Group"),
    (name: "M. Chen", affiliation: "Storage Infrastructure"),
  ),
  date: "December 2026",
  abstract: [
    Leader-based consensus protocols routinely suffer multi-hundred-millisecond
    commit spikes when a single follower experiences transient WAN jitter or
    garbage-collection pauses. We introduce *quorum pacing*, a token-bucket
    dispatch policy that decouples the slow follower's pipeline from the
    quorum-critical append path while preserving strict linearizability. Across
    a three-region benchmark ($n = 10^6$ operations per load point), quorum
    pacing cuts $p_(99)$ commit latency at 50k ops/s from
    #peak.baseline_p99_ms ms to #peak.paced_p99_ms ms (a #p99-cut-pct%
    reduction) with zero extra network round trips.
  ],
  bib: bibliography("refs.bib"),
)

#metric-strip((
  (label: "Peak p99 Reduction", value: [-#p99-cut-pct%], note: [At 50k ops/s]),
  (label: "Paced p99 Latency", value: [#peak.paced_p99_ms ms], note: [vs. #peak.baseline_p99_ms ms baseline]),
  (label: "Median p50 Impact", value: [-#p50-cut-pct%], note: [#peak.paced_p50_ms ms vs. #peak.baseline_p50_ms ms]),
  (label: "Sample Size", value: [1.0M ops], note: [Per load point]),
))

= Problem: Head-of-Line Coupling in Replicated Logs

In a three-replica Raft cluster @ongaro2014raft, every write requires
acknowledgment from only a majority quorum ($Q = 2$: leader plus one follower).
In practice, however, naive leaders push identical append batches to both
followers on shared serialization queues. When one follower stalls behind a
#data.experiment.jitter_spike_ms ms WAN spike, retransmission pressure and
outbound buffer contention spill onto the fast follower, turning an isolated
straggler into a cluster-wide tail-latency cliff @dean2013tail. As illustrated
in @fig-arch, quorum pacing isolates the quorum-critical path from slower peers.

#figure(
  block(
    width: 100%,
    inset: (y: 4pt),
    {
      let box-node(title, sub, fill: colors.surface, border: colors.ink, title-color: colors.ink) = rect(
        width: 100%,
        radius: 2.5pt,
        fill: fill,
        stroke: strokes.diagram + border,
        inset: (x: 8pt, y: 9pt),
        align(center, {
          set par(justify: false)
          text(size: 8.5pt, weight: "semibold", fill: title-color, hyphenate: false, title)
          if sub != none {
            v(5pt, weak: true)
            text(size: 7.6pt, fill: colors.muted, hyphenate: false, sub)
          }
        }),
      )
      let arrow(label, dashed: false, color: colors.ink) = stack(
        spacing: 2pt,
        align(center, text(size: 7.2pt, fill: colors.muted, hyphenate: false, label)),
        align(center, box(width: 100%, height: 6pt, {
          place(horizon + left, line(
            length: 92%,
            stroke: (paint: color, thickness: strokes.diagram, dash: if dashed { "dashed" } else { none }),
          ))
          place(horizon + right, polygon(
            fill: color,
            (0pt, -2.5pt),
            (5pt, 0pt),
            (0pt, 2.5pt),
          ))
        })),
      )

      grid(
        columns: (1.05fr, 0.7fr, 1.35fr, 0.8fr, 1.25fr),
        align: horizon,
        column-gutter: 6pt,
        box-node("Client", "1 KiB write"),
        arrow("RPC"),
        box-node(
          "Leader + Pacer",
          "Per-peer credit budget",
          fill: colors.accent-soft,
          border: colors.accent,
          title-color: colors.accent,
        ),
        stack(
          spacing: 26pt,
          arrow("sync (quorum)", color: colors.accent),
          arrow("async catch-up", dashed: true, color: colors.muted),
        ),
        stack(
          spacing: 14pt,
          box-node("Fast Follower", "us-central · 4.1 ms RTT", fill: colors.paper, border: colors.accent),
          box-node("Jittered Follower", "eu-west · paced queue", fill: colors.surface, border: colors.muted),
        ),
      )
    },
  ),
  caption: [Quorum pacing isolates the quorum-critical path (solid accent arrow) from background catch-up to a jittered follower (dashed arrow).],
) <fig-arch>

= Design and Safety Guarantee

Let $L_i (t)$ be the exponential moving average of round-trip append latency to
follower $i$, and let $B_i (t)$ denote its in-flight byte budget. Rather than
holding a single global window, the leader allocates each follower an
independent credit ceiling inversely weighted by its instantaneous RTT:

$ B_i (t) = min(B_"max", max(B_"min", floor(B_"quorum" dot frac(min_j L_j (t), L_i (t))))) $ <eq-budget>

When a follower exceeds its credit ceiling, the leader buffers its log suffix
as a compact `(start_index, end_index)` range pointer instead of duplicating
serialized frames into socket buffers.

#theorem(kind: "Invariant", number: 1, name: "Durability Preservation")[
  Quorum pacing alters only outbound transport scheduling; every committed entry
  is still durably fsynced on a strict majority ($floor(N / 2) + 1$) before
  acknowledgment, so linearizability and crash-recovery semantics are identical
  to Raft @ongaro2014raft.
]

#proof[
  Let $e$ be a committed entry at log index $k$. The pacer never advances
  `commitIndex` without receiving durable `AppendEntriesResponse` messages from
  a quorum $Q$ of peers. Deferring frames to a straggler outside $Q$ cannot
  reduce $|Q|$ below $floor(N / 2) + 1$, and any later election must intersect
  $Q$ in at least one replica holding $e$.
]

#algorithm(number: 1, title: "Credit-Bounded Append Dispatch")[
```
for peer in followers:
  credit = clamp(B_quorum * min_rtt / peer.ewma_rtt, B_min, B_max)
  if peer.inflight_bytes + batch.bytes <= credit:
    send_append_entries(peer, batch)        // quorum-eligible path
  else:
    peer.coalesce_range(batch.start, batch.end)  // zero-copy catch-up
```
]

= Evaluation

We evaluated quorum pacing against an unpaced Raft baseline on a
#data.experiment.cluster cluster with injected #data.experiment.jitter_spike_ms ms
asymmetric jitter on the third region. Every row in @tab-bench and every curve
in @fig-latency is generated directly from the same benchmark JSON file.

// Floating lets prose fill the page when a tall table or chart does not fit.
#figure(
  placement: auto,
  booktabs(
    columns: (auto, 1fr, 1fr, 1fr, 1fr, auto),
    align: (right, right, right, right, right, left),
    header: ([Load (k ops/s)], [Base $p_(50)$], [Paced $p_(50)$], [Base $p_(99)$], [Paced $p_(99)$], [$p_(99)$ Profile (ms)]),
    rows: rows.map(r => (
      [#r.load_kops],
      [#r.baseline_p50_ms ms],
      [#r.paced_p50_ms ms],
      [#r.baseline_p99_ms ms],
      [*#r.paced_p99_ms ms*],
      stack(
        spacing: 2pt,
        micro-bar(r.baseline_p99_ms, max-p99, width: 58pt, height: 3.6pt, fill: series-colors.at(1)),
        micro-bar(r.paced_p99_ms, max-p99, width: 58pt, height: 3.6pt, fill: series-colors.at(0)),
      ),
    )),
  ),
  caption: [Commit latency across offered load (#data.experiment.cluster, $n = 10^6$ ops per point, 1 KiB payload). Inline bars compare baseline (terracotta) against quorum-paced $p_(99)$ (blue) on a shared 0–#max-p99 ms scale.],
) <tab-bench>

#let render-latency-chart(rows) = {
  let plot-w = 318pt
  let plot-h = 150pt
  let pad-l = 34pt
  let pad-r = 86pt
  let pad-t = 18pt
  let pad-b = 24pt
  let total-w = pad-l + plot-w + pad-r
  let total-h = pad-t + plot-h + pad-b
  let x-min = 10.0
  let x-max = 50.0
  let y-max = 200.0
  let map-x(x) = pad-l + ((float(x) - x-min) / (x-max - x-min)) * plot-w
  let map-y(y) = pad-t + plot-h - (float(y) / y-max) * plot-h

  let polyline(pts, stroke-style) = {
    let segs = (curve.move(pts.first()),)
    for p in pts.slice(1) {
      segs.push(curve.line(p))
    }
    curve(stroke: stroke-style, ..segs)
  }

  let base-pts = rows.map(r => (map-x(r.load_kops), map-y(r.baseline_p99_ms)))
  let paced-pts = rows.map(r => (map-x(r.load_kops), map-y(r.paced_p99_ms)))
  let p95-pts = rows.map(r => (map-x(r.load_kops), map-y(r.paced_p95_ms)))

  box(width: total-w, height: total-h, {
    set text(size: 7.4pt, fill: colors.muted, number-width: "tabular")
    // Horizontal gridlines and Y ticks
    for tick in (0, 50, 100, 150, 200) {
      let y = map-y(tick)
      place(top + left, dx: pad-l, dy: y, line(
        length: plot-w,
        stroke: if tick == 0 { strokes.axis + colors.muted } else { strokes.grid + colors.rule },
      ))
      place(top + left, dx: 0pt, dy: y - 4pt, box(width: pad-l - 5pt, align(right, [#tick])))
    }
    // Y-axis unit label
    place(top + left, dx: 4pt, dy: 2pt, text(size: 7.4pt, fill: colors.ink, weight: "semibold")[Latency (ms)])

    // X-axis ticks and label
    for r in rows {
      let x = map-x(r.load_kops)
      place(top + left, dx: x, dy: pad-t + plot-h, line(angle: 90deg, length: 3pt, stroke: strokes.axis + colors.muted))
      place(top + left, dx: x - 12pt, dy: pad-t + plot-h + 5pt, box(width: 24pt, align(center, [#r.load_kops])))
    }
    place(top + left, dx: pad-l, dy: pad-t + plot-h + 15pt, box(
      width: plot-w,
      align(center, text(size: 7.6pt, fill: colors.ink)[Offered load (k ops/s)]),
    ))

    // Curves (distinct stroke styles for grayscale resilience)
    place(top + left, polyline(base-pts, (paint: series-colors.at(1), thickness: strokes.series, dash: "dashed")))
    place(top + left, polyline(paced-pts, (paint: series-colors.at(0), thickness: strokes.series)))
    place(top + left, polyline(p95-pts, (paint: series-colors.at(2), thickness: 1.0pt, dash: "dotted")))

    // Data point markers
    for p in base-pts {
      place(top + left, dx: p.at(0) - 2pt, dy: p.at(1) - 2pt, rect(width: 4pt, height: 4pt, fill: series-colors.at(1)))
    }
    for p in paced-pts {
      place(top + left, dx: p.at(0) - 2.2pt, dy: p.at(1) - 2.2pt, circle(radius: 2.2pt, fill: series-colors.at(0)))
    }

    // Direct end-of-line series labels (no legend hunting)
    let b-end = base-pts.last()
    let p-end = paced-pts.last()
    let q-end = p95-pts.last()
    place(top + left, dx: b-end.at(0) + 6pt, dy: b-end.at(1) - 5pt,
      text(size: 7.5pt, weight: "semibold", fill: series-colors.at(1))[Baseline $p_(99)$ (#peak.baseline_p99_ms)])
    place(top + left, dx: p-end.at(0) + 6pt, dy: p-end.at(1) - 5pt,
      text(size: 7.5pt, weight: "semibold", fill: series-colors.at(0))[Paced $p_(99)$ (#peak.paced_p99_ms)])
    place(top + left, dx: q-end.at(0) + 6pt, dy: q-end.at(1) - 3pt,
      text(size: 7.3pt, fill: series-colors.at(2))[Paced $p_(95)$ (#peak.paced_p95_ms)])
  })
}

#figure(
  placement: auto,
  render-latency-chart(rows),
  caption: [Quorum pacing prevents the tail-latency knee above 30k ops/s, holding $p_(99)$ under 50 ms even when the third region suffers 42 ms jitter ($n = 10^6$ ops/point).],
) <fig-latency>

Unlike leaderless protocols such as EPaxos @moraru2013epaxos, which trade extra
dependency tracking for multi-leader throughput, quorum pacing requires no
protocol wire changes and drops directly into existing Raft implementations.

#callout(title: "Operational Boundary", tone: "warn")[
  If a paced follower falls behind the leader's log retention window during a
  prolonged partition, the leader transitions that peer to snapshot transfer
  using the existing Raft `InstallSnapshot` path.
]

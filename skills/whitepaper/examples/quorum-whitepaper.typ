#import "../resources/whitepaper-template.typ": whitepaper, booktabs, callout, theorem, proof, metric-strip, algorithm
#import "../resources/plots.typ": flow, line-chart, link, step

#let data = json("sample-data.json")
#let rows = data.benchmarks
#let peak = rows.last()
#let p99-cut-pct = calc.round((1 - peak.paced_p99_ms / peak.baseline_p99_ms) * 100)
#let p50-cut-pct = calc.round((1 - peak.paced_p50_ms / peak.baseline_p50_ms) * 100)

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
  flow(
    step((0, 0), [Client], note: [1 KiB write]),
    step((1, 0), [Leader + pacer], note: [per-peer credit], focus: true),
    step((2, -0.5), [Fast follower], note: [4.1 ms RTT]),
    step((2, 0.5), [Jittered follower], note: [paced queue]),
    link((0, 0), (1, 0), [write]),
    link((1, 0), (2, -0.5), [sync], focus: true),
    link((1, 0), (2, 0.5), [catch-up], background: true, label-side: right),
  ),
  alt: "A client writes to the leader. The leader syncs to a fast follower and catches up a jittered follower in the background.",
  caption: [Quorum pacing isolates the quorum-critical path (solid) from background catch-up to a jittered follower (dashed).],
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
    columns: (1fr,) * 5,
    align: right,
    header: ([Load (k ops/s)], [Base $p_(50)$ (ms)], [Paced $p_(50)$ (ms)], [Base $p_(99)$ (ms)], [Paced $p_(99)$ (ms)]),
    rows: rows.map(r => (
      [#r.load_kops],
      [#r.baseline_p50_ms],
      [#r.paced_p50_ms],
      [#r.baseline_p99_ms],
      [*#r.paced_p99_ms*],
    )),
  ),
  caption: [Commit latency across offered load (#data.experiment.cluster, $n = 10^6$ ops per point, 1 KiB payload).],
) <tab-bench>

#figure(
  placement: auto,
  line-chart(
    rows.map(r => r.load_kops),
    (
      (label: [Paced $p_(99)$], y: rows.map(r => r.paced_p99_ms)),
      (label: [Baseline $p_(99)$], y: rows.map(r => r.baseline_p99_ms)),
    ),
    x-label: [Offered load (k ops/s)],
    y-label: [Commit latency (ms)],
  ),
  alt: "Baseline p99 latency climbs steeply above 30k ops/s; paced p99 stays under 50 ms.",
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

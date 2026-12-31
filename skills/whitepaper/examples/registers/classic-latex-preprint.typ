// ============================================================================
// 01: Classic LaTeX Research Paper / arXiv & NeurIPS Preprint Style
// Zero external dependencies — uses Typst's embedded New Computer Modern fonts
// ============================================================================

#let paper-title = "Quorum-Paced Replication: Bounding Tail Latency in Geo-Distributed State Machines"
#let short-title = "Quorum-Paced Replication for Bounded Tail Latency"

// --- Document & Page Setup ---
#set document(
  title: paper-title,
  author: ("Elena Vance", "Marcus Chen", "Priya Subramanian"),
)

#set page(
  paper: "us-letter",
  margin: (x: 1.15in, top: 0.92in, bottom: 0.92in),
  header: context {
    if counter(page).get().first() > 1 {
      block(
        width: 100%,
        stroke: (bottom: 0.4pt + luma(160)),
        inset: (bottom: 4pt),
        {
          set text(size: 8.5pt, fill: luma(80))
          grid(
            columns: (1fr, auto),
            emph(short-title),
            [Preprint · December 2026],
          )
        },
      )
    }
  },
  footer: context {
    set align(center)
    set text(size: 9pt)
    counter(page).display("1")
  },
)

// --- Typography (Authentic LaTeX Computer Modern) ---
#set text(
  font: "New Computer Modern",
  size: 10.5pt,
  lang: "en",
  ligatures: true,
  hyphenate: true,
)

#show math.equation: set text(font: "New Computer Modern Math", size: 10.5pt)
#set math.equation(numbering: "(1)")
#show raw: set text(font: "DejaVu Sans Mono", size: 8.5pt, hyphenate: false)
#show raw.where(block: true): set par(justify: false, leading: 0.52em)

#set par(
  justify: true,
  leading: 0.60em,
  spacing: 0.58em,
  first-line-indent: 1.5em,
)

// --- Headings (LaTeX article style, sticky to prevent orphans) ---
#set heading(numbering: "1.1")
#show heading: it => {
  set par(first-line-indent: 0pt)
  block(sticky: true, {
    if it.level == 1 {
      v(1.15em, weak: true)
      set text(size: 12.5pt, weight: "bold")
      if it.numbering != none {
        counter(heading).display(it.numbering)
        h(0.65em)
      }
      it.body
      v(0.45em, weak: true)
    } else if it.level == 2 {
      v(0.9em, weak: true)
      set text(size: 10.8pt, weight: "bold")
      if it.numbering != none {
        counter(heading).display(it.numbering)
        h(0.55em)
      }
      it.body
      v(0.35em, weak: true)
    } else {
      v(0.65em, weak: true)
      set text(size: 10.5pt, weight: "bold", style: "italic")
      it.body
      h(0.5em)
    }
  })
}

// --- Tables & Figures (Booktabs + Academic Caption Placement) ---
#show table: set text(size: 9.2pt, number-width: "tabular")
#show figure.where(kind: table): set figure.caption(position: top)
#show figure.caption: it => {
  set text(size: 9pt)
  set par(justify: true, first-line-indent: 0pt, leading: 0.55em)
  block(width: 94%, {
    strong[#it.supplement #context it.counter.display(it.numbering).]
    h(0.4em)
    it.body
  })
}

// --- Theorem & Proof Helpers (Classic AMS-LaTeX) ---
#let thm-counter = counter("theorem")
#let theorem(title: none, body) = {
  thm-counter.step()
  block(
    width: 100%,
    inset: (y: 0.45em),
    breakable: false,
    {
      set par(first-line-indent: 0pt)
      strong[Theorem #context thm-counter.display()]
      if title != none [ (#title)]
      strong[.]
      h(0.4em)
      emph(body)
    },
  )
}

#let proof(body) = {
  block(
    width: 100%,
    inset: (bottom: 0.45em),
    {
      set par(first-line-indent: 0pt)
      emph[Proof.]
      h(0.45em)
      body
      h(1fr)
      $square.stroked$
    },
  )
}

// --- Algorithm Environment (algorithm2e style) ---
#let algorithm(title, body) = {
  block(
    width: 100%,
    breakable: false,
    above: 0.9em,
    below: 0.9em,
    stroke: (top: 1.0pt + black, bottom: 1.0pt + black),
    {
      set par(first-line-indent: 0pt, leading: 0.50em)
      block(
        width: 100%,
        stroke: (bottom: 0.45pt + black),
        inset: (x: 2pt, y: 4.5pt),
        text(size: 9.5pt, weight: "bold", title),
      )
      block(
        width: 100%,
        inset: (x: 4pt, y: 6pt),
        body,
      )
    },
  )
}

// --- Native Vector Tail-Latency Bar Chart ---
#let latency-chart() = {
  let rows = (
    ("Multi-Paxos", 18.4, "18.4", 94.2, "94.2", 241.0, "241.0"),
    ("Raft (Batch)", 21.0, "21.0", 88.5, "88.5", 218.6, "218.6"),
    ("EPaxos", 14.2, "14.2", 67.8, "67.8", 172.4, "172.4"),
    ("QPR (Ours)", 15.6, "15.6", 31.4, "31.4", 54.8, "54.8"),
  )
  let max-ms = 250.0
  let bar-w = 3.50in

  box(width: 100%, inset: (y: 0.3em), {
    set text(size: 8.5pt, number-width: "tabular")
    set par(first-line-indent: 0pt)
    align(center, stack(
      dir: ltr,
      spacing: 1.4em,
      box(baseline: 15%, rect(width: 8pt, height: 6pt, fill: luma(195), stroke: 0.4pt + luma(90))) + [ P50],
      box(baseline: 15%, rect(width: 8pt, height: 6pt, fill: luma(120), stroke: 0.4pt + luma(50))) + [ P99],
      box(baseline: 15%, rect(width: 8pt, height: 6pt, fill: luma(35))) + [ P99.9],
    ))
    v(0.5em)
    align(center, grid(
      columns: (1.05in, bar-w + 0.60in),
      row-gutter: 0.5em,
      column-gutter: 0.7em,
      align: (right + horizon, left + horizon),
      ..rows.map(((name, p50, s50, p99, s99, p999, s999)) => (
        if name == "QPR (Ours)" { strong(name) } else { name },
        stack(
          dir: ttb,
          spacing: 1.6pt,
          stack(dir: ltr, spacing: 4pt,
            rect(width: bar-w * (p50 / max-ms), height: 5.2pt, fill: luma(195), stroke: 0.35pt + luma(90)),
            text(size: 7.4pt, fill: luma(70))[#s50 ms],
          ),
          stack(dir: ltr, spacing: 4pt,
            rect(width: bar-w * (p99 / max-ms), height: 5.2pt, fill: luma(120), stroke: 0.35pt + luma(50)),
            text(size: 7.4pt, fill: luma(50))[#s99 ms],
          ),
          stack(dir: ltr, spacing: 4pt,
            rect(width: bar-w * (p999 / max-ms), height: 5.2pt, fill: luma(35)),
            text(size: 7.4pt, weight: if name == "QPR (Ours)" { "bold" } else { "regular" })[#s999 ms],
          ),
        ),
      )).flatten(),
      [],
      {
        v(0.15em)
        line(length: bar-w, stroke: 0.5pt + luma(90))
        v(-0.25em)
        box(width: bar-w, {
          set text(size: 7.3pt, fill: luma(80))
          grid(
            columns: (1fr, 1fr, 1fr, 1fr, 1fr, auto),
            align: (left, left, left, left, left, right),
            [0], [50], [100], [150], [200], [250 ms],
          )
        })
      }
    ))
  })
}

// ============================================================================
// TITLE BLOCK (NeurIPS / Preprint Double-Rule Header)
// ============================================================================
#align(center)[
  #line(length: 100%, stroke: 1.8pt)
  #v(0.45em)
  #text(size: 16.5pt, weight: "bold", hyphenate: false)[#paper-title]
  #v(0.45em)
  #line(length: 100%, stroke: 0.6pt)
  #v(0.7em)

  #grid(
    columns: (1fr, 1fr, 1fr),
    gutter: 0.8em,
    align: center,
    [
      *Elena Vance*#super[1] \
      #text(size: 8.8pt)[Meridian Systems Lab] \
      #raw("evance@meridian.org")
    ],
    [
      *Marcus Chen*#super[1,2] \
      #text(size: 8.8pt)[Pacific Institute of Technology] \
      #raw("mchen@pit.edu")
    ],
    [
      *Priya Subramanian*#super[1] \
      #text(size: 8.8pt)[Meridian Systems Lab] \
      #raw("priya@meridian.org")
    ],
  )
  #v(0.5em)
  #text(size: 9pt, fill: luma(70))[December 30, 2026 · Technical Whitepaper WP-2026-04]
]

#v(0.8em)

// --- Abstract ---
#pad(x: 2.0em)[
  #set text(size: 9.5pt)
  #set par(first-line-indent: 0pt, leading: 0.56em)
  #align(center, strong[Abstract])
  #v(0.25em)
  Geo-distributed consensus protocols provide strong consistency across continental regions, yet suffer severe tail-latency amplification when transient micro-bursts or garbage-collection pauses delay even a single quorum member. We present *Quorum-Paced Replication* (QPR), a lightweight pacing and hedged-append mechanism layered atop leader-based state machine replication. QPR dynamically budgets in-flight commit proposals using exponentially weighted quorum RTT estimates and issues bounded speculative hedges only when the marginal tail risk exceeds a closed-form threshold. Across a five-region deployment spanning North America and Europe, QPR reduces P99.9 commit latency by 77% relative to Multi-Paxos and 75% relative to batched Raft while adding less than 3.1% WAN bandwidth overhead and preserving strict linearizability.
]

#v(0.7em)

// ============================================================================
// BODY
// ============================================================================

= Introduction

Distributed storage systems rely on state machine replication protocols such as Paxos @lamport1998part and Raft @ongaro2014raft to preserve linearizable state despite crash failures and network partitions. While median commit latency is governed by the round-trip time (RTT) to the closest majority quorum, user-facing service-level objectives are dominated by high-percentile tail latency @dean2013tail. In multi-region clusters, even infrequent stalls—kernel scheduler jitter, cross-zone packet reordering, or storage compaction—cascade through head-of-line log ordering and produce 10#sym.times–15#sym.times spikes at the 99.9th percentile.

Existing mitigations force an uncomfortable tradeoff. Leaderless designs such as EPaxos @moraru2013epaxos eliminate leader bottlenecks for non-conflicting writes but incur a two-round slow path under contention. Hardware-assisted approaches such as Spanner's TrueTime @corbett2012spanner require specialized clock infrastructure unavailable to most deployments. Standard hedged requests reduce read tail latency @dean2013tail, yet naive hedging of consensus appends amplifies leader fan-out and destabilizes congested WAN links.

This whitepaper introduces *Quorum-Paced Replication* (QPR), a protocol-compatible scheduling layer requiring no changes to consensus safety proofs. QPR separates *admission pacing* from *adaptive hedging*: a token-paced commit window caps queuing delay at the leader, while a closed-form tail-risk estimator triggers targeted duplicate RPCs solely to followers whose instantaneous response time crosses the adaptive quorum envelope.

= System Model and Tail-Latency Analysis

Consider a replication group of $N = 2f + 1$ replicas distributed across failure domains, where a commit requires acknowledgments from a quorum of size $q = f + 1$. Let $T_i$ denote the random round-trip acknowledgment latency from the leader to follower $i in {1, dots, N-1}$, modeled with independent heavy-tailed distributions $F_i(t) = Pr[T_i <= t]$. Because the leader commits once the $(q-1)$-th fastest follower responds, the commit latency $L_q$ equals the order statistic $T_((q-1))$.

For symmetric followers with cumulative distribution $F(t)$, the tail survival probability of a commit exceeding latency budget $tau$ satisfies
$ Pr[L_q > tau] = sum_(k=0)^(q-2) binom(N-1, k) F(tau)^k (1 - F(tau))^(N-1-k). $ <eq-tail>

When a single follower experiences a transient stall of duration $Delta >> tau$, the effective cluster shrinks to $N - 1$ responsive replicas, shifting the required order statistic from $T_((f))$ to the maximum of the remaining $f$ healthy followers if two nodes are simultaneously degraded. Under heavy-tailed network jitter, this shift compounds superlinearly with write concurrency $W$ due to log-index serialization.

#theorem(title: "Bounded Quorum Tail Under Admission Pacing")[
  Suppose the leader enforces an in-flight proposal cap $W^* = floor(lambda dot hat(tau)_q)$, where $lambda$ is the sustainable follower drain rate and $hat(tau)_q$ is the exponentially weighted $(q-1)$-th order RTT estimate. If hedged retransmissions are triggered after delay $delta_h = alpha hat(tau)_q$ with $alpha in (1, 1.35]$ and capped at a fraction $rho <= 0.05$ of proposals, then the expected queueing delay at the leader remains bounded by $O(1 / (mu - lambda))$ while safety invariants of the underlying consensus log remain unchanged.
]

#proof[
  Safety follows immediately because every hedged RPC carries the identical `(term, index, command_hash)` tuple; followers treat duplicate `AppendEntries` RPCs idempotently and never overwrite a committed log entry. For latency, bounding $W <= W^*$ keeps the leader's outbound send queue within the bandwidth-delay product of the quorum path, preventing bufferbloat-induced RTT inflation. Capping hedges at fraction $rho$ ensures aggregate arrival rate satisfies $lambda' = (1 + rho) lambda < mu$ whenever headroom exceeds $5\%$.
]

= The QPR Scheduling Algorithm

QPR executes entirely on the leader's proposal dispatch path. Rather than flushing every client batch immediately into an unbounded socket queue, QPR maintains a sliding latency histogram per follower and computes the pacing threshold $delta_h$ every 100 ms. Algorithm 1 summarizes the dispatch loop.

#algorithm("Algorithm 1: Quorum-Paced Proposal Dispatch (Leader)")[
```
Input:  Proposal batch B, quorum size q, hedge budget rho = 0.05
State:  In-flight count W, pacing cap W*, EWMA quorum RTT tau_hat

1:  wait until W < W*                         // prevent leader queue buildup
2:  entry <- AssignLogIndex(current_term, B)
3:  W <- W + 1
4:  for each follower i in FastestReplicas(q + 1) do
5:      SendAsync(i, AppendEntries(entry))
6:  delta_h <- clamp(1.18 * tau_hat, min_rtt, max_hedge_delay)
7:  on timer(delta_h) while Acks(entry) < q - 1 do
8:      if HedgeRate() < rho then
9:          j <- SelectUnackedSlowest(entry)
10:         SendAsync(j, AppendEntries(entry, dscp=EXPEDITED))
11: on Acks(entry) >= q - 1 do
12:     Commit(entry); W <- W - 1; UpdateEstimator(tau_hat)
```
]

Two engineering details prove decisive in practice. First, line 4 sends the initial proposal to $q + 1$ replicas rather than all $N$ simultaneously when $N >= 5$, reserving the remaining followers for backup catch-up and cutting cross-region egress by $25\%$. Second, line 10 tags hedged retransmissions with `EXPEDITED` DSCP markings so congestion-aware cloud routers avoid dropping recovery packets behind bulk log-shipping traffic.

= Experimental Evaluation

We evaluated QPR on a five-region cluster (`us-west`, `us-central`, `us-east`, `eu-west`, `eu-central`) running 8-vCPU nodes with NVMe WAL storage under a YCSB-A workload at 25,000 ops/s (4 KiB payloads) with synthetic 40 ms packet-delay bursts injected on one random follower every 30 seconds. @tbl-eval compares QPR against Multi-Paxos, batched Raft, and EPaxos; @fig-latency visualizes the resulting latency envelope.

#figure(
  table(
    columns: (1.50in, 0.72in, 0.72in, 0.80in, 0.90in, 1.05in),
    stroke: none,
    align: (left, right, right, right, right, right),
    inset: (x: 5pt, y: 4pt),
    table.hline(stroke: 0.9pt),
    table.header(
      ..([Protocol], [P50 (ms)], [P99 (ms)], [P99.9 (ms)], [Throughput], [WAN Overhead]).map(h => text(hyphenate: false, weight: "bold", h)),
    ),
    table.hline(stroke: 0.45pt),
    [Multi-Paxos @lamport1998part], [18.4], [94.2], [241.0], [24.1 k/s], [0.0%],
    [Raft (Batched) @ongaro2014raft], [21.0], [88.5], [218.6], [24.6 k/s], [0.0%],
    [EPaxos @moraru2013epaxos], [*14.2*], [67.8], [172.4], [25.0 k/s], [+11.4%],
    [QPR (Ours)], [15.6], [*31.4*], [*54.8*], [*25.0 k/s*], [+3.1%],
    table.hline(stroke: 0.9pt),
  ),
  caption: [Five-region geo-distributed commit latency, sustained throughput, and extra WAN bytes under periodic follower micro-stalls (25 k ops/s target, 4 KiB writes). Bold indicates best per column.],
) <tbl-eval>

#figure(
  latency-chart(),
  caption: [Commit latency distribution across consensus baselines on a shared millisecond axis. Admission pacing eliminates queueing bursts while bounded hedging caps single-follower stalls.],
) <fig-latency>

As shown in @tbl-eval and @fig-latency, QPR retains near-optimal median latency (15.6 ms, within 1.4 ms of leaderless EPaxos) while cutting P99.9 latency from 241.0 ms to 54.8 ms—a 4.4#sym.times reduction. Unlike EPaxos, which incurs $+11.4\%$ extra WAN traffic from dependency-graph exchanges, QPR triggers hedges on only $2.8\%$ of proposals, keeping bandwidth overhead at $+3.1\%$. In ablation runs without admission pacing (hedging alone), P99.9 degrades to 112.7 ms because queued proposals expire simultaneously during bursts, validating the analytical bound in @eq-tail.

= Conclusion

Predictable tail latency in geo-distributed replication does not require replacing proven leader-based consensus protocols. By coupling bandwidth-delay admission pacing with budget-capped speculative hedging, Quorum-Paced Replication achieves sub-60 ms P99.9 commit times across five continental regions with negligible bandwidth overhead and zero changes to safety proofs.

#v(0.6em)
#show bibliography: set text(size: 0.85em)
#show bibliography: set par(leading: 0.6em, spacing: 0.55em)
#bibliography("refs.bib", title: "References", style: "ieee")

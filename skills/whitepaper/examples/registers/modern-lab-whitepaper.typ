// ============================================================================
// 03: Modern Research Lab Whitepaper (DeepMind / Anthropic / Stripe Report Style)
// Crisp sans-serif headings + Libertinus Serif body + restrained navy palette
// ============================================================================

#let accent = rgb("#1B3B6F")
#let ink = rgb("#1C222B")
#let muted = rgb("#5A6577")
#let tint = rgb("#F4F7FB")
#let border = rgb("#D5DEE9")
#let code-bg = rgb("#F7F9FC")

#let paper-title = "Quorum-Paced Replication"
#let paper-subtitle = "Bounding Tail Latency in Geo-Distributed State Machines Without Protocol Changes"

#set document(
  title: paper-title + ": " + paper-subtitle,
  author: ("Elena Vance", "Marcus Chen", "Priya Subramanian"),
)

#set page(
  paper: "us-letter",
  margin: (x: 1.05in, top: 0.92in, bottom: 0.92in),
  header: context {
    if counter(page).get().first() > 1 {
      block(
        width: 100%,
        stroke: (bottom: 0.5pt + border),
        inset: (bottom: 4pt),
        {
          set text(font: "Helvetica Neue", size: 8pt, fill: muted)
          grid(
            columns: (1fr, auto),
            [QUORUM-PACED REPLICATION],
            [MERIDIAN SYSTEMS LAB · TR-2026-04],
          )
        },
      )
    }
  },
  footer: context {
    block(
      width: 100%,
      stroke: (top: 0.5pt + border),
      inset: (top: 4.5pt),
      {
        set text(font: "Helvetica Neue", size: 8pt, fill: muted, number-width: "tabular")
        grid(
          columns: (1fr, auto),
          [Meridian Systems Lab Technical Whitepaper · December 2026],
          [Page #counter(page).display("1 of 1", both: true)],
        )
      },
    )
  },
)

// --- Editorial Typography Pairing (Libertinus Serif + Helvetica Neue + Menlo) ---
#set text(
  font: "Libertinus Serif",
  size: 10.3pt,
  fill: ink,
  lang: "en",
  hyphenate: true,
)
#show math.equation: set text(font: "New Computer Modern Math", size: 10.2pt, fill: ink)
#set math.equation(numbering: "(1)")
#show raw: set text(font: "Menlo", size: 8.3pt, fill: ink, hyphenate: false)
#show raw.where(block: true): set par(justify: false, leading: 0.56em)

#set par(
  justify: true,
  leading: 0.65em,
  spacing: 0.85em,
)

// --- Crisp Sans-Serif Section Headings ---
#set heading(numbering: "1.1")
#show heading: it => {
  block(sticky: true, {
    set text(font: "Helvetica Neue", fill: ink)
    if it.level == 1 {
      v(1.3em, weak: true)
      set text(size: 13pt, weight: "bold")
      if it.numbering != none {
        text(fill: accent)[#counter(heading).display(it.numbering)]
        h(0.6em)
      }
      it.body
      v(0.35em, weak: true)
    } else if it.level == 2 {
      v(0.95em, weak: true)
      set text(size: 10.5pt, weight: "bold", fill: accent)
      if it.numbering != none {
        counter(heading).display(it.numbering)
        h(0.5em)
      }
      it.body
      v(0.25em, weak: true)
    }
  })
}

// --- Clean Modern Callout / Invariant Card ---
#let invariant-box(label, title, body) = {
  block(
    width: 100%,
    breakable: false,
    fill: tint,
    stroke: (left: 2.5pt + accent, top: 0.5pt + border, right: 0.5pt + border, bottom: 0.5pt + border),
    radius: (right: 3pt),
    inset: (x: 12pt, y: 10pt),
    above: 1em,
    below: 1em,
    {
      set par(leading: 0.6em, spacing: 0.55em)
      text(font: "Helvetica Neue", size: 8.2pt, weight: "bold", tracking: 0.05em, fill: accent)[#upper(label)]
      h(0.5em)
      text(font: "Helvetica Neue", size: 9.5pt, weight: "bold", fill: ink)[#title]
      v(0.25em)
      body
    },
  )
}

// --- Code Listing Box ---
#let code-box(filename, body) = {
  block(
    width: 100%,
    breakable: false,
    fill: code-bg,
    stroke: 0.6pt + border,
    radius: 3pt,
    above: 1em,
    below: 1em,
    {
      block(
        width: 100%,
        fill: tint,
        stroke: (bottom: 0.5pt + border),
        inset: (x: 10pt, y: 5pt),
        text(font: "Helvetica Neue", size: 8pt, weight: "bold", fill: muted)[#filename],
      )
      block(
        width: 100%,
        inset: (x: 10pt, y: 8pt),
        body,
      )
    },
  )
}

// --- Tables & Figures ---
#show table: set text(font: "Helvetica Neue", size: 8.7pt, number-width: "tabular")
#show figure.where(kind: table): set figure.caption(position: top)
#show figure.caption: it => {
  set text(font: "Helvetica Neue", size: 8.4pt, fill: muted)
  set par(justify: false, leading: 0.5em)
  block(width: 100%, align(left, {
    text(weight: "bold", fill: accent)[#it.supplement #context it.counter.display(it.numbering).]
    h(0.4em)
    it.body
  }))
}

// --- Native Vector Multi-Series Latency Chart ---
#let modern-chart() = {
  let rows = (
    ("Multi-Paxos", 18.4, "18.4", 94.2, "94.2", 241.0, "241.0"),
    ("Raft (Batched)", 21.0, "21.0", 88.5, "88.5", 218.6, "218.6"),
    ("EPaxos", 14.2, "14.2", 67.8, "67.8", 172.4, "172.4"),
    ("QPR (Ours)", 15.6, "15.6", 31.4, "31.4", 54.8, "54.8"),
  )
  let max-ms = 250.0
  let plot-w = 3.95in

  block(
    width: 100%,
    fill: white,
    stroke: 0.6pt + border,
    radius: 3pt,
    inset: (x: 14pt, y: 12pt),
    {
      set text(font: "Helvetica Neue", size: 8.2pt, number-width: "tabular", fill: ink)
      grid(
        columns: (1fr, auto),
        text(weight: "bold", size: 9pt)[Five-Region Commit Latency Envelope (ms, lower is better)],
        stack(
          dir: ltr, spacing: 1.1em,
          box(baseline: 15%, rect(width: 8pt, height: 6pt, radius: 1pt, fill: rgb("#B8C7DC"))) + [ P50],
          box(baseline: 15%, rect(width: 8pt, height: 6pt, radius: 1pt, fill: rgb("#5C80B2"))) + [ P99],
          box(baseline: 15%, rect(width: 8pt, height: 6pt, radius: 1pt, fill: accent)) + [ P99.9],
        ),
      )
      v(0.75em)
      grid(
        columns: (1.05in, plot-w + 0.60in),
        row-gutter: 0.65em,
        column-gutter: 0.75em,
        align: (right + horizon, left + horizon),
        ..rows.map(((name, p50, s50, p99, s99, p999, s999)) => (
          text(weight: if name == "QPR (Ours)" { "bold" } else { "regular" }, fill: if name == "QPR (Ours)" { accent } else { ink })[#name],
          stack(
            dir: ttb, spacing: 2pt,
            stack(dir: ltr, spacing: 5pt,
              rect(width: plot-w * (p50 / max-ms), height: 5.5pt, radius: (right: 1.5pt), fill: rgb("#B8C7DC")),
              text(size: 7.5pt, fill: muted)[#s50],
            ),
            stack(dir: ltr, spacing: 5pt,
              rect(width: plot-w * (p99 / max-ms), height: 5.5pt, radius: (right: 1.5pt), fill: rgb("#5C80B2")),
              text(size: 7.5pt, fill: muted)[#s99],
            ),
            stack(dir: ltr, spacing: 5pt,
              rect(width: plot-w * (p999 / max-ms), height: 5.5pt, radius: (right: 1.5pt), fill: accent),
              text(size: 7.5pt, weight: "bold", fill: if name == "QPR (Ours)" { accent } else { ink })[#s999 ms],
            ),
          ),
        )).flatten(),
        [],
        {
          line(length: plot-w, stroke: 0.6pt + border)
          v(-0.25em)
          box(width: plot-w, {
            set text(size: 7.4pt, fill: muted)
            grid(
              columns: (1fr, 1fr, 1fr, 1fr, 1fr, auto),
              align: (left, left, left, left, left, right),
              [0], [50], [100], [150], [200], [250 ms],
            )
          })
        }
      )
    },
  )
}

// ============================================================================
// MODERN TECHNICAL REPORT HEADER
// ============================================================================
#block(width: 100%, {
  set text(font: "Helvetica Neue")
  text(size: 8pt, weight: "bold", tracking: 0.1em, fill: accent)[TECHNICAL WHITEPAPER · TR-2026-04]
  v(0.35em)
  text(size: 22pt, weight: "bold", fill: ink, tracking: -0.02em)[#paper-title]
  v(0.2em)
  text(size: 12pt, fill: muted)[#paper-subtitle]
  v(0.85em)
  line(length: 100%, stroke: 1.2pt + accent)
  v(0.65em)
  set text(hyphenate: false)
  grid(
    columns: (2.25fr, 1.55fr, 1.0fr),
    column-gutter: 1em,
    [
      #text(size: 7.5pt, weight: "bold", fill: muted, tracking: 0.05em)[AUTHORS] \
      #text(size: 9pt, fill: ink)[Elena Vance, Marcus Chen, Priya Subramanian]
    ],
    [
      #text(size: 7.5pt, weight: "bold", fill: muted, tracking: 0.05em)[AFFILIATION] \
      #text(size: 9pt, fill: ink)[Meridian Systems Lab & Pacific Tech]
    ],
    [
      #text(size: 7.5pt, weight: "bold", fill: muted, tracking: 0.05em)[PUBLISHED] \
      #text(size: 9pt, fill: ink)[December 30, 2026]
    ],
  )
})

#v(0.75em)

// --- Executive Abstract Panel ---
#block(
  width: 100%,
  fill: tint,
  stroke: (left: 3pt + accent),
  inset: (x: 14pt, y: 11pt),
  {
    set par(leading: 0.6em, spacing: 0.6em)
    text(font: "Helvetica Neue", size: 8.2pt, weight: "bold", tracking: 0.07em, fill: accent)[EXECUTIVE SUMMARY]
    v(0.15em)
    [Geo-distributed consensus protocols preserve linearizability across continental regions, yet suffer 10#sym.times–15#sym.times tail-latency amplification whenever transient follower pauses stall log commits. We present *Quorum-Paced Replication* (QPR), a drop-in scheduling layer that combines bandwidth-delay admission pacing with a 5%-capped speculative hedging budget. Across a five-region WAN deployment, QPR reduces P99.9 commit latency by *77%* relative to Multi-Paxos (241.0 ms #sym.arrow.r 54.8 ms) at just *+3.1%* WAN bandwidth overhead, with zero modifications to consensus safety proofs.]
    v(0.25em)
    set text(font: "Helvetica Neue", size: 8.4pt, number-width: "tabular")
    grid(
      columns: (1fr, 1fr, 1fr),
      column-gutter: 10pt,
      box(fill: white, stroke: 0.5pt + border, radius: 2pt, inset: 7pt, width: 100%, [
        #text(size: 13pt, weight: "bold", fill: accent)[-77%] \
        #text(size: 7.6pt, fill: muted)[P99.9 latency vs. Multi-Paxos]
      ]),
      box(fill: white, stroke: 0.5pt + border, radius: 2pt, inset: 7pt, width: 100%, [
        #text(size: 13pt, weight: "bold", fill: accent)[+3.1%] \
        #text(size: 7.6pt, fill: muted)[Additional WAN egress bytes]
      ]),
      box(fill: white, stroke: 0.5pt + border, radius: 2pt, inset: 7pt, width: 100%, [
        #text(size: 13pt, weight: "bold", fill: accent)[240 LOC] \
        #text(size: 7.6pt, fill: muted)[Zero consensus-proof changes]
      ]),
    )
  },
)

// ============================================================================
// BODY
// ============================================================================

= Motivation: Why Consensus Tails Amplify

Production replicated state machines built on Paxos @lamport1998part or Raft @ongaro2014raft deliver predictable median latency determined by the nearest majority quorum. Yet tail latency governs end-to-end user experience in microservice fan-outs @dean2013tail. Under geo-distributed operation, transient 30–50 ms follower stalls—caused by cloud hypervisor jitter, cross-region TCP reordering, or WAL compaction—interact destructively with unbounded leader pipelines: while a single log entry waits for a delayed quorum acknowledgment, dozens of subsequent proposals queue behind it and experience correlated tail inflation.

Existing alternatives demand deep protocol or infrastructure changes. Leaderless consensus protocols such as EPaxos @moraru2013epaxos mitigate leader hotspots on disjoint keys but fall back to two-RTT commits under contention while adding $+11\%$ WAN coordination metadata. Hardware clock approaches like Spanner @corbett2012spanner depend on dedicated atomic/GPS time sources. Our goal is narrower and more practical: *bound P99.9 commit latency on unmodified leader-based consensus clusters using only transport-layer pacing and budgeted hedging.*

= Analytical Formulation

Let a cluster contain $N = 2f + 1$ replicas with quorum threshold $q = f + 1$. Denoting the leader-to-follower acknowledgment RTT distribution by $F(t)$, the commit latency $L_q$ equals the $(q-1)$-th order statistic of the $N - 1$ followers. Its tail probability beyond budget $tau$ is:
$ Pr[L_q > tau] = sum_(k=0)^(q-2) binom(N-1, k) F(tau)^k (1 - F(tau))^(N-1-k). $ <eq-modern-tail>

When write concurrency $W$ exceeds the quorum bandwidth-delay product $lambda hat(tau)_q$, queueing delay compounds @eq-modern-tail multiplicatively. QPR enforces a hard concurrency ceiling $W^* = floor(lambda hat(tau)_q)$ and schedules one speculative hedge per proposal only if quorum has not formed by $delta_h = 1.18 dot hat(tau)_q$ and the rolling hedge rate remains below $rho = 0.05$.

#invariant-box("Design Invariant 1", "Strict Safety & Stability Preservation")[
  Because every hedged RPC transmits an immutable `(term, index, command_hash)` tuple, follower log-matching remains idempotent and *cannot violate Raft or Paxos agreement*. Moreover, enforcing a strict $rho <= 0.05$ token bucket caps total amplification at $1.05 lambda$, preventing retry collapse during correlated WAN brownouts.
]

= Architecture and Dispatch Loop

QPR sits directly between the leader's batching layer and its async RPC transport (Listing 1). Notice how admission pacing (`acquire_pacing_permit`) runs *before* log serialization, ensuring queued proposals do not inflate in-flight commit latency measurements.

#code-box("src/replication/qpr_dispatch.rs — Core Leader Pacing & Hedge Path")[
```rust
pub async fn propose_paced(&self, batch: Batch) -> Result<CommitReceipt> {
    let _permit = self.pacing_window.acquire(self.target_window()).await;
    let entry   = self.log.append_local(self.term(), batch);
    let targets = self.fastest_followers(self.quorum_size() + 1);

    let quorum_fut = self.broadcast_append(&targets, &entry);
    let hedge_at   = (self.ewma_quorum_rtt() * 1.18).clamp(MIN_HEDGE, MAX_HEDGE);

    tokio::select! {
        res = quorum_fut => res,
        _   = tokio::time::sleep(hedge_at) => {
            if self.hedge_budget.try_consume() {
                self.send_expedited_hedge(&entry, &targets);
            }
            quorum_fut.await
        }
    }
}
```
]

= Five-Region Benchmark Results

We benchmarked QPR across five regions (`us-west`, `us-central`, `us-east`, `eu-west`, `eu-central`) on 8-vCPU nodes with NVMe storage under 25,000 ops/s (4 KiB payloads) and injected 40 ms follower stall bursts every 30 seconds. @tbl-modern and @fig-modern report the results.

#figure(
  table(
    columns: (1.50in, 0.72in, 0.72in, 0.80in, 0.90in, 1.05in),
    stroke: none,
    fill: (_, y) => if y == 0 { tint } else if y == 5 { rgb("#EEF3FA") } else { none },
    align: (left, right, right, right, right, right),
    inset: (x: 6pt, y: 5.5pt),
    table.hline(stroke: 1.0pt + accent),
    table.header(
      ..([Protocol], [P50 (ms)], [P99 (ms)], [P99.9 (ms)], [Throughput], [WAN Overhead]).map(h => text(hyphenate: false, weight: "bold", h)),
    ),
    table.hline(stroke: 0.5pt + border),
    [Multi-Paxos @lamport1998part], [18.4], [94.2], [241.0], [24.1 k/s], [0.0%],
    [Raft (Batched) @ongaro2014raft], [21.0], [88.5], [218.6], [24.6 k/s], [0.0%],
    [EPaxos @moraru2013epaxos], [*14.2*], [67.8], [172.4], [25.0 k/s], [+11.4%],
    [QPR (Hedging Only)], [15.9], [46.2], [112.7], [24.8 k/s], [+4.6%],
    [*QPR (Full)*], [*15.6*], [*31.4*], [*54.8*], [*25.0 k/s*], [*+3.1%*],
    table.hline(stroke: 1.0pt + accent),
  ),
  caption: [Five-region geo-distributed commit latency, sustained throughput, and extra WAN egress under periodic 40 ms follower stalls. Shaded row highlights full QPR.],
) <tbl-modern>

#figure(
  modern-chart(),
  caption: [Commit latency distribution across consensus protocols on a common 0–250 ms linear scale.],
) <fig-modern>

Two takeaways stand out from @tbl-modern. First, *hedging alone is insufficient*: without admission pacing, leader queue buildup still leaves P99.9 at 112.7 ms. Second, *QPR matches leaderless median latency while cutting P99.9 by more than 3#sym.times* relative to EPaxos, all while transmitting nearly four times less coordination overhead (`+3.1%` vs. `+11.4%`).

= Conclusion

Quorum-Paced Replication demonstrates that geo-distributed consensus systems can achieve tight, sub-60 ms P99.9 commit SLOs without abandoning well-understood leader-based replication. Its transport-level isolation makes rollout low-risk, incremental, and immediately auditable.

#v(0.5em)
#show bibliography: set text(size: 0.9em)
#bibliography("refs.bib", title: "References", style: "ieee")

// ============================================================================
// 02: Two-Column Scientific Research Letter (IEEE / Physical Review Letters Style)
// Uses STIX Two Text + STIX Two Math for crisp academic journal density
// ============================================================================

#let paper-title = "Quorum-Paced Replication for Bounded Tail Latency in Geo-Distributed Consensus"
#let short-title = "VANCE ET AL.: QUORUM-PACED REPLICATION FOR BOUNDED TAIL LATENCY"

#set document(
  title: paper-title,
  author: ("Elena Vance", "Marcus Chen", "Priya Subramanian"),
)

#set page(
  paper: "us-letter",
  margin: (x: 0.68in, top: 0.78in, bottom: 0.78in),
  columns: 2,
  header: context {
    if counter(page).get().first() > 1 {
      block(
        width: 100%,
        stroke: (bottom: 0.4pt + luma(140)),
        inset: (bottom: 3.5pt),
        {
          set text(size: 7.5pt, fill: luma(70), tracking: 0.04em)
          grid(
            columns: (1fr, auto),
            short-title,
            counter(page).display("1"),
          )
        },
      )
    }
  },
  footer: context {
    if counter(page).get().first() == 1 {
      block(
        width: 100%,
        stroke: (top: 0.35pt + luma(170)),
        inset: (top: 4pt),
        {
          set text(size: 7.5pt, fill: luma(85))
          grid(
            columns: (1fr, auto),
            [Manuscript received December 12, 2026; revised December 28, 2026. Digital Object Identifier 10.0000/SRL.2026.0041],
            [1],
          )
        },
      )
    }
  },
)

#set columns(gutter: 0.24in)

// --- Typography (STIX Two Journal Standard) ---
#set text(
  font: "STIX Two Text",
  size: 10pt,
  lang: "en",
  ligatures: true,
  hyphenate: true,
)
#show math.equation: set text(font: "STIX Two Math", size: 10pt)
#set math.equation(numbering: "(1)")
#show raw: set text(font: "DejaVu Sans Mono", size: 8.4pt)

#set par(
  justify: true,
  leading: 0.62em,
  spacing: 0.58em,
  first-line-indent: 1.15em,
)

// --- IEEE / Letters Section Headings (Roman Small-Caps & Alpha Italic) ---
#set heading(numbering: (..nums) => {
  let n = nums.pos()
  if n.len() == 1 {
    numbering("I.", n.at(0))
  } else if n.len() == 2 {
    numbering("A.", n.at(1))
  }
})

#show heading: it => {
  set par(first-line-indent: 0pt)
  block(sticky: true, {
    if it.level == 1 {
      v(0.95em, weak: true)
      align(center, {
        set text(size: 9.5pt, weight: "regular", tracking: 0.04em)
        smallcaps[
          #if it.numbering != none {
            counter(heading).display(it.numbering)
            h(0.4em)
          }
          #it.body
        ]
      })
      v(0.35em, weak: true)
    } else if it.level == 2 {
      v(0.7em, weak: true)
      set text(size: 9.4pt, style: "italic")
      if it.numbering != none {
        counter(heading).display(it.numbering)
        h(0.35em)
      }
      it.body
      v(0.25em, weak: true)
    }
  })
}

// --- Figures & Tables ---
#show table: set text(size: 8.3pt, number-width: "tabular")
#show figure.where(kind: table): set figure.caption(position: top)
#show figure.caption: it => {
  set text(size: 8.2pt)
  set par(justify: true, first-line-indent: 0pt, leading: 0.48em)
  if it.kind == table {
    align(center, [
      #smallcaps[#it.supplement #context it.counter.display(it.numbering)] \
      #it.body
    ])
  } else {
    [
      #strong[#it.supplement #context it.counter.display(it.numbering).]
      #h(0.3em)
      #it.body
    ]
  }
}

// --- Compact Single-Column Vector Chart ---
#let compact-chart() = {
  let items = (
    ("Paxos", 241.0, "241.0", 94.2, "94.2"),
    ("Raft", 218.6, "218.6", 88.5, "88.5"),
    ("EPaxos", 172.4, "172.4", 67.8, "67.8"),
    ("QPR", 54.8, "54.8", 31.4, "31.4"),
  )
  let max-v = 250.0
  let w = 2.00in
  box(width: 100%, inset: (top: 4pt, bottom: 2pt), {
    set text(size: 7.6pt, number-width: "tabular")
    set par(first-line-indent: 0pt)
    align(center, stack(
      dir: ltr, spacing: 1em,
      box(baseline: 15%, rect(width: 7pt, height: 5pt, fill: luma(145))) + [ P99],
      box(baseline: 15%, rect(width: 7pt, height: 5pt, fill: luma(25))) + [ P99.9],
    ))
    v(0.35em)
    grid(
      columns: (0.48in, w + 0.62in),
      row-gutter: 4.5pt,
      column-gutter: 5pt,
      align: (right + horizon, left + horizon),
      ..items.map(((name, p999, s999, p99, s99)) => (
        if name == "QPR" { strong(name) } else { name },
        stack(
          dir: ttb, spacing: 1.5pt,
          stack(dir: ltr, spacing: 3pt,
            rect(width: w * (p99 / max-v), height: 4.5pt, fill: luma(145)),
            text(size: 7pt, fill: luma(60))[#s99 ms],
          ),
          stack(dir: ltr, spacing: 3pt,
            rect(width: w * (p999 / max-v), height: 4.5pt, fill: luma(25)),
            text(size: 7pt, weight: if name == "QPR" { "bold" } else { "regular" })[#s999 ms],
          ),
        ),
      )).flatten(),
      [],
      {
        line(length: w, stroke: 0.45pt + luma(90))
        v(-0.25em)
        box(width: w, {
          grid(
            columns: (1fr, 1fr, 1fr),
            align: (left, center, right),
            text(size: 6.8pt, fill: luma(80))[0 ms],
            text(size: 6.8pt, fill: luma(80))[125 ms],
            text(size: 6.8pt, fill: luma(80))[250 ms],
          )
        })
      }
    )
  })
}

// ============================================================================
// FULL-WIDTH MASTHEAD, TITLE & ABSTRACT (Spans Both Columns)
// ============================================================================
#place(
  top + center,
  scope: "parent",
  float: true,
  clearance: 1.15em,
  block(width: 100%, {
    set par(first-line-indent: 0pt)
    // Journal Masthead Bar
    block(
      width: 100%,
      stroke: (bottom: 1.2pt + black),
      inset: (bottom: 4pt),
      grid(
        columns: (1fr, auto),
        text(size: 7.8pt, tracking: 0.08em, fill: luma(55))[SYSTEMS RESEARCH LETTERS],
        text(size: 7.8pt, fill: luma(55))[VOL. 12, NO. 4, DECEMBER 2026],
      ),
    )
    v(0.7em)

    // Title
    align(center, {
      text(size: 17.5pt, weight: "bold", hyphenate: false)[#paper-title]
      v(0.55em)
      text(size: 10pt)[
        Elena Vance#super[1], Marcus Chen#super[1,2], and Priya Subramanian#super[1]
      ]
      v(0.2em)
      text(size: 8.5pt, style: "italic", fill: luma(65))[
        #super[1]Meridian Systems Lab, San Francisco, CA · #super[2]Pacific Institute of Technology, Seattle, WA
      ]
    })

    v(0.65em)
    // Full-Width Abstract + Index Terms Box
    pad(x: 0.35in, {
      set text(size: 8.8pt)
      set par(justify: true, leading: 0.48em)
      [*Abstract*—Geo-distributed consensus protocols guarantee linearizability across continental failure domains, yet suffer severe tail-latency amplification when transient micro-stalls delay even a single quorum replica. This letter introduces *Quorum-Paced Replication* (QPR), an admission-paced scheduling and bounded hedging layer compatible with unmodified leader-based protocols such as Paxos and Raft. Across a five-region WAN testbed under injected follower bursts, QPR cuts P99.9 commit latency by 77% (from 241.0 ms to 54.8 ms) while adding only 3.1% WAN traffic and preserving all safety invariants.]
      v(0.35em)
      [*Index Terms*—Consensus protocols, tail latency, hedged requests, quorum systems, state machine replication.]
    })
    v(0.45em)
    line(length: 100%, stroke: 0.45pt + luma(140))
  }),
)

// ============================================================================
// TWO-COLUMN BODY
// ============================================================================

= Introduction

Linearizable storage across geographically distributed datacenters depends on state machine replication protocols such as Paxos @lamport1998part and Raft @ongaro2014raft. In steady state, median write latency tracks the round-trip time (RTT) to the closest majority quorum. Production SLOs, however, are dictated by upper quantiles such as P99 and P99.9 @dean2013tail, where rare micro-stalls—NIC ring drops, GC pauses, or SSD flush spikes—trigger head-of-line log stalls and amplify commit latency by an order of magnitude.

Prior remedies impose substantial architectural cost. Leaderless protocols such as EPaxos @moraru2013epaxos avoid leader bottlenecks on conflict-free keys but suffer two-RTT slow paths under contention and higher metadata overhead. Synchronized-clock designs like Spanner @corbett2012spanner rely on specialized time infrastructure. Meanwhile, unthrottled RPC hedging @dean2013tail works well for idempotent reads but risks congestion collapse when applied naively to serialized consensus logs.

In this letter, we present *Quorum-Paced Replication* (QPR), a concise scheduling layer that bounds commit tails without altering consensus safety. QPR combines two mechanisms: (i) *bandwidth-delay admission pacing* to cap leader-side queueing, and (ii) *budget-capped speculative hedging* triggered strictly when a proposal outlives an adaptive quorum envelope.

= Analytical Model

Consider a cluster of $N = 2f + 1$ replicas requiring $q = f + 1$ acknowledgments per commit. Let $T_i$ be the RTT from the leader to follower $i in {1, dots, N-1}$ with CDF $F(t)$. Commit latency equals the $(q-1)$-th order statistic $L_q = T_((q-1))$, whose survival function is
$ Pr[L_q > tau] = sum_(k=0)^(q-2) binom(N-1, k) F(tau)^k (1 - F(tau))^(N-1-k). $ <eq-cdf>

== Queueing Amplification Under Micro-Stalls

When a follower stalls for duration $Delta >> tau$, proposals issued concurrently behind the affected log entry accumulate in the leader's outbound send window. If the in-flight proposal count $W$ exceeds the quorum bandwidth-delay product $lambda hat(tau)_q$, every queued proposal inherits the stall duration even after the transient fault clears.

== Admission Pacing and Hedge Threshold

QPR caps in-flight proposals at $W^* = floor(lambda hat(tau)_q)$, where $hat(tau)_q$ is an EWMA estimate of the $(q-1)$-th fastest follower RTT. For each dispatched entry, QPR arms a single hedge timer:
$ delta_h = "clamp"(alpha hat(tau)_q, tau_"min", tau_"max"), quad alpha = 1.18. $ <eq-hedge>
If fewer than $q - 1$ acknowledgments arrive before $delta_h$ and the rolling hedge ratio remains below $rho = 0.05$, the leader sends a duplicate `AppendEntries` RPC with `EXPEDITED` DSCP marking to the slowest unacknowledged quorum member.

*Proposition 1 (Safety Preservation).* _QPR preserves the agreement and linearizability invariants of the underlying Paxos or Raft protocol._

*Proof.* Every hedged RPC carries the identical `(term, index, hash)` tuple as the original proposal. Because follower log matching is idempotent on identical indices and terms, duplicate delivery cannot alter committed prefixes or quorum intersection properties. #h(1fr) $square.stroked$

= Implementation Notes

We implemented QPR in 240 lines of Rust inside an existing Raft/Multi-Paxos transport wrapper. Two details proved critical:

+ *Quorum-plus-one fan-out:* On $N = 5$ clusters, initial dispatch targets the $q + 1 = 4$ fastest replicas rather than all five, letting the fifth node catch up asynchronously and saving 20% baseline egress.
+ *Strict token-bucket hedge budget:* A sliding 10-second window enforces $rho <= 0.05$, guaranteeing that correlated WAN brownouts never trigger retry storms.

= Experimental Evaluation

#figure(
  placement: top,
  scope: "parent",
  table(
    columns: (1.55in, 0.72in, 0.72in, 0.80in, 0.86in, 0.88in, 1.05in),
    stroke: none,
    align: (left, right, right, right, right, right, right),
    inset: (x: 4.5pt, y: 4pt),
    table.hline(stroke: 0.9pt),
    table.header(
      ..([Protocol], [P50 (ms)], [P99 (ms)], [P99.9 (ms)], [P99.9 / P50], [Throughput], [WAN Overhead]).map(h => text(hyphenate: false, weight: "bold", h)),
    ),
    table.hline(stroke: 0.45pt),
    [Multi-Paxos @lamport1998part], [18.4], [94.2], [241.0], [13.1#sym.times], [24.1 k/s], [0.0%],
    [Raft (Batched) @ongaro2014raft], [21.0], [88.5], [218.6], [10.4#sym.times], [24.6 k/s], [0.0%],
    [EPaxos @moraru2013epaxos], [*14.2*], [67.8], [172.4], [12.1#sym.times], [25.0 k/s], [+11.4%],
    [QPR (Hedging Only)], [15.9], [46.2], [112.7], [7.1#sym.times], [24.8 k/s], [+4.6%],
    [QPR (Full)], [15.6], [*31.4*], [*54.8*], [*3.5#sym.times*], [*25.0 k/s*], [+3.1%],
    table.hline(stroke: 0.9pt),
  ),
  caption: [Five-region geo-distributed commit latency, tail amplification ratio, throughput, and WAN bandwidth overhead under 40 ms follower stall bursts (25 k ops/s, 4 KiB payloads).],
) <tbl-letter>

We benchmarked a five-region deployment (`us-west`, `us-central`, `us-east`, `eu-west`, `eu-central`) on 8-vCPU instances with local NVMe WAL storage. Clients issued 25,000 writes/s (4 KiB values) while a fault injector applied 40 ms delay spikes to one randomly chosen follower every 30 seconds.

@tbl-letter summarizes end-to-end performance and @fig-compact compares tail compression directly. Multi-Paxos and batched Raft exhibit 10.4#sym.times–13.1#sym.times tail amplification (`P99.9 / P50`). Enabling hedging without pacing halves P99.9 to 112.7 ms, but burst-induced leader queuing still leaks into the tail. Full QPR compresses the tail ratio to 3.5#sym.times (54.8 ms P99.9)—a 77% reduction over Multi-Paxos—at just +3.1% extra WAN traffic.

In a companion sensitivity sweep across hedge ratios $rho in [0.01, 0.10]$, setting $rho = 0.05$ captures 96% of the achievable tail reduction while keeping peak WAN link utilization within 4% of baseline even when two followers degrade simultaneously.

#figure(
  compact-chart(),
  caption: [P99 and P99.9 commit latencies across baselines on a shared 0–250 ms axis.],
) <fig-compact>

#colbreak()

= Conclusion

Coupling lightweight admission pacing with a 5%-capped hedge budget eliminates the dominant sources of consensus tail amplification across wide-area networks. Because QPR requires zero protocol-level safety changes and under 250 lines of transport code, it provides an immediately deployable path to predictable geo-distributed SLOs.

#v(0.4em)
#show bibliography: set text(size: 0.88em)
#show bibliography: set par(leading: 0.62em, spacing: 0.6em)
#bibliography("refs.bib", title: "References", style: "ieee")

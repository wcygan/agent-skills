// ============================================================================
// 04: Formal Technical Letter & Research Memorandum (LaTeX scrlttr2 + Tufte Sidenotes)
// Warm Charter serif + dedicated outer margin lane for sidenotes & citations
// ============================================================================

#let ink = rgb("#1E1E1E")
#let muted = rgb("#5A5A5A")
#let rule-color = rgb("#B8B8B8")
#let accent = rgb("#7A1F2B") // Classic scholarly burgundy accent (grayscale-safe)

#set document(
  title: "Technical Memorandum: Adopting Quorum-Paced Replication",
  author: "Elena Vance",
)

// Asymmetric Tufte / Bell Labs Memo geometry:
// Page width = 8.5in; Left = 0.95in; Body = 5.05in; Gutter = 0.25in; Margin notes = 1.65in; Outer right = 0.60in
#set page(
  paper: "us-letter",
  margin: (left: 0.95in, right: 2.50in, top: 0.90in, bottom: 0.90in),
  header: context {
    if counter(page).get().first() > 1 {
      box(width: 6.95in, block(
        width: 100%,
        stroke: (bottom: 0.4pt + rule-color),
        inset: (bottom: 4pt),
        {
          set text(font: "Helvetica Neue", size: 7.8pt, fill: muted, tracking: 0.04em)
          grid(
            columns: (1fr, auto),
            [TECHNICAL MEMORANDUM · MEMO-2026-12-30],
            [PAGE #counter(page).display("1")],
          )
        },
      ))
    }
  },
  footer: context {
    if counter(page).get().first() == 1 {
      box(width: 6.95in, block(
        width: 100%,
        stroke: (top: 0.35pt + rule-color),
        inset: (top: 4.5pt),
        {
          set text(font: "Helvetica Neue", size: 7.5pt, fill: muted)
          grid(
            columns: (1fr, auto),
            [Meridian Systems Lab · 540 Howard St, San Francisco, CA 94105],
            [Distribution: Core Infrastructure],
          )
        },
      ))
    }
  },
)

// --- Typography (Warm Book Serif + Crisp Sans Margin Notes) ---
#set text(
  font: "Charter",
  size: 10.2pt,
  fill: ink,
  lang: "en",
  hyphenate: true,
)
#show math.equation: set text(font: "New Computer Modern Math", size: 10pt, fill: ink)
#show raw: set text(font: "Menlo", size: 8.3pt)

#set par(
  justify: true,
  leading: 0.64em,
  spacing: 0.78em,
)

// --- Restrained Letter / Memo Headings ---
#show heading.where(level: 1): it => {
  block(sticky: true, {
    v(1.1em, weak: true)
    set text(font: "Charter", size: 11.2pt, weight: "bold", fill: ink)
    it.body
    v(0.28em, weak: true)
  })
}

// --- Tufte-Style Sidenote Helper (Zero Packages) ---
#let sn-counter = counter("sidenote")
#let sidenote(dy: 0pt, body) = {
  sn-counter.step()
  context {
    let n = sn-counter.display()
    text(fill: accent, weight: "bold", super(n))
    // Right edge of 1.65in box shifted right by 1.90in from body's right edge => 0.25in gutter
    place(
      right,
      dx: 1.90in,
      dy: dy - 0.85em,
      box(width: 1.65in, {
        set align(left)
        set par(justify: false, leading: 0.48em, spacing: 0.35em)
        set text(font: "Helvetica Neue", size: 7.7pt, fill: muted, number-width: "tabular", hyphenate: false)
        text(fill: accent, weight: "bold")[#n.]
        h(0.3em)
        body
      }),
    )
  }
}

#let margin-note(dy: 0pt, body) = {
  place(
    right,
    dx: 1.90in,
    dy: dy - 0.75em,
    box(width: 1.65in, {
      set align(left)
      set par(justify: false, leading: 0.48em)
      set text(font: "Helvetica Neue", size: 7.7pt, fill: muted, number-width: "tabular", hyphenate: false)
      body
    }),
  )
}

#show table: set text(font: "Helvetica Neue", size: 8.4pt, number-width: "tabular")

// ============================================================================
// FULL-WIDTH LETTERHEAD & FORMAL MEMO HEADER (Spans Body + Margin Lane)
// ============================================================================
#box(width: 6.95in, {
  grid(
    columns: (1fr, auto),
    align: (left + bottom, right + bottom),
    [
      #text(font: "Helvetica Neue", size: 9pt, weight: "bold", tracking: 0.14em, fill: accent)[MERIDIAN SYSTEMS LAB] \
      #text(font: "Charter", size: 8.8pt, style: "italic", fill: muted)[Technical Memorandum · Architecture & Reliability Group]
    ],
    [
      #text(font: "Helvetica Neue", size: 8.2pt, fill: muted, number-width: "tabular")[
        REF: MEMO-2026-12-30 \
        December 30, 2026
      ]
    ],
  )
  v(0.2em)
  line(length: 100%, stroke: 1.3pt + ink)
  v(-0.85em)
  line(length: 100%, stroke: 0.4pt + rule-color)
  v(0.65em)

  // Aligned Letter Metadata Block
  set text(size: 9.5pt)
  grid(
    columns: (0.85in, 1fr),
    row-gutter: 0.35em,
    text(font: "Helvetica Neue", size: 8pt, weight: "bold", tracking: 0.06em, fill: muted)[TO],
    [Core Infrastructure & Storage Leadership],
    text(font: "Helvetica Neue", size: 8pt, weight: "bold", tracking: 0.06em, fill: muted)[FROM],
    [Elena Vance, Principal Distributed Systems Engineer (with M. Chen & P. Subramanian)],
    text(font: "Helvetica Neue", size: 8pt, weight: "bold", tracking: 0.06em, fill: muted)[SUBJECT],
    [*Recommendation to Enable Quorum-Paced Replication (QPR) in Production Clusters*],
  )
  v(0.55em)
  line(length: 100%, stroke: 0.5pt + rule-color)
})

#v(0.75em)

// ============================================================================
// LETTER BODY WITH TUFTE-STYLE MARGIN NOTES
// ============================================================================

Colleagues,

Over the past quarter, our five-region metadata store met its 99.99% availability target yet breached its 75 ms P99.9 write SLO on fourteen occasions. Post-incident traces showed no node crashes or network partitions; rather, routine 30–50 ms follower pauses—chiefly NVMe flush stalls and cloud hypervisor jitter—queued dozens of serialized consensus proposals behind each delayed quorum acknowledgment.#sidenote[See Dean & Barroso, *"The Tail at Scale,"* CACM 2013, for the general fan-out amplification mechanism across multi-service RPC trees.]

This letter summarizes our evaluation of *Quorum-Paced Replication* (QPR) and requests approval to enable it across production Raft clusters during the Q1 maintenance window. QPR requires no consensus protocol migration, adds under 250 lines of transport code, and cuts five-region P99.9 commit latency by 75%.

= Why Existing Options Fall Short

Replacing our leader-based Raft engine with a leaderless protocol such as EPaxos would lower median latency by roughly 6 ms on conflict-free keys, but introduces two-RTT conflict resolution paths, $+11.4\%$ cross-region coordination traffic, and a multi-quarter verification effort.#sidenote[Moraru et al., SOSP 2013. In our internal YCSB-A contention replay (12% hot keys), EPaxos's slow path triggered on 9.4% of writes.] Conversely, enabling naive RPC hedging without admission control halves P99.9 under light load yet destabilizes WAN links during regional packet loss.

= The Proposed Pacing Mechanism

QPR separates two orthogonal controls inside the leader's outbound transport:

+ *Bandwidth-delay admission pacing.* We bound in-flight proposals to $W^* = floor(lambda dot hat(tau)_q)$, where $lambda$ is the sustained commit drain rate and $hat(tau)_q$ is the exponentially weighted RTT of the $(q-1)$-th fastest follower. Holding $W <= W^*$ keeps leader socket queues shallow so a single stalled follower never drags a deep backlog into the tail.
+ *Budget-capped speculative hedging.*#sidenote(dy: -0.2em)[*Safety invariant:* Duplicate `AppendEntries` RPCs carry identical `(term, index, hash)` tuples. Raft followers handle them idempotently; no election or commit rules change.] If a proposal has not reached quorum after
  $ delta_h = "clamp"(1.18 dot hat(tau)_q, tau_"min", tau_"max"), $
  the leader sends one duplicate `AppendEntries` RPC marked `EXPEDITED` to the slowest unacknowledged quorum replica—subject to a hard 5% token-bucket ceiling on hedged proposals.

= Measured Impact in Staging

We replayed production write pressure (25,000 ops/s, 4 KiB payloads) across `us-west`, `us-central`, `us-east`, `eu-west`, and `eu-central` while injecting 40 ms delay bursts on a random follower every 30 seconds. Table 1 compares our current batched Raft deployment against EPaxos, unpaced hedging, and full QPR.

#margin-note(dy: 1.6em)[*Testbed note:* All four configurations ran on identical 8-vCPU NVMe nodes with TLS 1.3 enabled and 40 ms synthetic follower stalls.]

#v(0.2em)
#table(
  columns: (1.55in, 0.65in, 0.65in, 0.72in, 0.75in, 0.72in),
  stroke: none,
  align: (left, right, right, right, right, right),
  inset: (x: 4pt, y: 4.5pt),
  table.hline(stroke: 0.85pt + ink),
  table.header(
    [*Configuration*], [*P50*], [*P99*], [*P99.9*], [*Tail Ratio*], [*WAN #sym.Delta*],
  ),
  table.hline(stroke: 0.4pt + rule-color),
  [Raft (Current Prod)], [21.0 ms], [88.5 ms], [218.6 ms], [10.4#sym.times], [0.0%],
  [EPaxos (Prototype)], [14.2 ms], [67.8 ms], [172.4 ms], [12.1#sym.times], [+11.4%],
  [QPR (Hedging Only)], [15.9 ms], [46.2 ms], [112.7 ms], [7.1#sym.times], [+4.6%],
  [*QPR (Full)*], [*15.6 ms*], [*31.4 ms*], [*54.8 ms*], [*3.5#sym.times*], [*+3.1%*],
  table.hline(stroke: 0.85pt + ink),
)
#text(font: "Helvetica Neue", size: 7.8pt, fill: muted)[Table 1: Staging commit latency across five regions under periodic 40 ms follower pauses. Tail ratio is P99.9 / P50.]
#v(0.35em)

Full QPR brings P99.9 comfortably beneath our 75 ms SLO (54.8 ms, with 20 ms of headroom), reduces the tail-to-median ratio from 10.4#sym.times to 3.5#sym.times, and triggers hedges on only 2.8% of commits. Importantly, disabling admission pacing while keeping hedges degrades P99.9 to 112.7 ms, confirming that both mechanisms are required together.

= Rollout Recommendation and Rollback Plan

Because QPR operates strictly behind a runtime feature flag (`raft.qpr.enabled`) with a dynamic hedge-budget ceiling (`raft.qpr.max_hedge_ratio = 0.05`), rollback to standard Raft takes effect on the next leader heartbeat without restarting nodes or draining traffic.#sidenote[A live kill-switch test in staging reverted `raft.qpr.enabled = false` at 25 k ops/s with zero dropped requests and 0 ms leader election pause.]

I recommend a three-stage rollout starting January 12: (1) shadow latency logging on `cluster-alpha` for 48 hours to verify `tau_hat` calibration, (2) canary activation at a 2% hedge ceiling on `cluster-alpha` for one week, and (3) fleet-wide activation at 5% once P99.9 remains below 60 ms across two full weekly compaction cycles. Please reply with any concerns before Friday's architecture review.

#v(0.8em)
#block(breakable: false)[
  Respectfully,
  #v(1.4em)
  #text(size: 13pt, style: "italic", fill: accent)[Elena Vance]
  #v(0.15em)
  *Elena Vance* \
  #text(size: 9pt, fill: muted)[Principal Engineer, Architecture & Reliability Group] \
  #text(font: "Menlo", size: 8pt, fill: muted)[evance\@meridian.org · Artifact: WP-2026-04]
]

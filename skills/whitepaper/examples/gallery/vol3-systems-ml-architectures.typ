// Volume 3 of the 48-Visualization Typst & LaTeX Compendium:
// Systems, ML, Protocol & Hardware Schematics (12 distinct visualizations).

#import "../../resources/whitepaper-template.typ": whitepaper
#import "../../resources/tokens.typ": colors, fonts, strokes, space, booktabs, metric-strip
#import "vol3_figures.typ": (
  fig-transformer-block,
  fig-gpu-flashattention,
  fig-paged-attention,
  fig-raft-fsm,
  fig-dag-critical-path,
  fig-uml-sequence,
  fig-packet-bitfield,
  fig-dualpipe-waterfall,
  fig-lsm-compaction,
  fig-layered-stack,
  fig-sankey-flow,
  fig-decision-tree,
)

#let dualpipe-data = json("data/dualpipe.json")
#let sankey-data = json("data/sankey.json")

#let dp-lanes = dualpipe-data.lanes.len()
#let dp-steps = dualpipe-data.num_steps
#let dp-bubbles = dualpipe-data.lanes.map(l => l.cells.filter(c => c.kind == "bubble").len()).sum()
#let dp-bubble-pct = calc.round(100.0 * dp-bubbles / (dp-lanes * dp-steps), digits: 1)
#let dp-active-pct = calc.round(100.0 - dp-bubble-pct, digits: 1)

#let sk-total = sankey-data.total_krps
#let sk-slo = sankey-data.stages.at(2).nodes.at(0).value
#let sk-l1 = sankey-data.stages.at(1).nodes.at(0).value
#let sk-quorum = sankey-data.stages.at(1).nodes.at(1).value
#let sk-hedged = sankey-data.stages.at(1).nodes.at(2).value
#let sk-shed = sankey-data.stages.at(1).nodes.at(3).value

#show: whitepaper.with(
  title: "Systems, ML, Protocol & Hardware Schematics",
  subtitle: "Volume 3 of the 48-Visualization Publication Compendium in Native Typst",
  authors: (
    (name: "Architecture & Visualization Group", affiliation: "Systems Engineering Compendium"),
  ),
  date: "2026",
  doc-id: "COMPENDIUM · VOLUME 3",
  subject: "Systems, ML, Protocol & Hardware Schematics",
  register: "whitepaper",
  abstract: [
    Technical whitepapers in machine learning infrastructure, distributed storage, and network transport depend on structural schematics that make memory hierarchies, state transitions, wire layouts, and execution schedules legible at a glance. This third volume presents twelve distinct, print-ready vector visualizations compiled directly in Typst 0.15 from a single design-token specification. Across neural blocks, GPU SRAM tiling, virtualized KV-caches, Raft consensus state machines, critical-path DAGs, UML sequences, protocol bitfields, JSON-driven pipeline waterfalls, LSM-tree compaction tiers, layered platform stacks, volume-scaled Sankey ribbons, and leaf-bar decision trees, every figure shares one restrained palette, tabular typography, and grayscale-safe visual encoding.
  ],
  bib: bibliography("refs.bib", style: "ieee"),
)

#metric-strip((
  (label: "Distinct Schematics", value: "12", note: "Zero repeated chart forms"),
  (label: "Native Vector Engines", value: "5", note: "Fletcher, CeTZ, Chronos, Bytefield, Typst"),
  (label: "Measure & Palette", value: "6.1 in", note: "Single-source tokens.json"),
  (label: "Data-Driven Figures", value: "100%", note: "Exact JSON & vector geometry"),
))

Modern systems documentation often fails at the boundary between prose and architecture diagrams: raster screenshots blur in print, ad-hoc colors clash with body typography, and hand-typed numbers drift out of sync with benchmark logs. Every visualization in this volume is generated as native vector geometry at the exact 6.1-inch text measure, pairing a single accent signal (`#1d4f91`) with neutral ink, surface tints, dash patterns, and weight contrast so claims remain unambiguous even in monochrome print. @tab-catalog summarizes the twelve architectural forms and the Typst engine selected for each.

#figure(
  kind: table,
  placement: none,
  booktabs(
    columns: (auto, 1.35fr, 0.9fr, 1.45fr),
    align: (right, left, left, left),
    header: ([Fig.], [Architectural Form], [Engine], [Primary Visual Encoding]),
    rows: (
      ([1], [Transformer Residual Block], [CeTZ `0.5.3`], [Pre-LN operator blocks + skip arcs]),
      ([2], [GPU HBM/SRAM FlashAttention], [CeTZ `0.5.3`], [Tiled matrices + bandwidth bus]),
      ([3], [PagedAttention KV-Cache Map], [CeTZ `0.5.3`], [Block table + non-contiguous pages]),
      ([4], [Raft Consensus State Machine], [Fletcher `0.5.8`], [State pills + curved guard loops]),
      ([5], [DAG Critical-Path Dataflow], [Fletcher `0.5.8`], [Accent critical path + slack badges]),
      ([6], [UML Sequence (`alt`/`loop`)], [Chronos `0.3.0`], [Lifelines + conditional fragments]),
      ([7], [Protocol Packet Bitfield], [Bytefield `0.0.9`], [32-bit ruler + byte-offset groups]),
      ([8], [DualPipe Execution Waterfall], [Pure Typst + JSON], [6-lane schedule + hatched bubbles]),
      ([9], [LSM-Tree Compaction Tiers], [CeTZ `0.5.3`], [Overlapping L0 vs. sorted L1/L2]),
      ([10], [Layered Platform Stack], [Pure Typst Grid], [5 horizontal tiers + 2 sidebars]),
      ([11], [Sankey Request/Latency Flow], [CeTZ `0.5.3` + JSON], [Volume-proportional Bezier ribbons]),
      ([12], [Decision Tree w/ Leaf Bars], [CeTZ `0.5.3`], [Split predicates + stacked micro-bars]),
    ),
  ),
  caption: [Catalog of the twelve distinct architectural visualizations in Volume 3, their Typst rendering engines, and their primary visual encodings.],
) <tab-catalog>

= Neural & Accelerator Architecture Schematics

Deep learning systems couple mathematical graph structure tightly to physical memory bandwidth. In transformer inference and training, three schematics carry most of the explanatory burden: the residual block dataflow, the off-chip to on-chip tiling schedule, and the virtual-to-physical KV-cache mapping.

Modern decoder-only transformers adopt Pre-LayerNorm (typically RMSNorm) placement so gradients propagate cleanly along an unobstructed identity highway @vaswani2017attention. As illustrated in @fig-transformer, each decoder layer applies two residual sub-layers—Masked Multi-Head Attention and a gated SwiGLU Feed-Forward Network—while preserving the `[B, S, d]` activation tensor shape across skip connections.

#figure(
  fig-transformer-block(),
  placement: none,
  alt: "Horizontal Pre-LN Transformer decoder block showing RMSNorm, Masked Multi-Head Attention, residual addition, second RMSNorm, SwiGLU FFN, and final residual addition, with arched skip connections and tensor shape annotations.",
  caption: [Pre-LN Transformer decoder block highlighting the two residual bypass highways that preserve `[B, S, d]` tensor geometry across attention and SwiGLU sub-layers.],
) <fig-transformer>

Standard scaled dot-product attention is memory-bandwidth bound because materializing the quadratic $N times N$ score and probability matrices forces repeated round-trips to off-chip HBM. FlashAttention eliminates that bottleneck by tiling $Q$, $K$, and $V$ into SRAM-resident blocks and maintaining online softmax statistics $(m_i, ell_i)$ inside on-chip registers @dao2022flashattention. @fig-flashattention contrasts the 3.35 TB/s HBM3e tier against the 19 TB/s on-chip SRAM tier—a $5.7times$ bandwidth ratio—and shows how only the final output tile $O_i$ is written back to HBM.

#figure(
  fig-gpu-flashattention(),
  placement: top,
  alt: "Schematic contrasting off-chip HBM3e holding tiled Q, K, V, and O matrices against on-chip SRAM and Tensor Cores running a fused tiled GEMM, online softmax, and output accumulation loop with a 5.7x bandwidth ratio badge.",
  caption: [IO-aware FlashAttention tiling keeps intermediate $B_r times B_c$ attention blocks inside 19 TB/s on-chip SRAM, writing only the final output tile $O_i$ back to HBM3e.],
) <fig-flashattention>

During autoregressive decoding, contiguous KV-cache pre-allocation wastes over half of GPU memory on internal reservation slack and external fragmentation. PagedAttention borrows virtual memory paging from operating systems: each sequence sees contiguous logical blocks while a lightweight block table maps them to arbitrary physical GPU pages @kwon2023vllm. @fig-paged-attention demonstrates how two concurrent requests (`Request A` and `Request B`) share physical page `P2` for an identical system-prompt prefix via copy-on-write reference counting (`ref=2`), eliminating redundant prefill storage without requiring contiguous free regions.

#figure(
  fig-paged-attention(),
  placement: none,
  alt: "Three-column PagedAttention mapping showing logical KV blocks for Request A and Request B, per-request block tables with reference counts, and non-contiguous physical GPU KV pool pages P0 through P7 with shared page P2 highlighted.",
  caption: [PagedAttention decouples logical token order from physical GPU pages, allowing concurrent requests to share system-prompt page `P2` via copy-on-write reference counting.],
) <fig-paged-attention>

= Consensus, Execution Graphs & Protocol Lifecycles

Control-plane correctness and serving tail latency depend on explicit state transitions, dependency graphs, and wire-level message orderings. Unlike statistical charts, these diagrams must encode exact invariants: guard conditions on every edge, critical-path dominance, and branching retry boundaries.

Raft decomposes replicated log consensus into three mutually exclusive server roles—Follower, Candidate, and Leader—governed by monotonically increasing term numbers @ongaro2014raft. @fig-raft-fsm traces the complete lifecycle: a Follower starts an election upon timeout, transitions to Leader strictly upon gathering a quorum majority, emits periodic `AppendEntries` heartbeats to retain authority, and steps down immediately whenever any peer advertises a higher term.

#figure(
  fig-raft-fsm(),
  placement: top,
  alt: "Raft consensus finite state machine with Follower, Candidate, and Leader states, initial boot transition, curved transitions for election timeout, majority vote, and higher-term step-down, plus self-loops for split votes and heartbeats.",
  caption: [Raft consensus state machine showing quorum-gated promotion to Leader, split-vote re-election loops, and immediate higher-term step-down transitions back to Follower.],
) <fig-raft-fsm>

In low-latency serving pipelines, optimizing an operator off the critical path yields zero improvement to end-to-end response time. @fig-dag-critical-path models an inference request DAG where the highlighted critical path—`Ingest RPC` (2 ms) through `Prefill Attn` (28 ms) to `Stream Out` (2 ms)—totals 54 ms. Two concurrent branches (`KV Lookup -> Prefix Fetch` at 15 ms with 2 ms slack, and `Safety Guard -> Policy Filter` at 13 ms with 37 ms slack) execute in parallel without extending completion latency unless their tail variance consumes their available slack.

#figure(
  fig-dag-critical-path(),
  placement: none,
  alt: "Directed acyclic execution graph with ten operator nodes and millisecond latency badges; the six-node critical path totaling 54 ms is highlighted in blue while two parallel branches are drawn with dashed edges and 2 ms and 37 ms slack annotations.",
  caption: [Execution DAG for an inference request showing the 54 ms critical path dominated by `Prefill Attn` alongside two parallel branches with 2 ms and 37 ms of scheduling slack.],
) <fig-dag-critical-path>

When a connection protocol combines cryptographic negotiation with replicated session state, linear arrow lists hide branch semantics. @fig-uml-sequence uses UML `alt`/`else` and `loop` combined fragments to capture a quorum-backed TLS 1.3 handshake: returning clients take the single-hop 0-RTT fast path when a session ticket is valid, whereas cold connections fall back to `Auth / KMS` verification before the `Edge Proxy` commits the session lease to the `Raft Leader` with bounded retry on leadership redirects.

#figure(
  fig-uml-sequence(),
  placement: top,
  alt: "UML sequence diagram across Client, Edge Proxy, Auth/KMS, and Raft Leader featuring an alt/else fragment for 0-RTT ticket validation versus cold KMS handshake and a retry loop for lease commits.",
  caption: [UML sequence diagram of a quorum-backed TLS 1.3 handshake separating the 0-RTT fast path from cold KMS verification and bounded Raft lease-commit retries.],
) <fig-uml-sequence>

= Wire Formats, Pipeline Schedules & Storage Internals

Hardware-proximate protocols, distributed training schedules, and persistent storage engines operate on strict bit boundaries, synchronized time slots, and exponential capacity ratios. Visualizing these constraints accurately requires rigid coordinate grids rather than free-form node graphs.

Modern multiplexed transports such as QUIC pack connection routing, version negotiation, packet sequencing, and authenticated encryption boundaries into compact, aligned headers to avoid head-of-line blocking @iyengar2021quic. @fig-packet-bitfield renders a 32-bit-wide multiplexed RPC packet layout with explicit bit indices, left-hand structural brackets distinguishing the 12-byte fixed header from the 4-byte integrity footer and AEAD payload, and hexadecimal byte offsets along the right margin.

#figure(
  fig-packet-bitfield(),
  placement: none,
  alt: "32-bit-wide protocol packet bitfield diagram with bit ruler 0 to 31, four single-bit flags F K S A, Version, Header Length, Traffic Class, 32-bit DCID, Stream ID, Packet Number, Payload Length, AEAD Auth Tag Prefix, and multi-row encrypted RPC payload.",
  caption: [Wire-level bitfield layout of a multiplexed RPC transport packet grouping the 12-byte fixed header, 4-byte integrity metadata, and variable-length AEAD-encrypted payload.],
) <fig-packet-bitfield>

Large-scale Mixture-of-Experts training suffers from severe pipeline bubbles and cross-node All-to-All stalls under naive 1F1B schedules. Bidirectional DualPipe feeds micro-batches from both ends of the stage ring simultaneously, overlapping forward computation with backward passes and hiding expert dispatch communication @deepseek2024v3. @fig-dualpipe renders a 6-rank, 16-step execution waterfall directly from `data/dualpipe.json`: across all 96 rank-slots, diagonal-hatched pipeline bubbles account for only #dp-bubble-pct% of schedule time, sustaining #dp-active-pct% active compute and communication utilization.

#figure(
  fig-dualpipe-waterfall(dualpipe-data),
  placement: none,
  alt: "Six-lane DualPipe execution waterfall over 16 time steps generated from JSON, displaying Forward, Backward, Overlapped F/B, MoE All-to-All, and diagonally hatched pipeline bubbles with per-rank utilization percentages and a 14.6% overall bubble ratio.",
  caption: [JSON-driven 6-lane DualPipe execution waterfall illustrating bidirectional forward/backward overlap, MoE All-to-All dispatch slots, and a #dp-bubble-pct% diagonally hatched bubble ratio.],
) <fig-dualpipe>

Write-heavy storage engines convert random disk updates into sequential I/O by buffering mutations in a memory-resident MemTable backed by an append-only Write-Ahead Log (WAL) before flushing immutable sorted string tables (SSTables) to disk @oneil1996lsm. As depicted in @fig-lsm-compaction, Level 0 accumulates overlapping key ranges directly from MemTable flushes, whereas leveled background compaction merge-sorts runs into disjoint, key-partitioned tiers (`L1` at $10times$ and `L2` at $100times$ capacity), reclaiming shadowed values and tombstones while bounding point-lookup amplification via Bloom filters and fence pointers.

#figure(
  fig-lsm-compaction(),
  placement: none,
  alt: "LSM-Tree storage hierarchy showing Write/Delete splitting into an append-only WAL and Active/Immutable MemTables, flushing 64 MB runs to overlapping Level 0 SSTables, and merge-sorting into disjoint 10x Level 1 and 100x Level 2 sorted runs.",
  caption: [LSM-Tree leveled compaction hierarchy contrasting overlapping Level 0 flush runs against disjoint, exponentially sized Level 1 ($10times$) and Level 2 ($100times$) sorted SSTables.],
) <fig-lsm-compaction>

= System Stacks, Request Flows & Anomaly Triage

End-to-end production architecture must connect low-level hardware primitives to operator-facing SLOs and automated diagnostics. The final three schematics step up to fleet scale: a full-stack serving topology, a volume-conserving request flow diagram, and an interpretable triage classifier.

Production LLM serving platforms integrate five tightly coupled horizontal layers—from tensor-core hardware and RDMA fabric through the PagedAttention runtime up to prefix-aware batching and the API gateway—governed orthogonally by control-plane rollout automation and continuous telemetry. @fig-layered-stack lays out this architecture with the inference runtime highlighted as the focal execution tier and two full-height vertical sidebars making cross-cutting control and observability dependencies explicit.

#figure(
  fig-layered-stack(),
  placement: none,
  alt: "Five-tier horizontal system architecture stack from L1 Accelerator Hardware up to L5 Client and API Gateway with L3 Inference Runtime Engine highlighted, flanked on the right by full-height Control Plane and Observability vertical sidebars.",
  caption: [Five-layer AI inference platform architecture highlighting the L3 inference runtime engine alongside cross-cutting Control Plane and Observability vertical planes.],
) <fig-layered-stack>

Average latency hides tail behavior; understanding why requests miss an SLO requires conserving exact traffic volume across caching, quorum, and hedged-request fan-out paths @dean2013tail. @fig-sankey-flow renders a data-driven Sankey diagram from `data/sankey.json` where every Bezier ribbon's vertical thickness is strictly proportional to its share of #str(sk-total)k req/s ingress traffic: `L1 Edge Cache` absorbs #str(sk-l1)k req/s at 1.8 ms p99, `Fast Quorum` serves #str(sk-quorum)k req/s, and `Hedged Path` rescues #str(sk-hedged)k req/s from straggler tails, delivering #str(sk-slo)k req/s (#sk-slo%) within the 50 ms SLO while shedding #str(sk-shed)k req/s under overload.

#figure(
  fig-sankey-flow(sankey-data),
  placement: none,
  alt: "Three-stage Sankey diagram scaled strictly to 100.0k req/s ingress flowing into L1 Edge Cache (42.0k), Fast Quorum (38.0k), Hedged Path (16.5k), and Timeout/Shed (3.5k), then converging into Within 50 ms SLO (93.2k), Degraded (3.3k), and 503 Shed/Timeout (3.5k).",
  caption: [Volume-proportional Sankey flow of #str(sk-total)k req/s across edge caching, fast quorum, and hedged execution paths, showing #sk-slo% of requests meeting the 50 ms SLO.],
) <fig-sankey-flow>

When SLO burn alerts fire, on-call engineers need rapid root-cause attribution across queue contention, cache pressure, and runtime stalls without inspecting opaque black-box scores. @fig-decision-tree displays a depth-3 triage decision tree trained on 12,400 traced RPC spans, pairing explicit threshold predicates at internal nodes with compact stacked class-proportion micro-bars inside every leaf so operators can read both the dominant diagnosis and residual class purity at a glance.

#figure(
  fig-decision-tree(),
  placement: none,
  alt: "Binary decision tree rooted at p99_queue <= 8.5 ms splitting on cache_miss, gc_pause, and in_flight into five leaf nodes, each containing a stacked three-class proportion micro-bar for Healthy, Queue Contention, and GC/Thermal Stall.",
  caption: [Interpretable anomaly-triage decision tree pairing threshold split predicates with stacked leaf class-proportion micro-bars across 12,400 traced RPC spans.],
) <fig-decision-tree>

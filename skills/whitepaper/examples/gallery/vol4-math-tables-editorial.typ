// ============================================================================
// vol4-math-tables-editorial.typ
// Volume 4 of the 48-Visualization Typst & LaTeX Compendium:
// Math, Scientific Domains, Tables & Editorial Visuals (12 distinct visuals).
// ============================================================================

#import "@preview/lilaq:0.7.0" as lq
#import "../../resources/whitepaper-template.typ": whitepaper
#import "../../resources/tokens.typ": colors, booktabs, micro-bar, harvey-ball, callout, metric-strip
#import "../../resources/figures.typ": timeline, fmt1, sparkline, heat-cell, tick-size
#import "../../resources/figures-extended.typ": calendar-heatmap
#import "../../resources/plots.typ": plot-theme, callout-badge, tufte-callout-figure
#import "vol4_visuals.typ": (
  elbo-annotated-eq,
  pullback-diagram,
  convex-projection,
  incident-venn,
  active-rc-circuit,
)

#let data = json("data/vol4-data.json")

#show: whitepaper.with(
  title: "Volume 4: Mathematics, Scientific Domains, Tables & Editorial Visuals",
  subtitle: "Twelve publication-grade visualizations spanning annotated equations, category theory, optimization fields, circuits, vector tables, and Tufte callouts",
  authors: (
    (name: "Visualization Compendium Group", affiliation: "Distributed Systems & Mathematical Typography Lab"),
  ),
  date: "December 2026",
  doc-id: "COMPENDIUM VOL. 4 · MATH, TABLES & EDITORIAL",
  register: "whitepaper",
  columns: 1,
  abstract: [
    Beyond standard line and bar charts, high-impact technical papers rely on formal mathematical diagrams, dynamical vector fields, domain schematics, micro-visual tables, and editorial callout layouts. Volume 4 of the 48-Visualization Compendium demonstrates twelve distinct archetypes compiled under one shared token system: annotated multi-term equations, commutative pullback squares, phase portraits, 3D loss landscapes, convex projection proofs, proportional Venn sets, active RC filter schematics, leaderboard and Harvey-ball tables, a 26-week SLA calendar heatmap, a multi-track engineering timeline, and a Tufte-style margin-keyed hero plot.
  ],
  bib: bibliography("refs.bib"),
)

#metric-strip((
  (label: "Distinct Visuals", value: "12", note: "10 figures · 2 tables"),
  (label: "Native Typst", value: "10 / 12", note: "Pure Typst + CeTZ/Fletcher/Lilaq"),
  (label: "Exact Python PDFs", value: "2 / 12", note: "6.10 in Type 42 STIXGeneral"),
  (label: "Shared Design", value: "1 Token Set", note: "Single JSON & palette"),
))

= Mathematical Analysis & Formal Proofs

Mathematical exposition benefits when notation, geometry, and dynamics share the exact optical font and restrained accent hierarchy of body prose @bringhurst2012elements. The five figures in this section progress from symbolic callouts and categorical arrows to continuous dynamical systems and convex geometry.

== Annotated Multi-Term Equations and Commutative Diagrams

Dense variational objectives often force readers to hunt through prose to match algebraic terms with intuition. @fig:elbo uses `mannot:0.4.0` to attach vertical color-coded leaders directly above and below the Evidence Lower Bound (ELBO), separating expected reconstruction likelihood from prior Kullback–Leibler regularization and the marginal log-evidence ceiling.

#figure(
  placement: top,
  alt: "Annotated Evidence Lower Bound equation breaking out the variational lower bound, expected reconstruction likelihood, prior KL regularization penalty, and marginal log-evidence upper bound.",
  caption: [Color-coded multi-term decomposition of the variational Evidence Lower Bound (ELBO) linking each algebraic term to its probabilistic role.],
  elbo-annotated-eq(),
) <fig:elbo>

Formal semantics and distributed consistency proofs @lamport1998part routinely express universal properties through commutative squares. @fig:pullback renders a category-theoretic pullback $A times_C B$ in `fletcher:0.5.8`, distinguishing solid projections ($pi_1, pi_2$) and morphisms ($f, g$) from muted outer cone arrows ($u, v$) and the dashed accented unique mediating morphism $exists! h$, anchored by a standard pullback corner mark.

#figure(
  placement: top,
  alt: "Category-theoretic pullback commutative diagram with apex Q, pullback object A times_C B, projections pi_1 and pi_2 to A and B, morphisms f and g to C, outer cone maps u and v, and dashed unique morphism exists! h.",
  caption: [Commutative pullback square illustrating the universal mediating morphism $exists! h: Q -> A times_C B$ induced by $f compose u = g compose v$.],
  pullback-diagram(),
) <fig:pullback>

== Dynamical Phase Portraits and 3D Loss Landscapes

Continuous vector fields and three-dimensional surfaces remain the domain of exact-width Python vector export (`6.10 in`, `STIXGeneral`, `pdf.fonttype = 42`). @fig:phase plots the negative-gradient phase portrait $-nabla f(w)$ of an ill-conditioned quadratic ravine ($kappa = 13.6$), contrasting Vanilla SGD's high-curvature zig-zag oscillations against Heavy-Ball Momentum's damped descent into $w^*$.

#figure(
  placement: top,
  caption: [Negative-gradient phase portrait over an ill-conditioned quadratic basin ($kappa = 13.6$), contrasting Vanilla SGD ravine oscillations with damped Heavy-Ball Momentum descent.],
  image(
    "figures/phase_portrait.pdf",
    width: 100%,
    alt: "Phase portrait with grey streamline vectors and soft contours of an ill-conditioned quadratic loss, comparing a dashed rust zig-zagging Vanilla SGD path against a smooth solid blue Heavy-Ball Momentum trajectory converging to the optimum star.",
  ),
) <fig:phase>

To visualize Hessian curvature differences across optimizers, @fig:landscape pairs two clean white-pane 3D loss surfaces with projected floor contours using the Crameri-aligned sequential colormap. Panel `(a)` exposes a sharp small-batch funnel ($lambda_"max" = 6.2$), whereas panel `(b)` depicts a broad flat basin ($lambda_"max" = 0.9$) resilient to weight perturbations.

#figure(
  placement: top,
  caption: [Dual 3D loss landscapes with projected base contours contrasting (a) a sharp high-curvature basin ($lambda_"max" = 6.2$) and (b) a flat low-curvature minimum ($lambda_"max" = 0.9$).],
  image(
    "figures/loss_landscape_3d.pdf",
    width: 100%,
    alt: "Side-by-side 3D surface plots with white panes and Crameri-colored projected base contours: panel a shows a narrow steep loss minimum labeled lambda_max equals 6.2; panel b shows a wide flat basin labeled lambda_max equals 0.9.",
  ),
) <fig:landscape>

== Convex Projection Proof Schematic

Textbooks and theory appendices rely on exact geometric constructions where tangency and orthogonality are mathematically true rather than eyeballed. @fig:convex constructs a smooth convex body $cal(C)$ in `cetz:0.5.3` with an analytically computed supporting hyperplane $H$ at the Euclidean projection $Pi_(cal(C))(x)$, proving visually that the obtuse angle $theta >= 90 degree$ guarantees the first-order optimality inequality $chevron.l x - Pi_(cal(C))(x), thin y - Pi_(cal(C))(x) chevron.r <= 0$ for every $y in cal(C)$.

#figure(
  placement: top,
  alt: "Convex projection geometry diagram showing a shaded convex ellipse C, external point x, boundary projection Pi_C(x), dashed tangent supporting hyperplane H with right-angle mark, interior point y, and obtuse angle theta >= 90 degrees.",
  caption: [Analytically tangent convex projection schematic illustrating the supporting hyperplane $H$ at $Pi_(cal(C))(x)$ and the obtuse-angle variational inequality.],
  convex-projection(),
) <fig:convex>

= Scientific Domains: Incident Sets & Analog Circuits

Domain-specific papers across reliability engineering, biology, and electrical engineering require specialized vector diagrams that inherit the paper's restrained color vocabulary instead of clashing screenshot exports.

== Three-Set Incident Root-Cause Overlap

Post-mortem reliability studies @dean2013tail often find that severe tail events stem from compounding faults rather than single triggers. @fig:venn renders a 3-set proportional Venn diagram over 140 production tail incidents in `cetz:0.5.3`, combining translucent color washes with grayscale-distinct perimeters (solid, dashed, dotted) and exact region counts showing 7 triple-factor incidents (5.0%).

#figure(
  placement: top,
  alt: "Three-set Venn diagram of 140 production tail incidents across Network Jitter (76), GC/Storage Stall (63), and Quorum/Config Skew (51), with exact counts in all seven regions including 7 triple-overlap incidents.",
  caption: [Three-set overlap of 140 geo-replicated tail incidents across network jitter, GC/storage stalls, and quorum skew, highlighting 7 compounding triple-factor outages.],
  incident-venn(),
) <fig:venn>

== Active Low-Pass Filter Circuit Schematic

Hardware-adjacent whitepapers and sensor instrumentation notes require crisp IEEE-style circuit schematics with native mathematical parameter annotations. @fig:circuit draws a second-order Sallen-Key unity-gain low-pass filter in `cetz:0.5.3` using exact zig-zag resistors ($R_1 = R_2 = 10$ k#sym.Omega), parallel-plate capacitors ($C_1 = C_2 = 15$ nF), an op-amp buffer, and ground bars yielding a Butterworth cutoff of $f_c approx 1.06$ kHz.

#figure(
  placement: top,
  alt: "IEEE circuit schematic of a second-order Sallen-Key unity-gain active low-pass filter with resistors R1 and R2 (10 kOhm), feedback capacitor C1 and shunt capacitor C2 (15 nF), op-amp buffer, ground symbol, and 1.06 kHz cutoff formula.",
  caption: [Second-order Sallen-Key active low-pass filter schematic rendered in pure CeTZ with IEEE passive symbols, unity-gain op-amp feedback, and Butterworth cutoff formula.],
  active-rc-circuit(),
) <fig:circuit>

= High-Density Tables, Grids & Editorial Visuals

Pure Typst excels at editorial information graphics where typography, data tables, and vector geometry merge seamlessly with zero external package overhead.

== Flagship Leaderboard and Harvey-Ball Capability Matrix

@tbl:leaderboard demonstrates a high-density evaluation leaderboard reading directly from JSON: throughput `micro-bar` fills, signed P99 latency deltas against Raft-Sync @ongaro2014raft, 12-hour `sparkline` histories on a shared `15–170 ms` scale, sequential Crameri `heat-cell` SLO scores, and diverging `heat-cell` burst deltas sit cleanly inside a single `#booktabs` frame.

#figure(
  placement: top,
  kind: table,
  caption: [Flagship consensus leaderboard combining inline throughput micro-bars, signed P99 deltas versus Raft-Sync, shared-scale 12-hour sparklines, and sequential/diverging Crameri heat cells.],
  booktabs(
    columns: (auto, auto, auto, auto, auto, auto, auto),
    align: (left, left, right, center, center, center, center),
    inset: (x: 5pt, y: 6pt),
    header: ([Protocol], [Thru. (kops/s)], [#sym.Delta P99], [12-hr], [Steady], [Strag.], [#sym.Delta Burst]),
    rows: data.leaderboard.rows.map(r => {
      let focus = r.name == "Paced-Quorum"
      let fmt-div(v) = {
        let d = calc.round(float(v), digits: 2)
        let s = str(calc.abs(d))
        let p = if "." in s {
          let parts = s.split(".")
          if parts.at(1).len() == 1 { s + "0" } else { s }
        } else { s + ".00" }
        if d > 0 { "+" + p } else if d < 0 { "−" + p } else { "0.00" }
      }
      let delta-col = if r.delta_p99.starts-with("+") { colors.warn } else if r.delta_p99.starts-with("−") { colors.accent } else { colors.muted }
      (
        text(weight: if focus { "bold" } else { "regular" }, fill: if focus { colors.accent } else { colors.ink }, r.name),
        stack(
          dir: ltr,
          spacing: 4pt,
          micro-bar(r.throughput, 80.0, width: 28pt, fill: if focus { colors.accent } else { colors.muted }),
          text(weight: if focus { "bold" } else { "regular" }, fmt1(r.throughput)),
        ),
        text(fill: delta-col, weight: if focus { "bold" } else { "regular" })[#r.delta_p99 ms],
        sparkline(
          r.sparkline,
          ylim: data.leaderboard.sparkline_ylim,
          width: 38pt,
          height: 11pt,
          stroke-color: if focus { colors.accent } else { colors.muted },
        ),
        heat-cell(r.steady, data.leaderboard.score_min, data.leaderboard.score_max, mode: "sequential"),
        heat-cell(r.straggler, data.leaderboard.score_min, data.leaderboard.score_max, mode: "sequential"),
        heat-cell(r.burst_delta, -0.25, 0.25, mode: "diverging", format: fmt-div),
      )
    }),
  ),
) <tbl:leaderboard>

Qualitative system surveys @moraru2013epaxos @corbett2012spanner often drown in verbose checkmarks or text cells. @tbl:capabilities encodes seven architectural properties across six consensus designs using pure-Typst vector Harvey balls, letting readers compare partial versus full native support at a single scan.

#figure(
  placement: top,
  kind: table,
  caption: [Consensus capability matrix encoded with vector Harvey balls (empty: unsupported, quarter: experimental, half: partial, three-quarter: configurable, full: native).],
  {
    booktabs(
      columns: (auto,) + (1fr,) * data.capabilities.columns.len(),
      align: (left,) + (center,) * data.capabilities.columns.len(),
      inset: (x: 4.5pt, y: 6pt),
      header: ([System], ..data.capabilities.columns.map(c => [#c])),
      rows: data.capabilities.rows.map(r => {
        let focus = r.name == "Paced-Quorum"
        let bcol = if focus { colors.accent } else { colors.ink }
        (
          text(weight: if focus { "bold" } else { "regular" }, fill: if focus { colors.accent } else { colors.ink }, r.name),
          ..r.levels.map(lvl => harvey-ball(lvl, color: bcol)),
        )
      }),
    )
    v(4pt, weak: true)
    align(right, text(size: 7.5pt, fill: colors.muted)[
      #harvey-ball(0, diameter: 7pt, color: colors.muted) None #h(8pt)
      #harvey-ball(1, diameter: 7pt, color: colors.muted) Exp. #h(8pt)
      #harvey-ball(2, diameter: 7pt, color: colors.muted) Partial #h(8pt)
      #harvey-ball(3, diameter: 7pt, color: colors.muted) Config. #h(8pt)
      #harvey-ball(4, diameter: 7pt, color: colors.muted) Native
    ])
  },
) <tbl:capabilities>

== Operational Calendar Heatmap and Engineering Rollout Timeline

Long-horizon reliability reports need compact daily granularity without 180-bar histograms. @fig:calendar packs 182 consecutive days (26 weeks, Jan–Jun) into a GitHub-style SLA uptime matrix driven by `tokens.json` sequential stops via `calendar-heatmap`, visually isolating the single degraded day on Apr 23 with a crisp warning border.

#figure(
  placement: top,
  alt: "26-week daily SLA uptime calendar heatmap from January to June with seven weekday rows, Crameri sequential fills from light to deep navy, and one outlined degraded day on April 23.",
  caption: [26-week daily SLA attainment calendar (Jan–Jun, 99.94% aggregate) colored by sequential ramp stops and flagging the sole Apr 23 degradation event.],
  calendar-heatmap(
    data.calendar_26w,
    summary: [26-week SLA: *#text(fill: colors.ink)[99.94%]* #h(6pt) · #h(6pt) 1 degraded day (Apr 23, outlined)],
  ),
) <fig:calendar>

Program-management whitepapers and RFC roadmaps benefit from true calendar-scaled Gantt timelines where visual width equals duration. @fig:timeline renders four parallel engineering tracks across nine months using pure-Typst `timeline`, anchoring three shared cross-team milestones (`Spec Freeze`, `Shadow Traffic`, `GA Cutover`) with white-haloed dashed vertical lines.

#figure(
  placement: top,
  alt: "Nine-month engineering rollout timeline from January to September 2026 across four swimlanes (Protocol Core, Transport & Hedge, Chaos Harness, Prod Canary) with vertical dashed milestone lines for Spec Freeze, Shadow Traffic, and GA Cutover.",
  caption: [Nine-month multi-track rollout schedule for Paced-Quorum v2 across four engineering swimlanes, synchronized on three release milestones.],
  timeline(
    datetime(year: 2026, month: 1, day: 1),
    datetime(year: 2026, month: 9, day: 30),
    (
      (
        label: [Protocol Core],
        spans: (
          (from: datetime(year: 2026, month: 1, day: 1),  to: datetime(year: 2026, month: 3, day: 15), label: [TLA+ Proof], tone: "neutral"),
          (from: datetime(year: 2026, month: 3, day: 16), to: datetime(year: 2026, month: 5, day: 31), label: [Pacing Engine], tone: "accent"),
          (from: datetime(year: 2026, month: 6, day: 1),  to: datetime(year: 2026, month: 8, day: 10), label: [Hardening], tone: "muted"),
        ),
      ),
      (
        label: [Transport / Hedge],
        spans: (
          (from: datetime(year: 2026, month: 2, day: 1),  to: datetime(year: 2026, month: 5, day: 15), label: [Adaptive RPC], tone: "accent"),
          (from: datetime(year: 2026, month: 6, day: 1),  to: datetime(year: 2026, month: 8, day: 10), label: [Zero-Copy IO], tone: "neutral"),
        ),
      ),
      (
        label: [Chaos Harness],
        spans: (
          (from: datetime(year: 2026, month: 3, day: 1),  to: datetime(year: 2026, month: 5, day: 31), label: [Fault Inject], tone: "warn"),
          (from: datetime(year: 2026, month: 6, day: 1),  to: datetime(year: 2026, month: 8, day: 10), label: [Soak Tests], tone: "neutral"),
        ),
      ),
      (
        label: [Prod Canary],
        spans: (
          (from: datetime(year: 2026, month: 6, day: 1),  to: datetime(year: 2026, month: 8, day: 9),  label: [10% Replay], tone: "muted"),
          (from: datetime(year: 2026, month: 8, day: 10), to: datetime(year: 2026, month: 9, day: 29), label: [Global GA], tone: "accent"),
        ),
      ),
    ),
    markers: (
      (date: datetime(year: 2026, month: 3, day: 15), label: [Spec Freeze]),
      (date: datetime(year: 2026, month: 6, day: 1),  label: [Shadow Traffic]),
      (date: datetime(year: 2026, month: 8, day: 10), label: [GA Cutover]),
    ),
    tick-format: "[month repr:short]",
    bar-height: 18pt,
    gap: 10pt,
  ),
) <fig:timeline>

== Tufte-Style Callout-Annotated Hero Figure

When a flagship executive figure must narrate three sequential mechanisms without crowding the canvas with long text boxes, pairing numbered on-plot badges with an aligned margin key delivers crisp editorial clarity. @fig:hero uses `tufte-callout-figure` from `resources/plots.typ` to pair a `lilaq:0.7.0` latency sweep (66% width) with keyed callout badges `1`, `2`, and `3` in a dedicated right margin column, walking the reader from the uncontended WAN floor through Raft's saturation knee to Paced-Quorum's bounded 80 kops/s headroom.

#let hero = data.hero_sweep

#figure(
  placement: top,
  alt: "Tufte-style editorial hero figure with a Lilaq latency-versus-load plot on the left comparing Paced-Quorum and Raft-Sync with circled badges 1, 2, and 3, paired with three aligned explanatory margin notes on the right.",
  caption: [Tufte-style callout-annotated hero figure keying three circled data inflection badges (1–3) to aligned right-margin editorial explanations.],
  tufte-callout-figure(
    left-w => {
      show: plot-theme
      set align(left)
      block(below: 5pt, text(weight: "semibold")[P99 commit latency (ms)])
      lq.diagram(
        width: left-w - 28pt,
        height: 162pt,
        xlim: (8, 84),
        ylim: (0, 225),
        margin: 0%,
        xlabel: [Offered load (kops/s)],
        xaxis: (ticks: (10, 20, 30, 40, 50, 60, 70, 80)),
        yaxis: (ticks: (0, 50, 100, 150, 200)),
        lq.hlines(hero.slo, stroke: (paint: colors.warn, thickness: 0.8pt, dash: "dashed")),
        lq.place(11, hero.slo + 5, align: left + bottom, text(size: tick-size - 0.3pt, weight: "semibold", fill: colors.warn)[75 ms SLO]),
        lq.plot(hero.x, hero.raft, color: colors.muted, mark: "s", mark-size: 3.0pt, stroke: (thickness: 1.15pt, dash: "dashed")),
        lq.plot(hero.x, hero.paced, color: colors.accent, mark: "o", mark-size: 3.6pt, stroke: (thickness: 1.75pt)),
        lq.place(68, 186, align: right + bottom, text(size: tick-size, fill: colors.muted, weight: "semibold")[Raft-Sync]),
        lq.place(74, 30, align: right + top, text(size: tick-size, fill: colors.accent, weight: "bold")[Paced-Quorum]),
        lq.place(14, 11, align: center + horizon, callout-badge(1, fill: colors.accent)),
        lq.place(41, 93, align: center + horizon, callout-badge(2, fill: colors.warn)),
        lq.place(77, 88, align: center + horizon, callout-badge(3, fill: colors.ink)),
      )
    },
    (
      (num: 1, color: colors.accent, heading: [Uncontended WAN Floor], body: [At 10 kops/s, leader batching trims baseline RTT from 34.2 to 21.4 ms.]),
      (num: 2, color: colors.warn, heading: [Raft Saturation Knee], body: [Past 42 kops/s, Raft-Sync crosses the 75 ms SLO as stragglers queue.]),
      (num: 3, color: colors.ink, heading: [Bounded Tail Headroom], body: [At 80 kops/s, adaptive hedging holds Paced-Quorum at 63.8 ms (15% margin).]),
    ),
  ),
) <fig:hero>

#callout(title: "Compendium Synthesis: Unifying Formal, Domain & Editorial Craft", tone: "accent")[
  Ten of Volume 4's twelve visuals compile natively inside Typst using pure primitives, `cetz:0.5.3`, `fletcher:0.5.8`, `lilaq:0.7.0`, and `mannot:0.4.0`; only continuous streamplot phase portraits and 3D loss surfaces delegate to exact-width `STIXGeneral` Type 42 PDFs. Across every tier, one token dictionary guarantees seamless typographic and grayscale unity.
]

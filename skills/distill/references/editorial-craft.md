# Distill editorial craft

Distill’s look is only half the medium. What makes articles like *Why Momentum
Really Works*, *How to Use t-SNE Effectively*, *A Visual Exploration of Gaussian
Processes*, *Zoom In*, and *A Gentle Introduction to Graph Neural Networks*
memorable is how prose, layout rhythm, color, and interaction share the work of
explaining.

## Opening moves and narrative arc

Skip academic throat-clearing ("In this article we present a novel framework…").
Strong Distill articles open cleanly above the fold and climb in four stages:

1. **Declarative title + concrete deck + immediate hook:** Name the mental shift
   or practical question in the title, state the payoff in one plain sentence,
   and put an illuminating visual or interactive teaser right at the top—inside
   `<d-title>` or right below `<d-byline>`—so the reader experiences the
   phenomenon within seconds. Anchor the opening paragraph in a tangible mystery,
   an everyday example, or a flawed "cartoon" intuition.
2. **Isolate one variable or building block at a time:** Walk up a conceptual
   ladder (*Gaussian Processes*: 2D scatter → marginalize/condition → swap axes
   → kernels → prior → posterior; *t-SNE*: one misconception per numbered
   lesson). Keep paragraphs brisk (2–4 sentences), using direct first-person
   plural ("we") like a colleague sketching at a whiteboard.
3. **Earn formalism after intuition:** Introduce equations only when the reader
   already wants the exact rule. Break intimidating expressions into annotated
   parts rather than leaving raw notation to parse alone.
4. **Close with nuance, failure modes, and limits:** Dedicate a real section to
   where the method misleads, breaks down, or trades off against alternatives
   (*How Trustworthy Are These Interfaces?* in *Building Blocks*; *Practitioner’s
   Guide* in *CTC*; *Are GNNs "better" than CNNs?* in *Understanding GNNs*).

### Three-tier tangent offloading

Keep the main narrative moving without dumbing it down:
- **`<aside>` (right gutter):** 1–2 sentence contextual remarks, unit/Big-O
  translations, or forward cross-references visible at a glance beside the
  paragraph.
- **`<d-footnote>` (hover popover):** Mathematical edge cases, historical
  context, implementation details, and terminology disclaimers hidden behind a
  tiny superscript until summoned.
- **Shaded optional boxes ("Details for the Interested Reader"):** Longer
  derivations or formal proofs separated cleanly from the core intuition.

## Layout choreography

Avoid monotonous walls of prose or back-to-back full-width widgets. Alternate
widths to match the reader’s cognitive mode:

- **Read (`l-body` / `704px`):** Short prose paragraphs, inline equations,
  compact single-concept figures.
- **Annotate (`aside` / `l-gutter`):** Occasional side notes that clarify a
  sentence without breaking flow.
- **Inspect (`l-body-outset` / `888px`):** Annotated schematics, side-by-side
  comparisons, focused interactive plots.
- **Compare (`l-page` / `1072px`, `l-page-outset`):** Small-multiple parameter
  sweeps, multi-panel galleries, structured comparison tables.
- **Experiment (`l-screen shaded-figure`):** Reserve full-bleed tinted bands for
  major interactive milestones or teaser playgrounds so they feel earned.

## Recurring visual archetypes

Pick the visual form that makes the mechanism obvious:

1. **Direct-labeled schematics:** Place crisp labels directly on curves, nodes,
   and arrows using hairline or dashed leader lines (`stroke-dasharray: 2 2`).
   Where a label crosses a line, give it a white halo (`paint-order: stroke;
   stroke: #fff; stroke-width: 4px;`). Omit detached corner legend boxes.
2. **Small-multiple comparison strips:** Hold layout and axes identical while
   sweeping a single variable across 4–6 panels (as in *How to Use t-SNE
   Effectively* and *Deconvolution and Checkerboard Artifacts*). Readers spot
   phase changes immediately without touching a slider.
3. **Direct-manipulation widgets:** Let readers drag a point on the plot,
   toggle a cell, or scrub a single parameter and watch the structure respond on
   the same frame.
4. **Precomputed frame steppers:** When live simulation is heavy or a curated
   sequence teaches better than open-ended play, step cleanly across precomputed
   states (*Exploring Bayesian Optimization*).
5. **Linked hover-highlighting:** Hovering a word, matrix cell, or equation term
   lights up its exact counterpart in the figure (*Augmented RNNs*, *GNN Intro*,
   *Building Blocks*).
6. **Annotated and spotlight-dimmed equations:** Either align equation factors
   above their `<figcaption>` glosses in a CSS Grid (`.eq-grid`, *CTC* style),
   or dim unchanged context terms to `#aaa` while keeping the active term solid
   black (*Why Momentum Really Works* style).
7. **Inline micro-swatches and claim/argument rows:** Embed tiny colored bars or
   terms directly inside prose and `<figcaption>` (e.g., matching `#ca0020` /
   `#0571b0` in prose and SVG as in *Zoom In*) so colors self-explain in context.

## Color and caption discipline

- **Semantic color linking:** When a concept gets an accent color in a figure,
  carry that exact hex value into the prose term, equation symbol, and caption
  that refer to it.
- **Desaturated controls:** Keep sliders, buttons, and widget containers quiet
  and monochrome (or a single understated accent) so UI chrome never steals
  attention from the data.
- **Two-part captions (`<figcaption>`):** Left-align captions and let them do
  two crisp jobs: (1) state the *interpretive takeaway* ("what to notice"), and
  (2) give a terse one-line interaction cue ("Drag $\beta$ or click the plot to
  move the jump.") when a figure is interactive.

## Interactive UX principles

As Distill’s own meta-study (*Communicating with Interactive Articles*) notes,
interactivity is a tool for lowering cognitive load—not decoration:

- **Static legibility first:** Every interactive widget opens in a curated,
  self-explanatory state. A reader who never clicks still sees the main lesson.
- **1–3 high-leverage knobs + curated presets:** Reveal interesting regimes in
  one click instead of expecting readers to hunt through parameter space.
- **Zero "Apply" latency with persistent DOM:** Update classes, attributes, and
  text on already-mounted SVG and button nodes during drags, hovers, and focus
  rather than rebuilding `innerHTML`, which detaches hovered elements and drops
  keyboard focus.
- **Whisper-quiet affordances:** Signal interactivity with subtle cursor cues,
  dashed handles, or a terse caption sentence—never garish "INTERACTIVE DEMO!"
  banners.
- **Earned complexity:** Introduce single-knob micro-interactives before any
  multi-parameter sandbox.

## Anti-patterns that break the Distill feel

| Anti-pattern | Why it fails | What to do instead |
| :--- | :--- | :--- |
| **Wall-of-controls dashboard** | Many sliders, dropdowns, and KPI cards overwhelm readers before they understand any single knob. | Expose 1–3 knobs + curated presets; introduce concepts one control at a time. |
| **Dark-mode neon SaaS cards** | Dark surfaces, gradients, pill badges, and heavy drop shadows read like a product landing page, not an editorial essay. | Stick to white paper, `#fcfcfc` / `hsl(200, 20%, 97%)` subtle tints, `1px` hairlines, and 1–2 restrained hues. |
| **Unanchored prose & distant charts** | Referring to "Figure 3 below" forces eye ping-pong and wastes the web medium. | Place each figure directly beneath the sentence that frames it and match colors/symbols across both. |
| **Detached legend boxes** | Corner legends force repeated visual lookup between key and lines. | Label curves and regions directly, or embed inline color chips inside the caption. |
| **Bloated chrome & banners** | Sticky toolbars, promotional callouts, and modal onboarding clutter the reading column. | Keep chrome minimal: quiet header, hover footnotes, right-gutter asides, one-line caption cues. |
| **Blank initial state ("Click Run")** | Empty canvases fail skimmers, mobile readers, and printouts. | Initialize every widget in a meaningful state, paired with static small multiples where helpful. |
| **Unannotated math walls** | Long symbol derivations in the main flow recreate the "research debt" Distill exists to remove. | Annotate terms visually (`.eq-grid` or `#aaa`/black dimming) and move long proofs to shaded optional boxes. |
| **Uniform single-column width** | Squeezing multi-panel diagrams into `704px` crushes labels; stretching prose to `1100px` ruins reading comfort. | Keep prose in `l-body` and step visuals out purposefully through `l-body-outset`, `l-page`, and `l-screen`. |

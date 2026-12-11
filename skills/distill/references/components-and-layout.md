# Components and standalone layout

Self-contained Distill-style HTML pages work best in the **light DOM**—no Shadow
DOM, no external `template.v2.js` dependency, and full legibility even in print
or offline `file://` views. A single embedded `<style>` block and a compact
vanilla `<script>` reproduce Distill v2’s structure and hover interactions cleanly.

## Page skeleton

```html
<header class="d-header">...</header>
<d-title>
  <h1>Title</h1>
  <p>One-sentence deck stating the payoff.</p>
  <!-- Optional hero teaser figure here -->
</d-title>
<d-byline>...</d-byline>
<d-article>
  <d-contents><nav class="l-text figcaption"><h3>Contents</h3></nav></d-contents>
  <div><!-- Opening intro paragraphs share row 1 with d-contents --></div>
  ...
</d-article>
<d-appendix>
  <h3>Acknowledgments</h3>
  <p>...</p>
  <d-footnote-list></d-footnote-list>
  <d-citation-list></d-citation-list>
  <h3>Reuse</h3>
  <p>...</p>
  <h3>Citation</h3>
  <pre class="citation short">...</pre>
  <pre class="citation long">...</pre>
</d-appendix>
<footer class="d-footer">...</footer>
```

## Structural components

### Header and footer
- **Header (`.d-header` / `distill-header`):** `hsl(200, 60%, 15%)`,
  `min-height: 60px` (`70px` at `>=1080px`) with balanced vertical padding
  (`padding-block: 10px`) rather than fixed `height` so wrapped nav links on
  narrow mobile widths expand cleanly instead of clipping. Align `.content` to
  `grid-column: page` with `flex-wrap: wrap`, placing your own site, project, or
  author mark on the left (`17px`, weight `200`, `rgba(255,255,255,0.8)`) and up
  to 3–4 short uppercase links on the right (`12px`, weight `300`, `24px`
  spacing). Do not reuse Distill’s journal masthead or claim publication in
  *Distill*.
- **Footer (`.d-footer` / `distill-footer`):** Charcoal `hsl(180, 5%, 15%)`,
  content left-aligned to `grid-column: text` so it lines up with the article body.

### Title (`<d-title>`) and byline (`<d-byline>`)
- `<d-title>` puts `h1` and the subtitle `<p>` in `text`. Wrap deliberate
  multi-line breaks in `<span>` inside `h1` so desktop widths (`>=1024px`) break
  cleanly where intended. An optional teaser figure can sit inside `<d-title>` or
  immediately below `<d-byline>`.
- `<d-byline>` separates from `<d-title>` with a `1px` top hairline and aligns a
  4-column grid (`2-column` on `<768px`) to `text`:
  1–2. `Authors` + `Affiliations` (paired rows, author weight `500`),
  3. `Published`,
  4. `DOI` (for non-journal articles, adapt naturally to `Reading Time`, `Source`,
     or `Version`).

### Left-margin table of contents (`<d-contents>`)
- On `>=1000px`, `<d-contents>` sits in `grid-column: 1 / 4` (`screen-start /
  text-start`), right-aligned against a `1px solid rgba(0,0,0,0.1)` divider. On
  narrower viewports, it flows inline above the opening paragraph with a bottom
  divider.
- **Row-1 pairing rule:** Always wrap the opening paragraphs (before the first
  `<h2>` or wide figure) in a single `<div>` immediately following `<d-contents>`.
  Leaving `<p>` unwrapped stretches row 1 to the full height of `<d-contents>`,
  creating a large blank gap after the first paragraph.
- In the bundled template, an empty `<nav>` inside `<d-contents>` is populated
  automatically from `d-article h2, h3` (skipping `[data-no-toc]`) with a subtle
  scroll-spy highlight. Instead of flattening headings via `textContent`, the
  TOC builder safely clones inline `<sub>`, `<sup>`, `<code>`, `<em>`, and `<i>`
  nodes (stripping attributes and skipping unsafe tags) so math notation such as
  `√d<sub>k</sub>` stays formatted.

### Margin notes (`<aside>`) and figures (`<figure>`, `<d-figure>`)
- Put `<aside>` directly after the `<p>` it annotates so it aligns horizontally
  in the `gutter` column on `>=768px` and flows cleanly inline below the
  paragraph on mobile.
- Use `<figure>` with left-aligned `<figcaption>` for static drawings and
  `<d-figure>` for interactive widgets. The template dispatches `figure:ready`
  once when a figure first approaches the viewport. Listen on the figure
  for `figure:offscreen` and `figure:onscreen` to pause and resume animations
  in your own code. Preserve any pause the reader requested.
- For full-bleed tinted bands, put `class="base-grid shaded-figure"` (or
  `shaded-figure-cool`) on `<d-figure>` or `<section>`, then assign `l-body`,
  `l-body-outset`, or `l-page` to its direct children.

## Interactive reading components

### Hover footnotes (`<d-footnote>` + `<d-footnote-list>`)
- Author footnotes inline at the exact word they qualify:
  ```html
  This holds for stationary noise.<d-footnote>When the mean drifts linearly,
  an EMA lags by <em>&beta; / (1 &minus; &beta;)</em> steps.</d-footnote>
  ```
- The inline script auto-numbers triggers sequentially (`1`, `2`, ...), renders
  superscript triggers in `hsla(206, 90%, 20%, 0.7)`, opens a shared `704px`
  translucent hover card, and clones every footnote into `<d-footnote-list>` in
  `<d-appendix>` with a `[↩]` backlink. Because real mouse clicks fire
  `mouseenter` and `focus` immediately before `click`, `bindPopover` tracks a
  `pinnedByClick` flag: hover/focus opens the card unpinned (`300ms`
  trigger-leave / `500ms` card-leave grace timers), the first click pins it open
  (suppressing `mouseleave`/`blur` auto-hide), and a second click on the same
  trigger, an outside click, or `Escape` dismisses and unpins it. If an article
  has no footnotes, `<d-footnote-list>` stays hidden.

### Numerical citations (`<d-cite>` + `<d-citation-list>`)
- Store bibliographic entries in a single inline JSON block (`<script
  type="application/json" id="d-bibliography">`) keyed by citation ID (`title`,
  `authors`, `venue`, `year`, optional `url`, `doi`, `linkLabel`).
- Cite inline with `<d-cite key="kingma2015adam">` or comma-separated keys
  `<d-cite key="brown1956,holt1957">`.
- Citations number in order of first appearance (`[1, 2]`), show Distill’s hover
  card (bold title, `[PDF|HTML|link]`, authors, venue/year, DOI), and populate
  `<d-citation-list>` in `<d-appendix>` with hanging numbering on `>=768px`.

## Math, code, and controls

### Math (offline-first or optional KaTeX)
- **Self-contained offline articles:** Use semantic HTML math with
  `.equation-mimic` (Georgia italic variables, `<sub>`/`<sup>`, Unicode minus
  `&minus;` and math symbols) and `.eq-grid` for column-aligned annotated
  formulas where each factor sits directly above its own `<figcaption>` gloss.
- **Heavy symbolic math (when online access is acceptable):** Add KaTeX CSS/JS
  (`defer`) and style `span.katex { font-size: 1.18em; color: rgba(0,0,0,0.8); }`
  with left-aligned display equations (`span.katex-display { text-align: left;
  margin: 0.5em 0 0.5em 1em; }`). Never center-align display equations like a
  typeset PDF unless the figure calls for it.

### Code blocks
- Inline code gets a faint neutral pill (`background: rgba(0,0,0,0.04); padding:
  2px 6px; border-radius: 2px;`).
- Multi-line code blocks sit inside `<pre><code>` with a quiet left rule
  (`border-left: 2px solid rgba(0,0,0,0.1); padding-left: 24px; overflow-x:
  auto;`) and optional Prism-compatible `.token.*` span classes (`comment`,
  `keyword`, `string`, `number`, `function`, `operator`, `punctuation`)—no
  runtime syntax-highlighter bundle required.

### Editorial controls (`.d-slider` and preset buttons)
- Style native `<input type="range" class="d-slider">` with a `3px`
  `rgba(0,0,0,0.2)` track and a `13px` circular thumb (`hsl(24, 100%, 50%)` or a
  quiet monochrome `#222` when color belongs to data). Native range inputs handle
  keyboard and touch accessibility automatically.
- Keep preset chips and toggle buttons small, flat, and muted (`1px solid
  rgba(0,0,0,0.15)`, neutral background, subtle active outline) so they sit
  quietly beside the figure rather than dominating it.
- **Persistent DOM during hover and focus:** Mount interactive SVG elements
  (bars, matrix cells, clickable tokens) and control buttons once on load—or
  only when structural state such as a preset changes—and mutate classes,
  attributes, or readout text in place on hover, focus, or selection. Wiping
  `innerHTML` on hover/click detaches elements under the pointer and drops
  keyboard focus back to `<body>`.

## Appendix and print rules
- Inside `<d-appendix>`, keep `<h3>` headings concise (`Acknowledgments`,
  `Footnotes`, `References`, `Reuse`, `Citation`). At `>=1000px` they align in
  the left margin beside their content; below `1000px` they stack cleanly above
  the text column.
- End with a short attribution line (`<pre class="citation short">`) and a BibTeX
  entry (`<pre class="citation long">`) in `rgba(0,0,0,0.6)` on
  `rgba(0,0,0,0.02)` with a `1px` hairline border.
- Include `@media print` hiding header, footer, interactive control bars, and
  hover popovers while keeping footnotes, references, and static/default figure
  states intact.

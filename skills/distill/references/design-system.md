# Distill design system

These tokens and layout rules reproduce Distill’s canonical Template v2 design
system (used across Distill’s 2018–2021 articles). Template v1 (the homepage and
2016–2017 articles) used Georgia serif prose and float layouts; avoid mixing v1
serif floats with the v2 CSS Grid.

## The 14-track CSS Grid

Every top-level band (`distill-header` / `.d-header`, `d-title`, `d-byline`,
`d-article`, `d-appendix`, `d-footnote-list`, `d-citation-list`,
`distill-footer` / `.d-footer`, and `.base-grid`) shares the same grid tracks so
prose, headings, left-margin TOC, right-margin asides, and wider figures align
vertically down the whole page.

### Breakpoints and tracks

| Breakpoint | Tracks | Column gap | Named regions |
| :--- | :--- | :--- | :--- |
| `< 768px` (mobile) | `[screen-start] 8px [page-start kicker-start text-start gutter-start middle-start] repeat(8, 1fr) [text-end page-end gutter-end kicker-end middle-end] 8px [screen-end]` | `8px` | All content tracks collapse to `calc(100% - 32px)` |
| `768–999px` (tablet) | `[screen-start] 1fr [page-start kicker-start middle-start text-start] repeat(8, 45px) [kicker-end text-end gutter-start] 45px [middle-end] 45px [page-end gutter-end] 1fr [screen-end]` | `16px` | Asymmetric: right `gutter` opens (`106px`); no left `kicker` yet |
| `1000–1179px` (small desktop) | `[screen-start] 1fr [page-start kicker-start] 50px [middle-start] 50px [text-start kicker-end] repeat(8, 50px) [text-end gutter-start] 50px [middle-end] 50px [page-end gutter-end] 1fr [screen-end]` | `16px` | Symmetric 2–8–2: left `kicker` (`116px`) and right `gutter` (`116px`) |
| `>= 1180px` (desktop) | `[screen-start] 1fr [page-start kicker-start] 60px [middle-start] 60px [text-start kicker-end] repeat(8, 60px) [text-end gutter-start] 60px [middle-end] 60px [page-end gutter-end] 1fr [screen-end]` | `32px` | Full symmetric 2–8–2 editorial scale |

### Computed widths by layout class

| Class / element | Grid column | `< 768px` (at 390px) | `768–999px` | `1000–1179px` | `>= 1180px` |
| :--- | :--- | ---: | ---: | ---: | ---: |
| `d-article > *`, `.l-body`, `.l-text` | `text` | `358px` | `472px` | `512px` | `704px` |
| `.l-body-outset`, `.l-middle` | `middle` | `358px` | `533px` | `644px` | `888px` |
| `.l-page` | `page` | `358px` | `594px` | `776px` | `1072px` |
| `.l-page-outset` | `page` (`screen` capped `1200px` at `>=1280px`) | `358px` | `594px` | `776px` | `1072px`–`1200px` |
| `.l-screen` | `screen` | `100%` | `100%` | `100%` | `100%` |
| `.l-screen-inset` | `screen` + `16px` inline padding | `358px` | `100% - 32px` | `100% - 32px` | `100% - 32px` |
| `.l-gutter`, `d-article aside` | `gutter` | inline (`358px`) | `106px` | `116px` | `152px` |
| `.kicker`, `d-appendix h3` (`>=1000px`) | `kicker` / `page-start / text-start` | inline (`358px`) | inline (`472px`) | `116px` | `152px` |
| `d-contents` (`>=1000px`) | `1 / 4` (`screen-start / text-start`) | inline | inline | `1fr + 132px` | `1fr + 184px` |

### Grid rules that are easy to break

- **Direct children only:** Layout classes (`.l-body-outset`, `.l-page`,
  `.l-screen`, `.l-gutter`, `aside`) only take effect on direct children of
  `d-article`, `.base-grid`, or `.subgrid`. Wrapping a `.l-page` figure in an
  unstyled `<div>` traps it at `704px`.
- **Place `<aside>` immediately after its anchor paragraph:** Because `<p>` ends
  at `text-end` and `<aside>` starts at `gutter-start` (the same line), CSS Grid
  auto-places them on the same row. Putting `<aside>` before `<p>` pushes `<p>`
  down below the aside.
- **Asymmetric right-bleed:** When a wide diagram benefits from staying flush
  with the left edge of prose while expanding rightward, use
  `grid-column: text-start / page-end` (or `text-start / screen-end`).
- **Full-bleed shaded bands:** Give a `<d-figure>` or `<section>` both
  `.base-grid` (or `.subgrid`) and `.shaded-figure` so its tinted surface spans
  `screen` while its internal figures and captions still snap to `text`,
  `middle`, or `page`.
- **Size SVG `viewBox` and labels for the `1000–1179px` squeeze:** At `1100px`,
  `.l-body` narrows to `512px`, `.l-body-outset` to `644px`, and `.l-page` to
  `776px`, while desktop legibility (`>= 11px`) still applies. Check
  `rendered_px = font_px * container_px / viewBox_width >= 11px` at `1100px`
  (for example, `font-size: 13` in a `760px` `viewBox` inside `.l-body-outset`
  renders at `13 * 644 / 760 ≈ 11.0px`). Prefer responsive CSS-grid multi-panel
  cards (each with a compact `viewBox`) over a single ultra-wide SVG.

## Typography

Template v2 uses the system sans-serif stack throughout—never decorative display
fonts—so diagrams, math, and prose share one clean editorial texture.

- **Sans-serif (prose, headings, UI, captions, TOC):**
  `-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Oxygen, Ubuntu, Cantarell, "Fira Sans", "Droid Sans", "Helvetica Neue", Arial, sans-serif`
- **Monospace (code, BibTeX):**
  `ui-monospace, SFMono-Regular, Consolas, Monaco, "Andale Mono", "Ubuntu Mono", monospace`
- **Math:** KaTeX (`1.18em`, left-aligned display equations with `1em` left
  margin), or offline `.equation-mimic` (`Georgia, "Times New Roman", serif; font-style: italic; font-size: 112%`).

### Type scale and vertical rhythm

| Element | Size (mobile → desktop) | Weight | Line height | Spacing & decoration |
| :--- | :--- | :--- | :--- | :--- |
| `html` | `14px` → `16px` (`>=768px`) | `400` | `1.6em` | `text-size-adjust: 100%` |
| `d-title h1` | `40px` → `50px` (`>=768px`) | `700` | `1.1em` | `margin: 0 0 0.5rem`; `h1 span { display: block }` at `>=1024px` |
| `d-title p` (deck) | `1.2rem` (`16.8px` → `19.2px`) | `300` | `1.55em` | `margin: 0 0 1em` |
| `d-byline` / `h3` | `0.8rem` / `0.6rem` (`9.6px`) | `400` (`500` author) | `1.8em` | Top hairline; `h3` uppercase in `rgba(0,0,0,0.5)` |
| `d-article` prose | `14px` → `16px` → `1.06rem` (`16.96px`, `>=1024px`) | `400` | `1.6em` → `1.7em` (`>=1024px`) | Top hairline; `p` bottom margin `1em` |
| `d-article h2` | `24px` → `36px` (`>=1024px`) | `600` | `1.25em` | `margin: 2rem 0 1.5rem`; `padding-bottom: 1rem`; bottom hairline |
| `d-article h3` | `18px` → `20px` (`>=1024px`) | `700` | `1.4em` | `margin: 2em 0 1em` |
| `d-article h4` | `14px` | `600` | `1.4em` | `text-transform: uppercase` |
| `blockquote` | inherits | `400` italic | `1.7em` | `border-left: 2px solid rgba(0,0,0,0.2); padding-left: 2em` |
| `figcaption` | `12px` → `13px` (`>=1024px`) | `400` (`600` strong) | `1.5em` | `color: rgba(0,0,0,0.6)` |
| `aside` | `12px` | `400` | `1.6em` | `color: rgba(0,0,0,0.6)` |
| `d-appendix` / `h3` | `0.8em` (`12.8px`) / `15px` | `400` / `500` | `1.7em` | Top hairline; `margin-top: 60px; padding: 60px 0 48px` |

## Color, ink, and surfaces

Distill avoids saturated chrome and achieves hierarchy through pure black at
calibrated alpha levels on pure `#ffffff` paper.

| Role | Exact value | Usage |
| :--- | :--- | :--- |
| Page canvas | `#ffffff` | Article background (`color-scheme: light`) |
| Header bar | `hsl(200, 60%, 15%)` (`#0f2e3d`) | Top publication bar (`min-height: 60px` → `70px` at `>=1080px`) |
| Footer bar | `hsl(180, 5%, 15%)` (`#242828`) | Bottom footer (`text`-aligned content) |
| Strong ink | `rgba(0, 0, 0, 1.0)` | `d-title h1`, `figcaption strong`, active math terms |
| Body ink | `rgba(0, 0, 0, 0.8)` | Prose, headings, byline links, math, TOC links |
| Appendix heading ink | `rgba(0, 0, 0, 0.65)` | `d-appendix h3` |
| Secondary ink | `rgba(0, 0, 0, 0.6)` | `figcaption`, `aside`, `blockquote`, inline code, plot axes |
| Muted ink | `rgba(0, 0, 0, 0.5)` | `d-byline h3`, `.kicker`, `d-appendix` body |
| Faint ink | `rgba(0, 0, 0, 0.3)` | Footnote `[↩]` backlinks |
| Standard hairline | `1px solid rgba(0, 0, 0, 0.1)` | Section dividers, `h2` underline, hover cards, shaded bands |
| Stronger rule | `rgba(0, 0, 0, 0.2)` | `blockquote` border (`2px`), table header/bottom, slider track |
| In-article link | `color: inherit; border-bottom: 1px solid rgba(0, 0, 0, 0.4)` | Darkens to `0.8` on hover; keeps text calm |
| Footnote / cite accent | `hsla(206, 90%, 20%, 0.7)` | Inline footnote superscripts, `[1]` citations, figure refs |
| Slider accent | `hsl(24, 100%, 50%)` (`#ff6600`) | Active range track fill & thumb (`13px` circle) |
| Hover card surface | `rgba(250, 250, 250, 0.95)` + `blur(2px)` + `0 0 7px rgba(0,0,0,0.1)` | Floating footnote & citation popovers (`704px` max width) |
| Shaded figure band | `hsl(0, 0%, 97%)` or cool `hsl(200, 20%, 97%)` | Full-bleed interactive bands with `1px` top/bottom hairlines |
| Plot canvas | `rgb(252, 252, 252)` with `1px solid rgba(0,0,0,0.1)` | Subtle paper frame around interactive charts |
| Research callout | `hsla(206, 90%, 20%, 0.03)` + `3px solid hsla(206, 50%, 20%, 0.8)` left | Cool slate note / open-problem callout |
| Warm note callout | `hsl(54, 78%, 96%)` + `1px solid hsl(54, 33%, 67%)` left | Subtle parchment aside or thread note |

### Figure accent palettes observed across Distill

Keep 80–90% of every diagram neutral (`#000`, `#333`, `#666`, `#979797`, `#f7f7f7`)
and choose 1–2 accents suited to the data:
- **Diverging semantic pair:** crimson `#ca0020` vs. cobalt `#0571b0` (*Zoom In*)
  or vermilion `#d95f02` vs. cobalt `#0571b0`.
- **Single-hue focus + tints:** purple `#8359b2` + `#e0cef5` (*Augmented RNNs*)
  or warm amber `#f5a623` (*Feature Visualization*).
- **Soft categorical fills with crisp black outlines:** `#afdde9`, `#ffeeaa`,
  `#e9afaf`, `#dde9af`, `#ffb380` (*Understanding Convolutions on Graphs*).

## Upstream `template.v2.js` bugs fixed in our template

The bundled [article template](../resources/article-template.html) fixes eight
quirks found in live `distill.pub/template.v2.js`:
1. `.l-screen-inset` uses `padding-inline: 16px` instead of repeating `padding-left`.
2. `figcaption b, figcaption strong` drops the stray trailing comma that broke bold captions.
3. `d-appendix h3` stays in `text` below `1000px` instead of collapsing to a `45px` column.
4. `@media print` hides both `distill-header`/`.d-header` and `distill-footer`/`.d-footer`.
5. `.l-middle` aliases `middle`, and `.l-page-outset` expands cleanly up to `1200px` on wide displays.
6. The shared hover popover positions from `getBoundingClientRect()`, clamps to the viewport, and resets `font-style: normal` so italic paragraphs do not skew popover text.
7. Citation/BibTeX `<pre>` ink uses `rgba(0,0,0,0.6)` (~5.7:1 WCAG AA) instead of low-contrast `#969696`.
8. Sliders use styled native `<input type="range">` instead of custom JS key handlers (avoiding the inverted `PageDown` bug).

# SVG, Charts, and Canvas

Hand-coded SVGs break most often because models guess coordinates without
measuring text bounds. Follow these rules so diagrams render cleanly on the
first pass and pass `scripts/check_html.py`.

## Inline SVG diagrams

- **Always set an explicit `viewBox` and `width="100%"`:** keep the coordinate
  grid simple (for example `viewBox="0 0 880 320"`). Avoid scaling text below
  an effective `12px` at desktop (`1280px`).
- **Keep diagrams small:** cap at 5–8 nodes (max ~10). Split larger systems
  into an overview diagram plus focused detail figures.
- **Give boxes generous room:** leave at least `40` units between adjacent
  boxes, and keep edge labels at least `10` units away from lines and box
  borders.
- **Wrap labels manually:** break labels around `16–20` characters using
  `<tspan x="..." dy="1.25em">` instead of overflowing boxes.
- **Route edges orthogonally:** prefer horizontal and vertical segments
  (`M x y H x2 V y2`) over diagonal crossings.
- **Keep arrowheads crisp without line protrusion:** define one shared
  `<marker>` in `<defs>` with `refX` equal to the arrow tip (for a `0,0 8,4 0,8`
  polygon, use `markerWidth="8" markerHeight="8" refX="8" refY="4"` and end
  the `<path>` cleanly at the target box edge — never past it).
- **Explicit fill on every `<text>`:** always set `fill` (e.g. `var(--ink)` or
  `var(--muted)`) so text never inherits unintended colors. Add a light halo
  (`paint-order: stroke; stroke: var(--surface); stroke-width: 3px`) if a label
  must sit near a gridline.

## Charts and data graphics

- **2–10 numbers:** draw a clean inline SVG bar, slope, or lollipop chart (or a
  semantic HTML/CSS bar strip inside a table). Zero external libraries, exact
  typography and token match, instant load, crisp print output.
- **Sparklines:** set `vector-effect="non-scaling-stroke"` on strokes and keep
  axes labeled with exact units and denominators.
- **Mermaid (opt-in only):** do not load Mermaid from a CDN by default. Only
  use Mermaid when the user asks for it or supplies Mermaid source, and verify
  zero error nodes in headless Chrome.
- **Complex multi-series charts:** prefer declarative specs or simple inline
  SVG/Canvas over fragile hand-rolled D3 layouts.

## Canvas DPR safety

Never mutate a canvas's pixel dimensions by multiplying its current attribute
repeatedly on redraw or click (which causes exponential `2×` growth on Retina
displays). Always read the CSS layout box first:

```js
function sizeCanvas(canvas) {
  const dpr = Math.min(window.devicePixelRatio || 1, 2);
  const rect = canvas.getBoundingClientRect();
  canvas.width = Math.max(1, Math.round(rect.width * dpr));
  canvas.height = Math.max(1, Math.round(rect.height * dpr));
  const ctx = canvas.getContext("2d");
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  return ctx;
}
```

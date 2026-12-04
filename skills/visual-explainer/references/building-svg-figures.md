# Building an SVG figure

Use these techniques when they solve a drawing problem. The measurements,
colours, and shapes describe particular examples. Choose values that fit
your subject, the surrounding design, and the size people will read.

## Layout

- Working at the intended display width makes it easier to judge type and
  spacing. A document column might be 640 to 720 CSS pixels wide.
- Shared baselines and regular spacing help readers compare rows. Try a
  pitch of 36 to 48 units for single-line labels at that width.
- When position means a quantity, define the scale once (`x = x0 + value * k`)
  and compute every mark from it. A short script can do this for many marks.

## One possible file structure

```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 260" width="640" height="260"
     role="img" aria-label="What is drawn, for a reader who cannot see it.">
<title>The claim</title>
<style>svg text{font:15px system-ui,sans-serif;fill:#1b1d21} svg .s{font-size:13px;fill:#626976} ...</style>
<defs><!-- arrowheads, repeated symbols --></defs>
<rect width="640" height="260" fill="#fff"/>
<g><!-- guides and grid --></g>
<g><!-- connectors --></g>
<g><!-- shapes, then labels, then emphasis --></g>
</svg>
```

- `viewBox` plus `width` and `height` gives the file a natural size and lets
  it scale down.
- A background can preserve contrast when the surrounding page changes.
  Transparency can help a figure blend into a known surface.
- Later elements paint on top. For example, drawing connectors before
  labels can keep the words readable.
- Classes help repeated styles stay consistent. A class rule can override
  a presentation attribute. Inline styles can resolve a local conflict.
- A group such as `<g transform="translate(x y)">` lets a lane, row, or
  series use local coordinates.

## Text

Font metrics vary. In one 15px example, ordinary characters averaged
about 7.5 units and bold ones about 8.2. Allow for padding and check the
actual render. Wrapping a long label across lines can preserve legibility.

By default `y` sets the baseline. An offset of about 0.4 times the font size
below the midpoint can approximate vertical centering. The right adjustment
depends on the typeface and glyphs. `text-anchor="middle"` centers text on
a point. An `end` anchor and `font-variant-numeric:tabular-nums` can help
readers compare numbers in a column.

Where text crosses a line, moving it or adding a halo in the background
color can separate them. On white, one example is
`paint-order:stroke;stroke:#fff;stroke-width:6px`.

## Lines, arrows, and shapes

- Give readers a way to follow a connection from end to end. In a crowded
  grid, a right-angle bend (`M115 97V222H386`) can clear a label. Elsewhere
  a direct line may be easier to trace.
- A marker can reuse an arrowhead. Check its fill against the line color.
  Separate markers can help when a renderer lacks inherited stroke support.
- The example below scales with stroke width. On a two-unit line the marker
  spans 14 units. Its `refX` puts the line end inside the head so the cap
  stays hidden. The tip extends about four units past that end. A short
  final segment can disappear under the head, especially near a fork.

  ```svg
  <marker id="m" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 1.3 10 5 0 8.7z" fill="#8d95a1"/></marker>
  ```

- Readers look for meaning in a change of shape, stroke, or colour. Use
  that expectation to show which things belong together and what differs.
  For example, a tinted fill and darker outline can keep a group visible
  without competing with its labels.

## Joins and separation

A shared edge or a visible gap helps distinguish connected and separate
parts. An outline on a band can double a border where the two meet. Inspect
the join closely if it reads ambiguously. The checker supports `--zoom 3`.

To link two spans smoothly, a cubic such as `M x0 y0 C x0 ym, x1 ym, x1 y1`
can leave and arrive vertically. A shallow curve can flatten into a wedge.
A continuous highlight can make a path easier to follow across levels.
Changing fill can preserve position when a selection changes.

## Reuse

- Draw a repeated icon once as a `<symbol>` and place it with
  `<use href="#id" x y width height>`.
- A style rule reaches inside a `<use>` copy only when its whole selector
  matches inside the symbol. Put a class on a group inside the symbol
  (`.ic rect{...}`); `svg .ic rect{...}` will not apply. To tint one copy, set
  a custom property on the `<use>` and read it in the rule with a fallback:
  `fill:var(--box,#f4f5f7)`.

## Portability

If a file needs to travel alone, external fonts, images, or scripts can break
when the reader opens it. System fonts and embedded resources are options.
For inline SVG, document-wide IDs and styles can collide across figures.
Unique IDs and selectors scoped to the figure help isolate them.

Check legibility at the intended size. Reflow, a different composition,
zoom, or a scrollable detail view can help when the available width is tight.

## What the examples make easy to see

| Why it works | Example |
| --- | --- |
| Labels at the branch let readers follow a cache hit or a miss. | [Request path](../examples/how-parts-connect/request-path.svg) |
| Showing who receives each message answers who sees the password. | [Sign-in sequence](../examples/what-happens-in-order/sequence-oauth.svg) |
| Scaling each step to its duration reveals where most of the wait occurs. | [Request timing](../examples/where-time-goes/trace-waterfall.svg) |
| A shared time scale shows how small repeated costs add up. | [Two traces](../examples/where-time-goes/trace-comparison.svg) |
| Marking a few values makes the consequences of the formula tangible. | [Probability curve](../examples/how-values-spread/curve-marked-points.svg) |
| Aligning options by requirement lets readers rule out unsuitable choices. | [Feature comparison](../examples/which-option-fits/feature-matrix.svg) |
| Keeping components in place makes the change in traffic easy to spot. | [Routing change](../examples/what-changed/routing-before-after.svg) |
| Showing intermediate states lets readers check capacity throughout a rollout. | [Rolling update](../examples/what-happens-in-order/small-multiples-steps.svg) |
| Pairing symbols with names saves readers from guessing what each represents. | [Labelled icons](../examples/how-parts-connect/icon-sheet.svg) |

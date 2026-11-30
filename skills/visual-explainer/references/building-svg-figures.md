# Building an SVG figure

How to lay out and write a hand-drawn SVG so it reads cleanly and survives
being moved. These are techniques, taken from what worked in the examples.
The numbers are defaults. The user's direction and the project's design
system decide colours and type.

## Plan before you write markup

1. Write the claim. Decide the one thing the drawing will mark.
2. Pick a frame: a width in units that equals CSS pixels at full size (640 to
   720 suits a document column), and margins of about 16.
3. Put the parts on a grid before you place anything: a few column positions
   and a row pitch (36 to 48 units), so edges and baselines line up. The eye
   reads a 3-unit misalignment as a mistake.
4. When position means a quantity, define the scale once (`x = x0 + value * k`)
   and compute every mark from it. Past a dozen marks, generate the markup
   with a short script.

## Structure the file

```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 260" width="640" height="260"
     role="img" aria-label="What is drawn, for a reader who cannot see it.">
<title>The claim</title>
<style>svg text{font:15px system-ui,sans-serif;fill:#1b1d21} svg .s{font-size:13px;fill:#626976} ...</style>
<defs><!-- arrowheads, repeated symbols --></defs>
<rect width="640" height="260" fill="#fff"/>
<g><!-- guides and grid --></g>
<g><!-- connectors --></g>
<g><!-- shapes, then labels, then the one highlight --></g>
</svg>
```

- `viewBox` plus `width` and `height` gives the file a natural size and lets
  it scale down.
- Paint a ground rectangle. A transparent figure turns unreadable on a dark
  page.
- Later elements paint on top, so order the file back to front: guides,
  connectors, shapes, labels, highlight.
- Put what repeats in a few classes (two text sizes, one weight, the semantic
  colours) and keep one-off values as attributes. A class rule beats an
  attribute, so override a class with `style="..."`.
- Give each lane, row, or series its own `<g transform="translate(x y)">` and
  draw inside it in local coordinates.

## Text

SVG neither measures nor wraps text, so text is where figures break.

- Estimate width before drawing a box: about 7.5 units per character at 15px
  and 8.2 when bold. A monospace character is 0.6 of its size, so 8.4 at
  14px. Add 20 of padding, and 10% more because the system font differs
  between machines.
- `y` is the baseline. To centre a label in a box, use the box's middle plus
  about 0.4 of the font size: +6 at 15px, +5 at 13px.
- Choose the anchor on purpose: `text-anchor="middle"` on a box or a point,
  `end` for anything near the right edge or a right-aligned column of numbers.
- Use two sizes and two weights at most. Set numbers in tabular figures
  (`font-variant-numeric:tabular-nums`) so columns line up.
- Keep a label about 8 units clear of any line. Where a label must cross a
  line, give it a halo: `paint-order:stroke;stroke:#fff;stroke-width:6px`.
- Break a long label into two `<text>` lines yourself. Do not shrink it.

## Lines, arrows, and shapes

- One stroke width for structure (2), one neutral grey, round caps and joins.
- Route flows with horizontal and vertical segments (`M115 97V222H386`).
  Keep diagonals for charts and for messages between lanes.
- Define an arrowhead once as a marker. A marker does not take the line's
  colour, so define one per colour.
- Set `refX` so the line ends well inside the head, at 6 of the head's 10
  below. The head narrows to a point, so a line that ends near the tip shows
  its edges and its round cap past it. The tip then lands 4.2 units beyond
  the line's end on a 2-unit line, so end the line 7 to 10 units short of
  its target.
- An arrowhead is `markerWidth` times the stroke width long: 14 units for the
  marker below on a 2-unit line, 8.4 of them over the line. Make the last
  straight run of an arrow at least 23 units, so a head's length of line
  shows behind it. Leave room for it when you place the parts: two boxes an
  arrow joins sit at least 34 apart. Where an arrow forks, put the fork close
  to its source, so each branch keeps its run.

  ```svg
  <marker id="m" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 1.3 10 5 0 8.7z" fill="#8d95a1"/></marker>
  ```

- Dashes mean something: later, optional, or not yet. Do not use them as
  decoration.
- One corner radius (6 to 8) and a small set of sizes. A numbered step is a
  filled circle of radius 11 with a white 13px numeral.
- Pair a tinted fill with a darker stroke of the same hue. Keep structure
  grey and spend the accent on the point.

## Joins and separation

Where two shapes meet is where a figure looks rough. Zoom in to three times
the reading size and look at each join. The check script's `--zoom 3` saves
its screenshot at that size.

- Give every pair of neighbours either a shared edge or a clear gap, never a
  near miss. A constant gap of 4 to 6 units between a box and what leaves it,
  and between siblings, reads as deliberate.
- Fill a connecting shape or outline it, not both. An outlined band doubles
  the border of the box it touches and leaves stray diagonal lines.
- Link two spans with a curved band, not a straight-sided trapezoid: a cubic
  whose ends leave and arrive vertically,
  `M x0 y0 C x0 ym, x1 ym, x1 y1`. Give it about 40 units of height, or the
  curve flattens into a wedge.
- Paint connectors first, so boxes and badges sit on top of them with clean
  edges.
- Carry a highlighted path through every level as one colour in one unbroken
  shape. Mark the chosen item by its fill, at the same size as its peers. An
  item made larger overlaps what is next to it.
- Size a badge to fit inside its container with a few units to spare.

## Reuse

- Draw a repeated icon once as a `<symbol>` and place it with
  `<use href="#id" x y width height>`.
- A style rule reaches inside a `<use>` copy only when its whole selector
  matches inside the symbol. Put a class on a group inside the symbol
  (`.ic rect{...}`); `svg .ic rect{...}` will not apply. To tint one copy, set
  a custom property on the `<use>` and read it in the rule with a fallback:
  `fill:var(--box,#f4f5f7)`.

## Make it stand alone

- No scripts, web fonts, images, or links to other files. Use a system font
  stack.
- Scope rules under `svg` (`svg .s{...}`) so the figure cannot restyle a page
  it is pasted into.
- Ids are global once several figures share a page. Keep them few, and
  identical where they mean the same thing.
- A rule in the page beats an attribute on a figure pasted into it, so a
  page's `svg text{...}` resets the figure's type. Set `style="..."` on what
  must keep its look in a page you do not control.
- Check it both opened alone and at the width of the column it will sit in.
  If text would fall under 12px there, let the figure scroll sideways instead
  of shrinking.

## Where to see each technique

| Technique | Example |
| --- | --- |
| Icons with labelled, routed arrows | [request-path.svg](../examples/how-parts-connect/request-path.svg) |
| Lifelines with numbered steps | [sequence-oauth.svg](../examples/what-happens-in-order/sequence-oauth.svg) |
| A scale, an axis, and bars computed from data | [trace-waterfall.svg](../examples/where-time-goes/trace-waterfall.svg) |
| Fifty marks generated from one scale | [trace-comparison.svg](../examples/where-time-goes/trace-comparison.svg) |
| A curve computed from its formula | [curve-marked-points.svg](../examples/how-values-spread/curve-marked-points.svg) |
| A grid of rows and columns with marks | [feature-matrix.svg](../examples/which-option-fits/feature-matrix.svg) |
| The same layout drawn twice for a change | [routing-before-after.svg](../examples/what-changed/routing-before-after.svg) |
| Small multiples that share one layout | [small-multiples-steps.svg](../examples/what-happens-in-order/small-multiples-steps.svg) |
| Symbols placed with `<use>` | [icon-sheet.svg](../examples/how-parts-connect/icon-sheet.svg) |

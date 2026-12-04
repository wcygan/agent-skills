# Faults that have reached review in drawn figures

These examples come from reviewing earlier figures. The useful question
is whether a reader could miss or misinterpret something important.

## The claim

- A reader sees the topic but misses the answer. Covering the heading can
  reveal where a direct label would help. Sometimes the caption is the
  clearest place to explain the point.
- The claim is stronger than the evidence. A possible deadlock and an
  inevitable deadlock call for different wording.
- Numbers or units disagree across the drawing, caption, or source.

## The words

- Text crowds out the relationship the reader needs to see. Keep labels
  and units. Look for captions or legends that repeat what's already clear.
- A number without its unit.
- A fact stated twice, such as a tick mark with "yes" written under it, or a
  value in a label and again in the box beside it.

## The drawing

- Competing highlights make it hard to tell where to look or what to compare.
- A bar, curve, or time span that is not to scale with the number on it.
  Compute positions from the data.
- A position that the data does not give, drawn as if it were known. Say on
  the figure that it is assumed, or leave it out.
- Shapes that almost touch, or a connector whose outline doubles the border
  of the box it meets. Zoom in on each join.
- Colour as the only carrier of a meaning. Pair it with a label, a position,
  or a shape.
- An arrow whose meaning the reader has to guess. Label it, unless its two
  ends already say what passes.

## The labels

- A label wider than its box. Size the box from the label, not the label
  from the box.
- A label that sits on a line, an arrowhead, or another label. Leave enough
  separation to read it at the intended size.
- A drawing wider than the column it sits in, so its right edge is cut off.
- A reference line that crosses the value labels. Give the values their own
  column.
- An arrowhead that pokes into its target. End the line a few units short.
- An arrowhead with no line behind it, because the arrow's last straight run
  is too short for the head. Forked arrows lose it first: the heads float
  beside the fork's trunk. The check reports it.
- A line that shows past the tip of its arrowhead, because the marker's
  `refX` puts the line's end where the head is narrower than the line. It
  shows at twice size and on a thick line. The check reports it.
- Text that becomes hard to read at the intended width. The checker flags
  text under 12px as a prompt for inspection.

---
name: typography
description: Shape type hierarchy, spacing, tabular numerals, and line breaks so users can scan interfaces, tables, and docs effortlessly. Use by name or through $design.
license: MIT
---
# Where should the eye land, and which values belong together?

Inspect the actual strings in their real setting. A dense API reference, a
pricing comparison table, a log viewer, and an inline error toast place
completely different demands on type. Start with the hardest string to scan
or the easiest pair of numbers to misread.

Set a real slice of content at delivery size. Tune typeface, measure, line
height, and heading spacing together so proximity makes hierarchy obvious
without extra boxes or borders. Use `tabular-nums` for aligned prices,
latencies, counts, and timestamps, and size inline monospace code cleanly so
it does not visually shout over surrounding prose. Keep the original meaning
intact while refining layout.

On a usage or pricing table, a long feature name can wrap onto two lines
while its dollar figure stays aligned to the first line. Test the longest
label beside the widest number and check whether scanning down the column
still pairs every row accurately.

Apply the styles to the real work and inspect the rendered output—including
truncated labels, symbols, fallback fonts, zoom to 200%, and exports. Leave
reusable tokens or classes wherever the pattern repeats.

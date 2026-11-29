---
name: add-example-visual
description: Add, redraw, move, or retire an example figure in the visual-explainer skill's library, or change the library's shared look. Use when asked to add a visual to the examples, fix one, rename a category, or recolour the examples.
---

# Add an example visual

The figures under `skills/visual-explainer/examples/` show an agent what a
good drawn figure looks like. A figure earns a place when a reader who knows a
little programming can state its claim after two seconds with the heading
covered, and when it shows a form the library does not already show well.

## What you write

One SVG file at `examples/<category>/<form>.svg` with three parts:

```svg
<svg xmlns="http://www.w3.org/2000/svg" aria-label="One or two sentences that say what is drawn, for a reader who cannot see it.">
<title>The claim, as a sentence with no full stop</title>
<g class="drawing" data-box="0 0 640 240">
  ...
</g>
</svg>
```

- The claim states the answer in about 12 words. Check it against the
  drawing's own numbers: review has caught a claim that said "most" where the
  drawing showed a tie.
- `data-box` is the rectangle the drawing occupies in its own coordinates, as
  `x y width height`, with about 14 units of margin on each side. Most
  drawings are 400 to 720 wide and 120 to 320 tall.
- Everything goes inside the drawing group. The build stops when it finds
  markup outside it.
- Name the file for the form it shows, such as `trace-waterfall` or
  `feature-matrix`, not for its subject. A reader choosing an example sees
  only the name and the claim.
- Put it in the category whose row in the skill's `SKILL.md` describes the
  picture. When two rows fit, choose the one whose figures look most like
  yours. For a new category, create the directory and add its row to that
  table.

## After any change

```sh
just visuals
just visuals-render skills/visual-explainer/examples/<category>/<form>.svg
uv run --script skills/visual-explainer/scripts/check_figure.py <the file> --shot <a scratch path>.png
just catalog-snapshot
just check
```

`just visuals` writes everything else into each figure from
`tools/visuals/look.svg`: the canvas, the claim as a heading, the style rules
the drawing uses, and the arrowheads and icons it refers to. It also rewrites
each category's list and the gallery page. Look at the screenshot and compare
it with the skill's
[faults that have reached review](../../../skills/visual-explainer/references/drawn-figures.md).
Its [building an SVG figure](../../../skills/visual-explainer/references/building-svg-figures.md)
applies to library figures too. `just check` fails, naming the file, when a
figure, a list, or the gallery page is out of step.

- **Move or rename:** move the file or the directory, update the row in
  `SKILL.md` for a category, then run the steps above.
- **Retire:** delete the file. When it was the last in its category, delete
  the directory and its row in `SKILL.md` too.
- **Change the shared look:** edit `tools/visuals/look.svg`, one rule or
  definition per line, and add any new colour to `PALETTE` in
  `tools/visuals.py`. Run `just visuals-render` with no file to lint every
  figure.

## What the look gives a drawing

Text is 15px. Use these classes and the palette, and nothing else.

| Class | Effect |
| --- | --- |
| `s` | 13px grey: units, axis ticks, quiet labels |
| `b` | semibold: names, the number that matters |
| `m` | monospace, for code |
| `tg` `ta` `tb` | green, amber, blue text |
| `halo` | white outline behind text that crosses a line, on a white ground only |
| `node` | a neutral box |
| `e` | a 2px grey connector; add `g`, `a`, or `bl` for green, amber, blue |

| Role | Line and text | Fill |
| --- | --- | --- |
| Good, fast, chosen | `#17603f` | `#bfe3cf` |
| Slow, lost, the problem | `#8a5a12` | `#f1dfc0` |
| Neutral highlight, actor one | `#1d4f91` | `#d5e3f6` |
| Actor two | `#5b3a8c` | `#e3d9f3` |
| Structure | text `#1b1d21`, quiet `#626976`, lines `#8d95a1` | box `#f4f5f7`, edge `#c9ced6`, grid `#e6e8ec` |

Arrowheads: `marker-end="url(#m)"`, and `#mg`, `#ma`, `#mb` for green, amber,
blue. Icons: `<use href="#i-database" x="100" y="40" width="56" height="56"/>`,
with the ids `i-user i-browser i-phone i-globe i-cloud i-server i-service
i-function i-database i-cache i-queue i-storage i-lock i-key i-clock i-file`.
A definition only this figure needs goes in a `<defs>` inside the drawing,
with an id the look does not use.

This look belongs to the library. The public skill tells its reader that the
examples are not a house style, so do not copy this section into it.

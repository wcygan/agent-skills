# Visualizations for typeset whitepapers

## Decide what the picture shows

Write the caption first, as the one thing a reader should see. Then pick the
form that makes it visible:

| The reader needs to | Draw | With |
| --- | --- | --- |
| Compare a few amounts | Horizontal bars | `bar-chart` |
| Follow a trend or find a crossover | Lines | `line-chart` |
| See when things happen or overlap | Spans on a true date scale | `timeline` |
| Trace what talks to what | Nodes and arrows, 5–8 nodes | `flow` |
| See spread, error, or thousands of points | Box, error-bar, or scatter plot | Lilaq or Python |
| Look up exact values, or compare options on several traits | A table | `booktabs` |

If the figure would hold sentences, it's prose. Cards of text joined by arrows
are the usual case: options with descriptions belong in a table or list, and the
figure should show only what differs. Labels are a few words. Explanation goes in
the caption or body.

Show each fact once. Don't chart numbers that a table beside it already shows,
unless the chart reveals a shape and the table adds values the chart lacks.
Never invent data, dates, or proportions to make a picture. If positions are
illustrative, say so in the caption.

## Use the ready-made parts

They size themselves to the column, keep labels apart, and share the page's type
and color. Hand-placed `place()` and `line()` coordinates drift away from the
data and break when the width changes, so write them only for a form these don't
cover.

[figures.typ](../resources/figures.typ) needs no packages.
[plots.typ](../resources/plots.typ) uses Lilaq and Fletcher, which Typst
downloads on the first compile and caches. If that download fails, use
`figures.typ` or matplotlib and say so.

```typst
#import "resources/figures.typ": bar-chart, timeline
#import "resources/plots.typ": line-chart, flow, step, link

#figure(
  bar-chart(
    (([Baseline], 189.4), ([Quorum pacing], 49.2)),
    highlight: 1, unit: "ms", reference: (100, [100 ms target]),
  ),
  alt: "Quorum pacing cuts p99 latency from 189.4 ms to 49.2 ms, below the 100 ms target.",
  caption: [Quorum pacing meets the 100 ms target ($p_(99)$ at 50k ops/s, $n = 10^6$).],
) <fig-target>

#let day(m, d, y: 2027) = datetime(year: y, month: m, day: d)
#timeline(day(10, 31, y: 2026), day(8, 1), (
  (label: [Today], spans: ((from: day(12, 1, y: 2026), to: day(6, 1), label: [Renewal unclear], tone: "warn"),)),
  (label: [With grace], spans: ((from: day(12, 1, y: 2026), to: day(5, 30), label: [180-day grace], tone: "accent"),)),
), markers: ((date: day(4, 1), label: [Renewal due]),))
```

`line-chart` also takes names for `x` (months, versions), `y-format` for units or
clock times, and `reference` for a deadline or target line. For `line-chart` and `flow`, copy the figures in
[quorum-whitepaper.typ](../examples/quorum-whitepaper.typ). Read data from JSON or
CSV so charts, tables, and prose agree. For any other Lilaq plot, apply
`#show: plot-theme` first. For a two-column paper, a wide figure needs
`placement: top, scope: "parent"`.

## Use Python for heavy statistics

For large samples or statistical plots, export SVG at the exact column width with
[figure_style.py](../resources/figure_style.py). Never shrink a larger canvas to
fit. Use `fig.savefig(path)` without `bbox_inches="tight"`, which changes the
width, and prefer `layout="constrained"`. Keep the generator script beside the
`.typ` source.

```python
tokens = load_tokens("resources/tokens.json")
apply_style(tokens)
fig, ax = plt.subplots(figsize=figure_size(tokens, span="single", height_in=2.8), layout="constrained")
```

## Look at each figure on its own

A page overview hides figure defects. Run the checker with `--figures-dir` and
open every close-up. Fix anything that fails these:

- The caption's claim is the first thing you notice. If not, change the emphasis
  or the form. One accent marks the subject; the rest stay quiet.
- No label touches a line, a mark, or another label. Every arrow starts and ends
  on something.
- Bars start at zero, time is to scale, and panels being compared share an axis.
- Units, sample size, and period are in the figure or caption, with variance
  where it could change the conclusion.
- It still works in grayscale. Dash, weight, position, or a label backs up color.
- `alt` states what the figure shows, for readers who can't see it.

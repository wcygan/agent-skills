# Visualizations for Typeset Whitepapers

The most common visual defect in technical PDFs is a chart rendered in another
universe—wrong font, oversized 12-inch canvas shrunk to 50% width, harsh
primary colors, and tiny unreadable tick labels. Every figure in this skill
reads [tokens.json](../resources/tokens.json) and renders at **1:1 target print
width** (`6.1in` single-column, `3.35in` two-column, `7.0in` full-span).

## Choose the simplest tier that fits

| Tier | Tool | Best for | Offline? |
| --- | --- | --- | --- |
| **1. Native plots** | `@preview/lilaq` (or pure Typst `curve`/bars) | Line, scatter, bar, error bars, boxplots, heatmaps (<5k pts) from JSON/CSV | Pure Typst: yes; Lilaq: once cached |
| **2. Native diagrams** | `@preview/fletcher`, `@preview/cetz`, or pure Typst `grid`/`curve` | State machines, request flows, DAGs, memory/layer schematics with Typst math | Pure Typst: yes; packages: once cached |
| **3. External vector** | Python (`matplotlib` + [figure_style.py](../resources/figure_style.py)), D2, Graphviz → SVG/PDF | 10k+ point stats, KDE/violin/facet plots, or auto-laid-out large graphs | Yes (local scripts) |
| **4. Micro-visuals** | `#micro-bar`, `#metric-strip`, booktabs tables in [tokens.typ](../resources/tokens.typ) | 3–10 numbers, side-by-side comparisons, KPI rows | Yes (zero deps) |

---

## Tier 1: Native Typst data plots (`@preview/lilaq`)

Pin exact package versions (`@preview/lilaq:0.7.0`) and feed the same JSON/CSV
used in your tables so charts inherit document fonts, math (`$p_{99}$`), and
token colors automatically:

```typst
#import "@preview/lilaq:0.7.0" as lq
#import "resources/tokens.typ": colors, series-colors

#let rows = json("sample-data.json").benchmarks
#let xs = rows.map(r => r.load_kops)
#let p99-base = rows.map(r => r.baseline_p99_ms)
#let p99-new = rows.map(r => r.paced_p99_ms)

#figure(
  lq.diagram(
    width: 11.5cm,
    height: 5.2cm,
    xlabel: [Offered load (k ops/s)],
    ylabel: [Commit latency (ms)],
    lq.plot(xs, p99-base, label: [Baseline $p_(99)$], color: series-colors.at(1), stroke: (dash: "dashed")),
    lq.plot(xs, p99-new, label: [Paced $p_(99)$], color: series-colors.at(0)),
  ),
  caption: [Paced replication cuts $p_(99)$ latency by 58% at 40k ops/s ($n = 10^6$ ops per point).],
) <fig-latency>
```

When working strictly offline without cached `@preview` packages, build crisp
vector bar/line plots directly with Typst's native `place`, `line`, `rect`, and
`curve` primitives—see [quorum-whitepaper.typ](../examples/quorum-whitepaper.typ)
for a complete working example.

---

## Tier 2: Native Typst diagrams (`@preview/fletcher` and `@preview/cetz`)

Use **Fletcher** for node-and-edge architecture flows, protocols, and state
machines (avoids manual edge coordinate math), and **CeTZ** for geometric
schematics or custom layouts:

```typst
#import "@preview/fletcher:0.5.8" as fletcher: diagram, node, edge
#import "resources/tokens.typ": colors, strokes

#diagram(
  node-stroke: strokes.diagram + colors.ink,
  edge-stroke: strokes.diagram + colors.ink,
  spacing: (22mm, 12mm),
  node((0, 0), [Client], fill: colors.surface, corner-radius: 3pt),
  node((1, 0), [*Leader*\ Pacer], fill: colors.accent-soft, stroke: strokes.diagram + colors.accent, corner-radius: 3pt),
  node((2, -0.5), [Replica A\ (Fast)], corner-radius: 3pt),
  node((2, 0.5), [Replica B\ (Jittered)], corner-radius: 3pt),
  edge((0, 0), (1, 0), [write], "->"),
  edge((1, 0), (2, -0.5), [sync], "->"),
  edge((1, 0), (2, 0.5), [async], "-->"),
)
```

Keep one visual grammar across every diagram in a paper:
- **Solid arrow (`->`)** = synchronous / blocking call.
- **Dashed arrow (`-->`)** = asynchronous / queued event or background path.
- **Accent fill** = the system component under study; **neutral surface** = external actors.
- Cap each diagram at 5–8 nodes; split larger architectures into overview + detail.

---

## Tier 3: External vector figures (Python / D2 / Graphviz)

For heavy statistical plots or large auto-laid-out graphs, generate **SVG or
PDF** at exact column width using [figure_style.py](../resources/figure_style.py):

```python
import json
import matplotlib.pyplot as plt
from figure_style import apply_style, figure_size, load_tokens

tokens = load_tokens("resources/tokens.json")
apply_style(tokens)
data = json.loads(open("sample-data.json").read())["benchmarks"]

fig, ax = plt.subplots(figsize=figure_size(tokens, span="single", height_in=2.3))
xs = [r["load_kops"] for r in data]
ax.plot(xs, [r["baseline_p99_ms"] for r in data], ls="--", color=tokens["series"][1], label="Baseline p99")
ax.plot(xs, [r["paced_p99_ms"] for r in data], color=tokens["series"][0], label="Paced p99")
ax.set_xlabel("Offered load (k ops/s)")
ax.set_ylabel("Commit latency (ms)")
fig.savefig("figures/latency.svg", bbox_inches="tight")
```

Include in Typst at 1:1 width (`#image("figures/latency.svg", width: 100%)`).
Keep the generator script (`figures/build.py`) next to the `.typ` source so
every figure is reproducible rather than an orphaned screenshot.

For **D2** or **Graphviz** (`dot -Tsvg`), pass the same hex colors from
`tokens.json`, set `fontname` to match the document, and inspect the resulting
SVG inside the compiled page PNG to confirm labels are legible at print size.

---

## Four-point visualization quality gate

Check every figure on the rendered page PNG before finishing:

1. **Direct labels over legends** whenever there are ≤5 series—place series
   names beside the right end of lines or directly on bars.
2. **Honest scales & variance:** start bar axes at zero; align Y-axes across
   side-by-side panels; show percentiles (`p50`/`p95`/`p99`) or error bars
   rather than hiding tail latency behind averages.
3. **Self-contained captions:** state the takeaway, units, window/sample size
   (`n = ...`), and source so a scanning reader understands the figure without
   hunting through prose.
4. **Grayscale resilience:** differentiate series by dash pattern, marker shape,
   or luminance—not hue alone—so printed or colorblind views stay unambiguous.

// Line charts (Lilaq) and flow diagrams (Fletcher), styled from tokens.json.
// The first compile downloads both packages; later compiles work offline.
// With no network or cache, use the package-free figures.typ instead.

#import "@preview/lilaq:0.7.0" as lq
#import "@preview/fletcher:0.5.8" as fletcher
#import "tokens.typ": colors, strokes, series-colors, raw-tokens
#import "figures.typ": label-size, tick-size

// Lilaq styling for any custom plot: `#show: plot-theme` before `lq.diagram(...)`.
#let plot-theme(body) = {
  show: lq.set-diagram(xaxis: (mirror: false, subticks: none), yaxis: (mirror: false, subticks: none, stroke: none))
  show: lq.set-spine(stroke: strokes.axis + colors.muted)
  show: lq.set-grid(stroke: strokes.grid + colors.rule)
  show: lq.cond-set(lq.grid.with(kind: "x"), stroke: none)
  show: lq.set-tick(inset: 0pt, outset: 3pt, stroke: strokes.axis + colors.muted)
  show lq.selector(lq.tick-label): set text(size: tick-size, fill: colors.muted)
  set text(size: label-size, number-width: "tabular", hyphenate: false)
  set par(justify: false, first-line-indent: 0pt)
  body
}

// Lines labelled at their right-hand end; labels move apart instead of colliding.
//   x: numbers, or names such as ("Jun", "Jul") for evenly spaced categories
//   series: ((label: [Baseline], y: (28, 46, 75)), (label: [Paced], y: (13, 18, 25)))
//   emphasis: index of the line the caption talks about; it is solid and heaviest
//   y-label sits above the axis, where it reads without turning the page
//   y-format: how to print a y value, such as m => [#m min]
//   y-step: gap between y ticks; set 60 for clock times counted in minutes
//   reference: (330, [Deadline]) draws one labelled horizontal threshold
// Other arguments go to `lq.diagram`, including extra plots such as error bars.
#let line-chart(
  x,
  series,
  emphasis: 0,
  x-label: none,
  y-label: none,
  height: 150pt,
  ylim: auto,
  y-format: auto,
  y-step: auto,
  reference: none,
  label-width: auto,
  ..extra,
) = layout(avail => context {
  let names = if type(x.first()) in (int, float) { none } else { x }
  let x = if names == none { x } else { range(names.len()) }
  assert(series.all(s => s.y.len() == x.len()), message: "every line-chart series needs one y per x")
  let color(i) = series-colors.at(calc.rem(i, series-colors.len()))
  let name(i) = if i == -1 { text(size: label-size, fill: colors.warn, reference.at(1)) } else { text(size: label-size, fill: color(i), weight: if i == emphasis { "bold" } else { "regular" }, series.at(i).label) }
  let ends = series.enumerate().map(((i, s)) => (i, s.y.last()))
  if reference != none { ends.push((-1, reference.at(0))) }
  let label-w = if label-width != auto { label-width } else {
    calc.max(..ends.map(((i, _)) => measure(name(i)).width)) + 12pt
  }
  let peak = calc.max(..series.map(s => calc.max(..s.y)), ..if reference != none { (reference.at(0),) })
  let low = calc.min(..series.map(s => calc.min(..s.y)))
  let limits = if ylim != auto { ylim } else { (calc.min(0, low * 1.08), peak * 1.08) }
  // Tick labels are measured so long ones (05:00, $1,200) don't run off the page.
  let show-y = if y-format != auto { y-format } else { v => str(v) }
  // About four gridlines at round steps; more is noise.
  let raw-step = (limits.at(1) - limits.at(0)) / 4
  let unit = calc.pow(10.0, calc.floor(calc.log(raw-step)))
  let step = if y-step != auto { y-step } else { unit * (1, 2, 2.5, 5, 10).find(m => m * unit >= raw-step * 0.85) }
  let y-ticks = range(calc.ceil(limits.at(0) / step), calc.floor(limits.at(1) / step) + 1).map(k => {
    let v = calc.round(k * step, digits: 6)
    if calc.fract(v) == 0 { int(v) } else { v }
  })
  let tick-w = calc.max(..y-ticks.map(v => measure(text(size: tick-size, show-y(v))).width))
  let plot-w = avail.width - label-w - tick-w - 16pt

  // Push end labels at least one line apart, working up from the lowest.
  let min-gap = (label-size * 1.25) / height * (limits.at(1) - limits.at(0))
  let spots = ()
  for (i, y) in ends.sorted(key: p => p.at(1)) {
    spots.push((i, if spots.len() == 0 { y } else { calc.max(y, spots.last().at(1) + min-gap) }))
  }

  let dashes = ("dashed", "dotted", "dash-dotted", "densely-dashed")
  show: plot-theme
  set align(left)
  if y-label != none { block(below: 7pt, text(weight: "semibold", y-label)) }
  lq.diagram(
    width: plot-w,
    height: height,
    xlim: (calc.min(..x), calc.max(..x)),
    ylim: limits,
    margin: 0%,
    xlabel: x-label,
    xaxis: (ticks: if names != none { x.zip(names) } else if x.len() <= 8 { x } else { auto }),
    yaxis: (ticks: y-ticks.map(v => (v, show-y(v)))),
    ..if reference != none {
      (lq.hlines(reference.at(0), stroke: (paint: colors.warn, thickness: strokes.diagram, dash: "dashed")),)
    },
    ..range(series.len()).map(i => lq.plot(
      x, series.at(i).y,
      color: color(i),
      mark: if x.len() > 12 { none } else if i == emphasis { "o" } else { "s" },
      mark-size: if i == emphasis { 4.5pt } else { 3.5pt },
      stroke: (
        thickness: strokes.series * if i == emphasis { 1.3 } else { 0.85 },
        dash: if i == emphasis { none } else { dashes.at(calc.rem(if i > emphasis { i - 1 } else { i }, 4)) },
      ),
      clip: false,
    )),
    ..extra,
    ..spots.map(((i, y)) => lq.place(calc.max(..x), y, align: left + horizon, pad(left: 9pt, name(i)))),
  )
})

// Nodes and connected edges. Fletcher attaches each arrow to its nodes, so moving
// a node moves its arrows.
//   flow(step((0, 0), [Client]), step((1, 0), [Leader], focus: true), link((0, 0), (1, 0), [write]))
#let step(pos, title, note: none, focus: false, ..args) = fletcher.node(
  pos,
  {
    set par(justify: false, leading: 0.45em)
    text(size: label-size + 0.6pt, weight: "semibold", fill: if focus { colors.accent } else { colors.ink }, title)
    if note != none {
      linebreak()
      text(size: tick-size, fill: colors.muted, note)
    }
  },
  fill: if focus { colors.accent-soft } else { colors.paper },
  stroke: strokes.diagram + if focus { colors.accent } else { colors.muted },
  ..args,
)

// `background: true` means asynchronous or optional; keep that one meaning throughout.
#let link(from, to, ..label, background: false, focus: false) = {
  let paint = if focus { colors.accent } else if background { colors.muted } else { colors.ink }
  fletcher.edge(
    from, to, "-|>",
    ..label.pos().map(l => text(size: tick-size, fill: colors.muted, l)),
    stroke: (paint: paint, thickness: strokes.diagram, dash: if background { "dashed" } else { none }),
    ..label.named(),
  )
}

#let flow(..items, spacing: (22mm, 9mm)) = {
  set text(hyphenate: false)
  fletcher.diagram(
    spacing: spacing,
    node-corner-radius: 2.5pt,
    node-inset: 8pt,
    node-outset: 2pt,
    label-sep: 3pt,
    ..items,
  )
}

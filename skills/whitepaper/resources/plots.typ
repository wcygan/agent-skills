// Tier 2 plotting & diagram helpers styled from tokens.json:
//   - Lilaq 0.7.0   (scientific 2D plots, bands, Pareto, small multiples, ECDF, rliable, stacked area)
//   - Fletcher 0.5.8 (node-and-arrow flow diagrams)
//   - CeTZ 0.5.3     (space-time protocol sequence diagrams)
// First compile downloads these three pinned packages; later compiles work offline.
// For offline zero-package charts, use figures.typ and figures-extended.typ instead.

#import "@preview/lilaq:0.7.0" as lq
#import "@preview/fletcher:0.5.8" as fletcher
#import "@preview/cetz:0.5.3" as cetz
#import "tokens.typ": colors, strokes, series-colors, raw-tokens
#import "figures.typ": label-size, tick-size, nice-bounds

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

// Bidirectional label collision relaxation in data-space (or log10 space).
#let _relax-data-y(entries, min-gap, lo, hi) = {
  if entries.len() == 0 { return () }
  let sorted = entries.sorted(key: p => p.at(1))
  let ys = sorted.map(p => float(p.at(1)))
  for i in range(1, ys.len()) {
    if ys.at(i) < ys.at(i - 1) + min-gap { ys.at(i) = ys.at(i - 1) + min-gap }
  }
  if ys.last() > hi {
    ys.at(ys.len() - 1) = hi
    for k in range(ys.len() - 1) {
      let i = ys.len() - 2 - k
      if ys.at(i) > ys.at(i + 1) - min-gap { ys.at(i) = ys.at(i + 1) - min-gap }
    }
  }
  if ys.first() < lo {
    let shift = lo - ys.first()
    ys = ys.map(y => calc.min(hi, y + shift))
  }
  sorted.enumerate().map(((i, p)) => (p.at(0), ys.at(i)))
}

// 1. LINE CHART (with optional nested 50% / 95% ribbons, log scales & bidirectional label clamp)
// Backward-compatible with `line-chart(x, ((label: ..., y: (...)), ...))`.
// Each series dict may optionally provide `low`/`high` (outer band) and `inner-low`/`inner-high`
// (nested inner band), or `outer-low`/`outer-high` + `median`.
#let line-chart(
  x,
  series,
  emphasis: 0,
  x-label: none,
  y-label: none,
  band-note: none,
  height: 150pt,
  xlim: auto,
  ylim: auto,
  xscale: "linear",
  yscale: "linear",
  y-format: auto,
  y-step: auto,
  reference: none,
  label-width: auto,
  ..extra,
) = layout(avail => context {
  let names = if type(x.first()) in (int, float) { none } else { x }
  let xv = if names == none { x } else { range(names.len()) }
  let get-y(s) = if "y" in s { s.y } else { s.median }
  assert(series.all(s => get-y(s).len() == xv.len()), message: "every line-chart series needs one y per x")

  let color(i) = series-colors.at(calc.rem(i, series-colors.len()))
  let name(i) = if i == -1 {
    text(size: label-size, fill: colors.warn, weight: "semibold", reference.at(1))
  } else {
    text(size: label-size, fill: color(i), weight: if i == emphasis { "bold" } else { "regular" }, series.at(i).label)
  }

  let ends = series.enumerate().map(((i, s)) => (i, float(s.at("label-y", default: get-y(s).last()))))
  if reference != none { ends.push((-1, float(reference.at(0)))) }
  let label-w = if label-width != auto { label-width } else {
    calc.max(..ends.map(((i, _)) => measure(name(i)).width)) + 12pt
  }

  let all-hi = series.map(s => calc.max(
    ..get-y(s),
    ..if "high" in s { s.high } else { () },
    ..if "outer-high" in s { s.outer-high } else { () },
  ))
  let all-lo = series.map(s => calc.min(
    ..get-y(s),
    ..if "low" in s { s.low } else { () },
    ..if "outer-low" in s { s.outer-low } else { () },
  ))
  let peak = calc.max(..all-hi, ..if reference != none { (float(reference.at(0)),) })
  let low = calc.min(..all-lo)
  let is-log-y = yscale == "log"

  let limits = if ylim != auto {
    ylim
  } else if is-log-y {
    (calc.max(0.1, low * 0.8), peak * 1.25)
  } else {
    (calc.min(0, low * 1.08), peak * 1.08)
  }

  let show-y = if y-format != auto { y-format } else { v => str(v) }
  let y-ticks = if is-log-y { auto } else {
    let raw-step = (limits.at(1) - limits.at(0)) / 4
    let unit = calc.pow(10.0, calc.floor(calc.log(raw-step)))
    let step = if y-step != auto { y-step } else { unit * (1, 2, 2.5, 5, 10).find(m => m * unit >= raw-step * 0.85) }
    range(calc.ceil(limits.at(0) / step), calc.floor(limits.at(1) / step) + 1).map(k => {
      let v = calc.round(k * step, digits: 6)
      if calc.fract(v) == 0 { int(v) } else { v }
    })
  }
  let tick-w = if is-log-y {
    measure(text(size: tick-size)[1000]).width
  } else {
    calc.max(..y-ticks.map(v => measure(text(size: tick-size, show-y(v))).width))
  }
  let plot-w = avail.width - label-w - tick-w - 16pt

  let to-vis(v) = if is-log-y { calc.log(calc.max(1e-6, float(v)), base: 10) } else { float(v) }
  let from-vis(v) = if is-log-y { calc.pow(10.0, v) } else { v }
  let v-lo = to-vis(limits.at(0))
  let v-hi = to-vis(limits.at(1))
  let min-gap = (label-size * 1.32) / height * (v-hi - v-lo)
  let pad-edge = (label-size * 0.55) / height * (v-hi - v-lo)
  let spots = _relax-data-y(
    ends.map(((i, y)) => (i, to-vis(y))),
    min-gap, v-lo + pad-edge, v-hi - pad-edge,
  ).map(((i, vy)) => (i, from-vis(vy)))

  let x-lim = if xlim != auto { xlim } else { (calc.min(..xv), calc.max(..xv)) }
  let dashes = ("dashed", "dotted", "dash-dotted", "densely-dashed")
  show: plot-theme
  set align(left)
  if y-label != none or band-note != none {
    grid(
      columns: (1fr, auto),
      align: (left + bottom, right + bottom),
      block(below: 6pt, if y-label != none { text(weight: "semibold", y-label) }),
      block(below: 6pt, if band-note != none { text(size: tick-size, style: "italic", fill: colors.muted, band-note) }),
    )
  }

  lq.diagram(
    width: plot-w,
    height: height,
    xlim: x-lim,
    ylim: limits,
    xscale: xscale,
    yscale: yscale,
    margin: 0%,
    xlabel: x-label,
    xaxis: (ticks: if names != none { xv.zip(names) } else if xv.len() <= 8 { xv } else { auto }),
    yaxis: (ticks: if is-log-y { auto } else { y-ticks.map(v => (v, show-y(v))) }),
    ..if reference != none {
      (lq.hlines(reference.at(0), stroke: (paint: colors.warn, thickness: strokes.diagram, dash: "dashed")),)
    },
    // Optional outer 95% bands
    ..range(series.len()).map(i => {
      let s = series.at(i)
      let lo = if "outer-low" in s { s.outer-low } else if "low" in s { s.low } else { none }
      let hi = if "outer-high" in s { s.outer-high } else if "high" in s { s.high } else { none }
      if lo != none and hi != none {
        lq.fill-between(xv, lo, y2: hi, fill: color(i).transparentize(if i == emphasis { 82% } else { 89% }), stroke: none)
      }
    }).filter(el => el != none),
    // Optional nested inner 50% IQR bands
    ..range(series.len()).map(i => {
      let s = series.at(i)
      if "inner-low" in s and "inner-high" in s {
        lq.fill-between(xv, s.inner-low, y2: s.inner-high, fill: color(i).transparentize(if i == emphasis { 66% } else { 78% }), stroke: none)
      }
    }).filter(el => el != none),
    // Subtle dotted upper cap on emphasized banded series for grayscale clarity
    ..range(series.len()).map(i => {
      let s = series.at(i)
      let hi = if "outer-high" in s { s.outer-high } else if "high" in s { s.high } else { none }
      if hi != none and i == emphasis {
        lq.plot(xv, hi, color: color(i), mark: none, stroke: (thickness: 0.65pt, dash: "dotted"), clip: false)
      }
    }).filter(el => el != none),
    // Central curves
    ..range(series.len()).map(i => lq.plot(
      xv, get-y(series.at(i)),
      color: color(i),
      mark: if xv.len() > 12 { none } else if i == emphasis { "o" } else { "s" },
      mark-size: if i == emphasis { 4.5pt } else { 3.5pt },
      stroke: (
        thickness: strokes.series * if i == emphasis { 1.3 } else { 0.85 },
        dash: if i == emphasis { none } else { dashes.at(calc.rem(if i > emphasis { i - 1 } else { i }, 4)) },
      ),
      clip: false,
    )),
    ..extra,
    ..spots.map(((i, y)) => lq.place(x-lim.at(1), y, align: left + horizon, pad(left: 9pt, name(i)))),
  )
})

// Convenience alias for multi-series banded trend charts with default interval legend note.
#let band-chart(
  x,
  series,
  band-note: [Shaded: 50% / 95% intervals],
  height: 165pt,
  ..rest,
) = line-chart(x, series, band-note: band-note, height: height, ..rest)

// 2. 2D PARETO FRONTIER / TRADEOFF SCATTER (Lilaq 0.7.0)
#let pareto-plot(
  points,
  x-label: none,
  y-label: none,
  xlim: auto,
  ylim: auto,
  xscale: "linear",
  yscale: "linear",
  height: 170pt,
  reference-y: none,
  better-dir: "bl",
  better-note: auto,
) = layout(avail => context {
  let compact = avail.width < 4.2in
  let xs = points.map(p => float(p.x))
  let ys = points.map(p => float(p.y))
  let (xmin, xmax) = (calc.min(..xs), calc.max(..xs))
  let ymin = calc.min(..ys)
  let ymax = calc.max(..ys, ..if reference-y != none { (float(reference-y.at(0)),) })

  let x-span = calc.max(1e-6, xmax - xmin)
  let x-lim = if xlim != auto { xlim } else if xscale == "log" {
    (xmin * 0.8, xmax * 1.25)
  } else {
    (xmin - x-span * 0.10, xmax + x-span * 0.18)
  }

  let y-bounds = nice-bounds(ymax * 1.12, target-ticks: if compact { 3 } else { 4 })
  let y-lim = if ylim != auto { ylim } else if yscale == "log" {
    (calc.max(0.1, ymin * 0.75), ymax * 1.3)
  } else {
    (0, y-bounds.top)
  }

  let frontier = points.filter(p => p.at("frontier", default: false)).sorted(key: p => float(p.x))
  let dominated = points.filter(p => not p.at("frontier", default: false))
  let focused = points.filter(p => p.at("focus", default: false))
  let frontier-rest = frontier.filter(p => not p.at("focus", default: false))

  let dir-map = (
    bl: (arrow: sym.arrow.bl, note: [Lower & left is better]),
    tl: (arrow: sym.arrow.tl, note: [Higher & left is better]),
    tr: (arrow: sym.arrow.tr, note: [Higher & right is better]),
    br: (arrow: sym.arrow.br, note: [Lower & right is better]),
  )
  let d-info = dir-map.at(better-dir, default: dir-map.bl)
  let note-body = if better-note == auto { d-info.note } else { better-note }

  let y-ticks = if yscale == "log" { auto } else {
    y-bounds.ticks.filter(t => float(t) >= float(y-lim.at(0)) - 1e-6 and float(t) <= float(y-lim.at(1)) + 1e-6)
  }
  let tick-w = if yscale == "log" {
    measure(text(size: tick-size)[1000]).width
  } else {
    calc.max(..y-ticks.map(v => measure(text(size: tick-size)[#v]).width))
  }
  let plot-w = avail.width - tick-w - 18pt

  show: plot-theme
  set align(left)
  if y-label != none or note-body != none {
    grid(
      columns: (1fr, auto),
      align: (left + bottom, right + bottom),
      block(below: 6pt, if y-label != none { text(weight: "semibold", y-label) }),
      block(below: 6pt, if note-body != none { text(size: tick-size, style: "italic", fill: colors.muted)[#d-info.arrow #note-body] }),
    )
  }

  let ref-x-anchor = if xscale == "log" { x-lim.at(1) * 0.96 } else { x-lim.at(1) - (x-lim.at(1) - x-lim.at(0)) * 0.02 }

  lq.diagram(
    width: plot-w,
    height: height,
    xlim: x-lim,
    ylim: y-lim,
    xscale: xscale,
    yscale: yscale,
    margin: 0%,
    xlabel: x-label,
    yaxis: (ticks: if yscale == "log" { auto } else { y-ticks.map(v => (v, [#v])) }),
    ..if reference-y != none {
      (
        lq.hlines(reference-y.at(0), stroke: (paint: colors.warn, thickness: strokes.diagram, dash: "dashed")),
        lq.place(
          ref-x-anchor, reference-y.at(0), align: right + bottom,
          pad(bottom: 3pt, box(fill: colors.paper.transparentize(15%), inset: (x: 2pt, y: 0.5pt), text(size: tick-size, fill: colors.warn, weight: "semibold", reference-y.at(1)))),
        ),
      )
    },
    ..if frontier.len() >= 2 {
      (lq.plot(frontier.map(p => float(p.x)), frontier.map(p => float(p.y)), color: colors.accent.lighten(15%), mark: none, stroke: (thickness: 1.05pt, dash: "dashed"), clip: false),)
    },
    ..if dominated.len() > 0 {
      (lq.plot(dominated.map(p => float(p.x)), dominated.map(p => float(p.y)), color: colors.muted, stroke: none, mark: "s", mark-size: 4.3pt, clip: false),)
    },
    ..if frontier-rest.len() > 0 {
      (lq.plot(frontier-rest.map(p => float(p.x)), frontier-rest.map(p => float(p.y)), color: colors.ink, stroke: none, mark: "o", mark-size: 4.5pt, clip: false),)
    },
    ..if focused.len() > 0 {
      (lq.plot(focused.map(p => float(p.x)), focused.map(p => float(p.y)), color: colors.accent, stroke: none, mark: "o", mark-size: 6.2pt, clip: false),)
    },
    ..points.map(p => {
      let is-focus = p.at("focus", default: false)
      let scale-f = if compact { 0.85 } else { 1.0 }
      let dx = p.at("dx", default: 6) * scale-f * 1pt
      let dy = p.at("dy", default: 0) * scale-f * 1pt
      let h-align = if dx < 0pt { right } else if dx == 0pt { center } else { left }
      let v-align = if dy < 0pt { top } else if dy > 0pt { bottom } else { horizon }
      lq.place(
        float(p.x), float(p.y), align: h-align + v-align,
        pad(
          left: calc.max(0pt, dx), right: calc.max(0pt, -dx),
          bottom: calc.max(0pt, dy), top: calc.max(0pt, -dy),
          box(
            fill: colors.paper.transparentize(18%), inset: (x: 1.5pt, y: 0.5pt),
            text(
              size: if compact { tick-size - 0.3pt } else { tick-size },
              weight: if is-focus { "bold" } else { "regular" },
              fill: if is-focus { colors.accent } else if p.at("frontier", default: false) { colors.ink } else { colors.muted },
              p.label,
            ),
          ),
        ),
      )
    }),
  )
})

// 3. SMALL MULTIPLES WITH GHOST REFERENCE CURVES (Lilaq 0.7.0 + #show: lq.layout)
#let small-multiples(
  x,
  panels,
  columns: 2,
  x-label: none,
  y-label: none,
  ghost-note: [Muted curves: peer series],
  ylim: auto,
  panel-height: 92pt,
  reference: none,
  y-format: auto,
) = layout(avail => context {
  let n-rows = int(calc.ceil(float(panels.len()) / float(columns)))
  let all-y = panels.map(p => calc.max(..p.y))
  let peak = calc.max(..all-y, ..if reference != none { (float(reference.at(0)),) })
  let bounds = nice-bounds(peak * 1.1, target-ticks: 3)
  let limits = if ylim != auto { ylim } else { (0, bounds.top) }
  let show-y = if y-format != auto { y-format } else { v => str(v) }
  let y-ticks = bounds.ticks.filter(t => float(t) >= float(limits.at(0)) - 1e-6 and float(t) <= float(limits.at(1)) + 1e-6)
  let tick-w = calc.max(..y-ticks.map(v => measure(text(size: tick-size, show-y(v))).width))

  let col-gutter = 14pt
  let row-gutter = 14pt
  let panel-w = (avail.width - tick-w - 14pt - (columns - 1) * col-gutter) / float(columns)
  let x-lim = (calc.min(..x), calc.max(..x))
  let ghost-col = colors.rule.lighten(18%)

  show: plot-theme
  show: lq.layout
  set align(left)

  if y-label != none or ghost-note != none {
    grid(
      columns: (1fr, auto),
      align: (left + bottom, right + bottom),
      block(below: 7pt, if y-label != none { text(weight: "semibold", y-label) }),
      block(below: 7pt, if ghost-note != none { text(size: tick-size, style: "italic", fill: colors.muted, ghost-note) }),
    )
  }

  grid(
    columns: (auto,) * columns,
    column-gutter: col-gutter,
    row-gutter: row-gutter,
    ..panels.enumerate().map(((idx, panel)) => {
      let is-left = calc.rem(idx, columns) == 0
      let is-bottom = calc.quo(idx, columns) == n-rows - 1
      let tag = panel.at("tag", default: "(" + str.from-unicode(97 + idx) + ")")
      let y-last = float(panel.y.last())
      let y-span = float(limits.at(1)) - float(limits.at(0))
      let near-ref-above = reference != none and y-last <= float(reference.at(0)) and (float(reference.at(0)) - y-last) < y-span * 0.18
      let peers-above = panels.enumerate().filter(((j, p)) => j != idx and float(p.y.last()) > y-last).len()
      let peers-below = panels.enumerate().filter(((j, p)) => j != idx and float(p.y.last()) < y-last).len()
      let place-below = near-ref-above or (peers-above > peers-below and y-last > float(limits.at(0)) + y-span * 0.22)

      lq.diagram(
        width: panel-w,
        height: panel-height,
        xlim: x-lim,
        ylim: limits,
        margin: 0%,
        title: align(left, text(size: label-size)[*#tag* #panel.title]),
        xlabel: if is-bottom and x-label != none { x-label } else { none },
        xaxis: (ticks: if is-bottom { x } else { x.map(v => (v, [])) }),
        yaxis: (ticks: if is-left { y-ticks.map(v => (v, show-y(v))) } else { y-ticks.map(v => (v, [])) }),
        ..if reference != none {
          (lq.hlines(reference.at(0), stroke: (paint: colors.warn, thickness: 0.7pt, dash: "dashed")),)
        },
        ..panels.enumerate().filter(((j, _)) => j != idx).map(((_, peer)) => lq.plot(
          x, peer.y, color: ghost-col, mark: none, stroke: (thickness: 0.9pt), clip: false,
        )),
        lq.plot(x, panel.y, color: colors.accent, mark: "o", mark-size: 3.4pt, stroke: (thickness: 1.65pt), clip: false),
        lq.place(
          x.last(), panel.y.last(),
          align: if place-below { right + top } else { right + bottom },
          pad(
            top: if place-below { 5pt } else { 0pt },
            bottom: if place-below { 0pt } else { 5pt },
            box(fill: colors.paper, inset: (x: 2pt, y: 0.8pt), radius: 1pt, text(size: tick-size - 0.2pt, weight: "bold", fill: colors.accent)[#panel.y.last()]),
          ),
        ),
      )
    }),
  )
})

// 4. EMPIRICAL CDF COMPARISON WITH KOLMOGOROV-SMIRNOV D_KS ANNOTATION (Lilaq 0.7.0)
#let ecdf-ks-chart(
  x-focus,
  cdf-focus,
  x-base,
  cdf-base,
  focus-label: [Paced-Quorum],
  base-label: [Raft-Sync],
  ks-x: 44.0,
  ks-y-lo: 0.43,
  ks-y-hi: 0.89,
  ks-val: "0.46",
  slo-ms: 75.0,
  x-label: [Commit Latency $x$ (ms)],
  xlim: (10, 145),
  height: 165pt,
) = layout(avail => context {
  let tick-w = measure(text(size: tick-size)[1.00]).width
  let plot-w = avail.width - tick-w - 18pt

  show: plot-theme
  set align(left)
  grid(
    columns: (1fr, auto),
    align: (left + bottom, right + bottom),
    block(below: 6pt, text(weight: "semibold")[Empirical Cumulative Probability $F(x)$]),
    block(below: 6pt, text(size: tick-size, style: "italic", fill: colors.muted)[Higher & left = faster tail]),
  )

  lq.diagram(
    width: plot-w,
    height: height,
    xlim: xlim,
    ylim: (0, 1.04),
    margin: 0%,
    xlabel: x-label,
    yaxis: (ticks: ((0, [0.00]), (0.25, [0.25]), (0.5, [0.50]), (0.75, [0.75]), (1.0, [1.00]))),
    ..if slo-ms != none {
      (
        lq.vlines(slo-ms, stroke: (paint: colors.warn, thickness: strokes.diagram, dash: "dashed")),
        lq.place(slo-ms + 2.0, 0.14, align: left + horizon, box(fill: colors.paper, inset: (x: 2pt, y: 0.6pt), text(size: tick-size, weight: "semibold", fill: colors.warn)[#int(calc.round(slo-ms)) ms SLO])),
      )
    },
    lq.plot(x-base, cdf-base, color: series-colors.at(1), mark: none, stroke: (thickness: 1.35pt, dash: "dashed"), clip: false),
    lq.plot(x-focus, cdf-focus, color: colors.accent, mark: none, stroke: (thickness: 1.85pt), clip: false),
    lq.plot((ks-x, ks-x), (ks-y-lo, ks-y-hi), color: colors.ink, mark: "o", mark-size: 3.4pt, stroke: (thickness: 1.25pt), clip: false),
    lq.place(
      ks-x + 2.8, ks-y-hi - 0.12, align: left + horizon,
      box(fill: colors.paper, stroke: 0.55pt + colors.rule, radius: 1.5pt, inset: (x: 4.5pt, y: 2.5pt), text(size: tick-size, fill: colors.ink)[$D_("KS") = #ks-val$ ($p < 10^(-4)$)]),
    ),
    lq.place(xlim.at(0) + (ks-x - xlim.at(0)) * 0.56, 0.72, align: right + horizon, box(fill: colors.paper, inset: (x: 2pt, y: 0.5pt), text(size: tick-size, weight: "bold", fill: colors.accent, focus-label))),
    lq.place(xlim.at(0) + (xlim.at(1) - xlim.at(0)) * 0.64, 0.79, align: left + top, box(fill: colors.paper, inset: (x: 2pt, y: 0.5pt), text(size: tick-size, fill: series-colors.at(1), base-label))),
  )
})

// 5. RLIABLE-STYLE STRATIFIED BOOTSTRAP INTERVAL PLOT (Lilaq 0.7.0 + #show: lq.layout)
#let rliable-chart(
  algorithms,
  metrics,
  panel-height: 112pt,
) = layout(avail => context {
  let n-alg = algorithms.len()
  let ys = range(n-alg).map(i => n-alg - 1 - i)
  let label-w = calc.max(..algorithms.map(a => measure(text(size: tick-size, weight: "semibold", a)).width)) + 10pt
  let gutter = 12pt
  let n-m = metrics.len()
  let panel-w = (avail.width - label-w - 14pt - (n-m - 1) * gutter) / float(n-m)

  show: plot-theme
  show: lq.layout
  set align(left)

  grid(
    columns: (auto,) * n-m,
    column-gutter: gutter,
    ..metrics.enumerate().map(((mi, m)) => {
      let is-first = mi == 0
      lq.diagram(
        width: panel-w,
        height: panel-height,
        xlim: m.xlim,
        ylim: (-0.65, n-alg - 0.35),
        margin: 0%,
        title: align(left, text(size: label-size, weight: "semibold", fill: colors.ink, m.title)),
        xaxis: (ticks: m.ticks),
        yaxis: (
          ticks: if is-first {
            ys.enumerate().map(((i, y)) => (y, text(weight: if i == 0 { "bold" } else { "regular" }, fill: if i == 0 { colors.accent } else { colors.ink }, algorithms.at(i))))
          } else {
            ys.map(y => (y, []))
          },
        ),
        ..m.intervals.enumerate().map(((i, iv)) => {
          let y = ys.at(i)
          let col = series-colors.at(calc.rem(i, series-colors.len()))
          let (lo, pt, hi) = iv
          (
            lq.plot((lo, hi), (y, y), color: col.transparentize(35%), mark: none, stroke: (thickness: 6.0pt, cap: "butt"), clip: false),
            lq.plot((pt, pt), (y - 0.24, y + 0.24), color: colors.ink, mark: none, stroke: (thickness: 1.5pt), clip: false),
          )
        }).flatten(),
      )
    }),
  )
})

// 6. STACKED AREA COMPOSITION CHART WITH IN-BAND LABELS (Lilaq 0.7.0)
//   layers: array of `(label: ..., y: (...), fill: color, ink: color, lx: num, ly: num, bold: bool)`
#let stacked-area(
  x,
  layers,
  x-label: none,
  y-label: none,
  xlim: auto,
  ylim: (0, 100),
  x-ticks: auto,
  y-ticks: (0, 25, 50, 75, 100),
  y-format: v => [#v%],
  height: 158pt,
) = layout(avail => context {
  let n = x.len()
  let tick-w = calc.max(..y-ticks.map(v => measure(text(size: tick-size, y-format(v))).width))
  let plot-w = avail.width - tick-w - 16pt
  let x-lim = if xlim != auto { xlim } else { (calc.min(..x), calc.max(..x)) }

  let cum = ()
  let prev = (0.0,) * n
  for layer in layers {
    let nxt = range(n).map(i => prev.at(i) + float(layer.y.at(i)))
    cum.push((low: prev, high: nxt, layer: layer))
    prev = nxt
  }

  show: plot-theme
  set align(left)
  if y-label != none { block(below: 6pt, text(weight: "semibold", y-label)) }

  lq.diagram(
    width: plot-w,
    height: height,
    xlim: x-lim,
    ylim: ylim,
    margin: 0%,
    xlabel: x-label,
    xaxis: (ticks: x-ticks),
    yaxis: (ticks: y-ticks.map(v => (v, y-format(v)))),
    ..cum.map(band => lq.fill-between(
      x, band.low, y2: band.high,
      fill: band.layer.fill,
      stroke: (paint: colors.paper, thickness: 0.75pt),
    )),
    ..cum.filter(b => "lx" in b.layer and "ly" in b.layer).map(band => lq.place(
      band.layer.lx, band.layer.ly, align: center + horizon,
      text(
        size: label-size - 0.3pt,
        weight: if band.layer.at("bold", default: false) { "bold" } else { "regular" },
        fill: band.layer.at("ink", default: colors.paper),
        band.layer.label,
      ),
    )),
  )
})

// 7. PROTOCOL SPACE-TIME SEQUENCE DIAGRAM (CeTZ 0.5.3)
#let sequence-diagram(
  actors,
  events,
  stalls: (),
  brackets: (),
  row-step: 0.62,
) = layout(avail => {
  set text(size: label-size, hyphenate: false)
  set par(justify: false, first-line-indent: 0pt)
  let n = actors.len()
  let has-left-bracket = brackets.any(b => b.actor == 0 and b.at("dx", default: -1.18) < 0)
  let total-units = (n - 1) * 3.2 + 2.2 + (if has-left-bracket { 1.35 } else { 0.0 })
  let u = avail.width / total-units

  align(center, cetz.canvas(length: u, {
    import cetz.draw: *

    let xs = range(n).map(i => i * 3.2)
    let y-top = 0.0
    let y-start = -0.32
    let y-bot = y-start - (events.len() + 1) * row-step - 0.35

    for s in stalls {
      let ax = xs.at(s.actor)
      let y1 = y-start - (s.from + 0.5) * row-step
      let y2 = y-start - (s.to + 0.5) * row-step
      rect((ax - 0.72, y1), (ax + 0.72, y2), fill: colors.warn-soft, stroke: (paint: colors.warn, thickness: 0.6pt, dash: "dashed"), radius: 0.08)
    }

    for (i, a) in actors.enumerate() {
      let ax = xs.at(i)
      let focus = a.at("focus", default: false)
      line((ax, y-top - 0.42), (ax, y-bot), stroke: (paint: colors.rule, thickness: 0.65pt, dash: "densely-dotted"))
      rect(
        (ax - 1.02, y-top - 0.42), (ax + 1.02, y-top + 0.38),
        fill: if focus { colors.accent-soft } else { colors.surface },
        stroke: strokes.diagram + if focus { colors.accent } else { colors.muted },
        radius: 0.08,
      )
      content((ax, y-top - 0.02), align(center, {
        text(size: label-size, weight: "semibold", fill: if focus { colors.accent } else { colors.ink }, a.name)
        if "note" in a {
          linebreak()
          text(size: tick-size - 0.4pt, fill: colors.muted, a.note)
        }
      }))
    }

    for (idx, ev) in events.enumerate() {
      let y = y-start - (idx + 1) * row-step
      if ev.kind == "msg" {
        let (x1, x2) = (xs.at(ev.from), xs.at(ev.to))
        let tone = ev.at("tone", default: "normal")
        let paint = if tone == "accent" { colors.accent } else if tone == "warn" { colors.warn } else { colors.ink }
        let y-end = y - ev.at("skew", default: 0.14)
        line(
          (x1, y), (x2, y-end),
          stroke: (paint: paint, thickness: if tone == "accent" { 1.15pt } else { 0.8pt }, dash: if ev.at("dashed", default: false) { "dashed" } else { none }),
          mark: (end: "stealth", fill: paint, stroke: paint, scale: 0.55),
        )
        let t = ev.at("label-pos", default: 0.5)
        content(
          (x1 + (x2 - x1) * t, y + (y-end - y) * t + 0.22),
          box(fill: colors.paper, inset: (x: 2.5pt, y: 0.8pt), text(size: tick-size, fill: if tone == "normal" { colors.ink } else { paint }, weight: if tone == "accent" { "semibold" } else { "regular" }, ev.label)),
        )
      } else if ev.kind == "badge" {
        let ax = xs.at(ev.actor)
        let tone = ev.at("tone", default: "accent")
        let bg = if tone == "accent" { colors.accent-soft } else { colors.surface }
        let bd = if tone == "accent" { colors.accent } else { colors.muted }
        content((ax, y), box(fill: bg, stroke: 0.65pt + bd, radius: 2.5pt, inset: (x: 7pt, y: 3.5pt), text(size: tick-size - 0.1pt, weight: "semibold", fill: bd, ev.label)))
      }
    }

    for s in stalls {
      let ax = xs.at(s.actor)
      let y1 = y-start - (s.from + 0.5) * row-step
      let y2 = y-start - (s.to + 0.5) * row-step
      let ly = y1 + (y2 - y1) * s.at("label-t", default: 0.5)
      content((ax, ly), box(fill: colors.warn-soft, inset: (x: 3pt, y: 1.5pt), align(center, text(size: tick-size - 0.3pt, fill: colors.warn, weight: "semibold", s.label))))
    }

    for b in brackets {
      let bx = xs.at(b.actor) + b.at("dx", default: -1.18)
      let y1 = y-start - (b.from + 0.85) * row-step
      let y2 = y-start - (b.to + 0.95) * row-step
      let dir = if b.at("dx", default: -1.18) < 0 { 0.14 } else { -0.14 }
      line((bx + dir, y1), (bx, y1), (bx, y2), (bx + dir, y2), stroke: 0.7pt + colors.accent)
      content((bx - dir * 1.1, (y1 + y2) / 2), anchor: if dir > 0 { "east" } else { "west" }, text(size: tick-size, fill: colors.accent, weight: "semibold", b.label))
    }
  }))
})

// 8. TUFTE-STYLE CALLOUT-ANNOTATED HERO FIGURE (numbered badge + right margin key)
#let callout-badge(num, fill: colors.accent) = box(
  width: 12.5pt,
  height: 12.5pt,
  radius: 50%,
  fill: fill,
  stroke: 1.1pt + colors.paper,
  align(center + horizon, text(size: 7.2pt, weight: "bold", fill: colors.paper, str(num))),
)

// Pairs a plot/visual on the left with numbered editorial margin callouts on the right.
//   left-plot: function `width => content` or static content
//   notes: array of `(num: 1, color: colors.accent, heading: [...], body: [...])`
#let tufte-callout-figure(
  left-plot,
  notes,
  left-ratio: 66%,
  gap: 12pt,
  top-inset: 18pt,
) = layout(avail => {
  set text(size: label-size, number-width: "tabular", hyphenate: false)
  let left-w = avail.width * left-ratio
  let right-w = avail.width - left-w - gap
  let left-body = if type(left-plot) == function { left-plot(left-w) } else { left-plot }

  grid(
    columns: (left-w, right-w),
    column-gutter: gap,
    align: (left + top, left + top),
    left-body,
    block(
      width: 100%,
      stroke: (left: 0.55pt + colors.rule),
      inset: (left: 10pt, top: top-inset, bottom: 4pt),
      {
        set par(justify: false, leading: 0.58em)
        stack(
          spacing: 12pt,
          ..notes.map(n => grid(
            columns: (15pt, 1fr),
            column-gutter: 5pt,
            align: (left + top, left + top),
            callout-badge(n.num, fill: n.at("color", default: colors.accent)),
            {
              text(size: tick-size + 0.3pt, weight: "bold", fill: n.at("color", default: colors.accent), n.heading)
              linebreak()
              v(2pt, weak: true)
              text(size: tick-size - 0.2pt, fill: colors.muted, n.body)
            },
          )),
        )
      },
    ),
  )
})

// 9. FLETCHER NODE-AND-ARROW FLOW DIAGRAMS (100% backward-compatible)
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

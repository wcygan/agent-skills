// Figures drawn from data, so geometry can't drift from the numbers.
// Pure Typst, no packages. Line charts and flow diagrams live in plots.typ.
// Each function returns content for `#figure(..., alt: "...", caption: [...])`.

#import "tokens.typ": colors, strokes, raw-tokens

#let label-size = raw-tokens.typography.figure_label_pt * 1pt
#let tick-size = raw-tokens.typography.figure_tick_pt * 1pt

// Horizontal bars on a zero-based scale. Every bar carries its own value.
//   rows: (([Baseline], 189.4), ([Paced], 49.2)), sorted the way readers should compare
//   highlight: index (or indices) of the bar the caption talks about
//   reference: (value, [label]) draws one threshold line across all bars
#let bar-chart(
  rows,
  highlight: (),
  unit: none,
  max: auto,
  format: v => str(v),
  reference: none,
  bar-height: 13pt,
  gap: 9pt,
) = layout(avail => context {
  set text(size: label-size, number-width: "tabular", hyphenate: false)
  set par(justify: false, first-line-indent: 0pt, leading: 0.5em)
  let picked = if type(highlight) == int { (highlight,) } else { highlight }
  let values = rows.map(r => float(r.at(1)))
  assert(values.all(v => v >= 0), message: "bar-chart needs values of zero or more")
  let show-value(v) = [#format(v)#if unit != none [ #unit]]
  let label-w = calc.min(avail.width * 38%, calc.max(..rows.map(r => measure(r.at(0)).width)) + 1pt)
  let value-w = calc.max(..rows.map(r => measure(strong(show-value(r.at(1)))).width))
  let plot-w = avail.width - label-w - value-w - 16pt
  let top = if max != auto { float(max) } else {
    calc.max(..values, if reference != none { float(reference.at(0)) } else { 0.0 })
  }
  assert(top > 0 and values.all(v => v <= top), message: "bar-chart max must be above every value")
  let x(v) = plot-w * (float(v) / top)
  let head = if reference != none { 15pt } else { 0pt }
  let body-h = rows.len() * bar-height + (rows.len() - 1) * gap
  box(width: avail.width, height: head + body-h + 4pt, {
    let left-edge = label-w + 10pt
    for (i, row) in rows.enumerate() {
      let y = head + i * (bar-height + gap)
      let on = picked.len() == 0 or i in picked
      place(dy: y, box(width: label-w, height: bar-height, align(right + horizon, row.at(0))))
      place(dx: left-edge, dy: y, rect(
        width: x(row.at(1)), height: bar-height, stroke: none,
        fill: if on { colors.accent } else { colors.muted.lighten(45%) },
      ))
    }
    place(dx: left-edge, dy: head - 3pt, line(angle: 90deg, length: body-h + 6pt, stroke: strokes.axis + colors.muted))
    if reference != none {
      let rx = left-edge + x(reference.at(0))
      place(dx: rx, dy: head - 3pt, line(angle: 90deg, length: body-h + 6pt, stroke: (paint: colors.warn, thickness: strokes.diagram, dash: "dashed")))
      let tag = text(fill: colors.warn, size: tick-size, reference.at(1))
      let tag-w = measure(tag).width
      place(dx: calc.min(rx - tag-w / 2, avail.width - tag-w), dy: 0pt, tag)
    }
    for (i, row) in rows.enumerate() {
      let on = picked.len() == 0 or i in picked
      let bar-w = x(row.at(1))
      let body = text(weight: if on { "bold" } else { "regular" }, show-value(row.at(1)))
      let body-w = measure(body).width + 6pt
      // Move a value inside its bar when it would sit on the reference line.
      let hits = reference != none and bar-w < x(reference.at(0)) + 2pt and bar-w + body-w + 4pt > x(reference.at(0))
      let inside = hits and bar-w > body-w
      place(dx: left-edge + if inside { bar-w - body-w } else { bar-w + 2pt }, dy: head + i * (bar-height + gap), box(
        height: bar-height, inset: (x: 3pt), fill: if inside { none } else { colors.paper },
        align(horizon, text(fill: if inside and on { colors.paper } else { colors.ink }, body)),
      ))
    }
  })
})

// Spans on a true calendar scale: equal lengths always mean equal durations.
//   start, end: datetime(...) limits of the axis
//   rows: ((label: [Today], spans: ((from: d1, to: d2, label: [Unclear], tone: "warn"),)),)
//   markers: ((date: d3, label: [Renewal due]),) draws a line through every row
//   ticks: dates to label; auto picks month starts
// A label that doesn't fit its span is an error; shorten it or widen the axis.
#let timeline(start, end, rows, markers: (), ticks: auto, tick-format: "[month repr:short] [day padding:none]", bar-height: 20pt, gap: 12pt) = layout(avail => context {
  set text(size: label-size, hyphenate: false)
  set par(justify: false, first-line-indent: 0pt, leading: 0.5em)
  let total = (end - start).days()
  assert(total > 0, message: "timeline end must be after start")
  let tones = (
    neutral: (colors.surface, colors.rule, colors.ink),
    accent: (colors.accent, colors.accent, colors.paper),
    warn: (colors.warn-soft, colors.warn, colors.warn),
    muted: (colors.paper, colors.rule, colors.muted),
  )
  let label-w = calc.min(avail.width * 30%, calc.max(..rows.map(r => measure(strong(r.label)).width)) + 1pt)
  let left-edge = label-w + 12pt
  let plot-w = avail.width - left-edge
  let x(d) = {
    let days = (d - start).days()
    assert(days >= 0 and days <= total, message: "timeline date is outside start and end: " + d.display())
    left-edge + plot-w * (days / total)
  }
  let head = if markers.len() > 0 { 16pt } else { 0pt }
  let body-h = rows.len() * bar-height + (rows.len() - 1) * gap
  let axis-y = head + body-h + 7pt
  let tick-dates = if ticks != auto { ticks } else {
    let (y, m, out) = (start.year(), start.month(), ())
    let step = calc.max(1, calc.ceil(total / 30.4 / 8))
    let d = datetime(year: y, month: m, day: 1)
    while d <= end {
      if d >= start { out.push(d) }
      m += step
      y += calc.quo(m - 1, 12)
      m = calc.rem(m - 1, 12) + 1
      d = datetime(year: y, month: m, day: 1)
    }
    out
  }
  // Keep edge labels inside the figure instead of centring them past it.
  let centred(at, body) = {
    let w = measure(body).width
    (calc.max(0pt, calc.min(at - w / 2, avail.width - w)), body)
  }
  box(width: avail.width, height: axis-y + 16pt, {
    for (i, row) in rows.enumerate() {
      let y = head + i * (bar-height + gap)
      place(dy: y, box(width: label-w, height: bar-height, align(left + horizon, strong(row.label))))
      for span in row.spans {
        let (fill, edge, ink) = tones.at(span.at("tone", default: "neutral"))
        let w = x(span.to) - x(span.from)
        let body = text(fill: ink, span.label)
        assert(measure(body).width + 6pt <= w, message: "timeline label does not fit its span; shorten it")
        place(dx: x(span.from), dy: y, rect(width: w, height: bar-height, fill: fill, stroke: strokes.axis + edge))
      }
    }
    place(dx: left-edge, dy: axis-y, line(length: plot-w, stroke: strokes.axis + colors.muted))
    for d in tick-dates {
      place(dx: x(d), dy: axis-y, line(angle: 90deg, length: 3pt, stroke: strokes.axis + colors.muted))
      let (dx, body) = centred(x(d), text(size: tick-size, fill: colors.muted, d.display(tick-format)))
      place(dx: dx, dy: axis-y + 6pt, body)
    }
    for m in markers {
      // A light edge keeps the marker visible across dark spans.
      place(dx: x(m.date), dy: head - 4pt, line(angle: 90deg, length: axis-y - head + 4pt, stroke: 2.6pt + colors.paper))
      place(dx: x(m.date), dy: head - 4pt, line(angle: 90deg, length: axis-y - head + 4pt, stroke: (paint: colors.ink, thickness: strokes.diagram, dash: "dashed")))
      let (dx, body) = centred(x(m.date), text(size: tick-size, weight: "semibold", m.label))
      place(dx: dx, dy: 0pt, body)
    }
    // Labels go last, on their span's fill, so a marker never strikes through one.
    for (i, row) in rows.enumerate() {
      for span in row.spans {
        let (fill, _, ink) = tones.at(span.at("tone", default: "neutral"))
        place(dx: x(span.from), dy: head + i * (bar-height + gap), box(
          width: x(span.to) - x(span.from), height: bar-height,
          align(center + horizon, box(fill: fill, inset: (x: 3pt, y: 2pt), text(fill: ink, span.label))),
        ))
      }
    }
  })
})

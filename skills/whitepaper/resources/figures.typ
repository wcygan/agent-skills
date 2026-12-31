// Core data-driven figures in pure Typst (zero external packages, offline-guaranteed).
// Specialized pure-Typst charts live in figures-extended.typ; Lilaq/Fletcher/CeTZ
// plots and diagrams live in plots.typ.
// Each function returns content for `#figure(..., alt: "...", caption: [...])`.

#import "tokens.typ": colors, strokes, raw-tokens, stacked-ramp, sequential-stops, diverging-stops

#let label-size = raw-tokens.typography.figure_label_pt * 1pt
#let tick-size = raw-tokens.typography.figure_tick_pt * 1pt

// Clean 1-decimal tabular formatter preserving trailing ".0".
#let fmt1(v) = {
  let r = calc.round(float(v), digits: 1)
  let s = str(r)
  if "." in s { s } else { s + ".0" }
}

// Decade-based nice axis ceiling and tick generator (scale-independent).
#let nice-bounds(max-val, target-ticks: 4) = {
  let m = float(max-val)
  if m <= 0.0 {
    return (top: 1.0, step: 0.25, ticks: (0, 0.25, 0.5, 0.75, 1))
  }
  let raw-step = m / float(calc.max(1, target-ticks))
  let exp = calc.floor(calc.log(raw-step, base: 10))
  let unit = calc.pow(10.0, exp)
  let mult = (1.0, 2.0, 2.5, 5.0, 10.0).find(k => k * unit >= raw-step * 0.999)
  let step = calc.round(mult * unit, digits: 8)
  let n-steps = int(calc.ceil(m / step - 1e-9))
  let top = calc.round(n-steps * step, digits: 8)
  let ticks = range(0, n-steps + 1).map(i => {
    let v = calc.round(i * step, digits: 8)
    if calc.fract(v) == 0 { int(v) } else { v }
  })
  (top: top, step: step, ticks: ticks)
}

// Relative luminance Y in [0, 1] for automatic WCAG ink contrast.
// Typst's `rgb().components()` returns ratios (0%..100%) whose `float(ch)` is in [0, 1].
#let _rel-luminance(c) = {
  let comps = c.rgb().components()
  let lin(ch) = {
    let v = float(ch)
    if v <= 0.03928 { v / 12.92 } else { calc.pow((v + 0.055) / 1.055, 2.4) }
  }
  0.2126 * lin(comps.at(0)) + 0.7152 * lin(comps.at(1)) + 0.0722 * lin(comps.at(2))
}

// Piecewise-linear color interpolation across a color stop array.
#let _sample-ramp(stops, t) = {
  let clamped = calc.min(1.0, calc.max(0.0, float(t)))
  let n = stops.len() - 1
  if n <= 0 { return stops.at(0) }
  let scaled = clamped * n
  let idx = calc.min(n - 1, int(calc.floor(scaled)))
  let frac = scaled - idx
  color.mix((stops.at(idx), (1.0 - frac) * 100%), (stops.at(idx + 1), frac * 100%))
}

// Bidirectional vertical collision relaxation (keeps labels >= min-gap apart inside [lo, hi]).
#let _relax-y(items, min-gap, lo, hi) = {
  if items.len() == 0 { return () }
  let sorted = items.sorted(key: it => it.y)
  let ys = sorted.map(it => it.y)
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
  sorted.enumerate().map(((i, it)) => it + (y-pos: ys.at(i)))
}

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
      place(dx: x(m.date), dy: head - 4pt, line(angle: 90deg, length: axis-y - head + 4pt, stroke: 2.6pt + colors.paper))
      place(dx: x(m.date), dy: head - 4pt, line(angle: 90deg, length: axis-y - head + 4pt, stroke: (paint: colors.ink, thickness: strokes.diagram, dash: "dashed")))
      let (dx, body) = centred(x(m.date), text(size: tick-size, weight: "semibold", m.label))
      place(dx: dx, dy: 0pt, body)
    }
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

// Horizontal multi-quantile / dumbbell spread plot (2-point or 3-point rows).
// Grayscale-safe: hollow circle (low), rotated diamond (mid), solid dot (high).
#let range-plot(
  rows,
  markers: ([P50], [P99], [P99.9]),
  highlight: (),
  unit: "ms",
  max: auto,
  format: fmt1,
  reference: none,
  row-height: 20pt,
  gap: 7pt,
) = layout(avail => context {
  set text(size: label-size, number-width: "tabular", hyphenate: false)
  set par(justify: false, first-line-indent: 0pt, leading: 0.5em)
  let picked = if type(highlight) == int { (highlight,) } else { highlight }
  let has-mid = rows.first().len() >= 4
  let hi-idx = if has-mid { 3 } else { 2 }
  let show-val(v) = [#format(v)#if unit != none [ #unit]]

  let compact = avail.width < 4.2in
  let highs = rows.map(r => float(r.at(hi-idx)))
  let raw-max = calc.max(..highs, if reference != none { float(reference.at(0)) } else { 0.0 })
  let bounds = if max != auto {
    nice-bounds(float(max), target-ticks: if compact { 3 } else { 5 })
  } else {
    nice-bounds(raw-max * 1.04, target-ticks: if compact { 3 } else { 5 })
  }
  let top = if max != auto { float(max) } else { bounds.top }
  let ticks = bounds.ticks.filter(t => float(t) <= top + 1e-6)

  let label-w = calc.min(avail.width * 34%, calc.max(..rows.map(r => measure(strong(r.at(0))).width)) + 2pt)
  let value-w = calc.max(..rows.map(r => measure(strong(show-val(r.at(hi-idx)))).width)) + 7pt
  let left-edge = label-w + (if compact { 7pt } else { 10pt })
  let plot-w = avail.width - left-edge - value-w - 3pt
  let x(v) = left-edge + plot-w * (float(v) / top)

  let dot-low(c) = circle(radius: 3.0pt, fill: colors.paper, stroke: 1.1pt + c)
  let dot-mid(c) = rotate(45deg, rect(width: 4.5pt, height: 4.5pt, fill: c.lighten(30%), stroke: 0.7pt + c))
  let dot-high(c) = circle(radius: 3.3pt, fill: c, stroke: none)

  let legend-h = 18pt
  let ref-head = if reference != none { 14pt } else { 0pt }
  let top-y = legend-h + ref-head
  let body-h = rows.len() * row-height + (rows.len() - 1) * gap
  let axis-y = top-y + body-h + 6pt

  box(width: avail.width, height: axis-y + 18pt, {
    let leg-items = if has-mid {
      (
        stack(dir: ltr, spacing: 4pt, box(baseline: 18%, dot-low(colors.ink)), text(size: tick-size, fill: colors.muted, markers.at(0))),
        stack(dir: ltr, spacing: 4pt, box(baseline: 15%, dot-mid(colors.ink)), text(size: tick-size, fill: colors.muted, markers.at(1))),
        stack(dir: ltr, spacing: 4pt, box(baseline: 18%, dot-high(colors.ink)), text(size: tick-size, fill: colors.muted, markers.at(2))),
      )
    } else {
      (
        stack(dir: ltr, spacing: 4pt, box(baseline: 18%, dot-low(colors.ink)), text(size: tick-size, fill: colors.muted, markers.at(0))),
        stack(dir: ltr, spacing: 4pt, box(baseline: 18%, dot-high(colors.ink)), text(size: tick-size, fill: colors.muted, markers.at(1))),
      )
    }
    place(dx: left-edge, dy: 0pt, stack(dir: ltr, spacing: if compact { 8pt } else { 12pt }, ..leg-items))

    for (ti, t) in ticks.enumerate() {
      let tx = x(t)
      let is-last = ti == ticks.len() - 1
      place(dx: tx, dy: top-y - 2pt, line(angle: 90deg, length: body-h + 8pt, stroke: strokes.grid + colors.rule))
      let t-txt = text(size: tick-size, fill: colors.muted)[#t#if is-last and unit != none [ #unit]]
      let tw = measure(t-txt).width
      place(dx: calc.max(left-edge - 2pt, calc.min(tx - tw / 2, avail.width - tw)), dy: axis-y + 5pt, t-txt)
    }
    place(dx: left-edge, dy: axis-y, line(length: plot-w, stroke: strokes.axis + colors.muted))

    if reference != none {
      let rx = x(reference.at(0))
      place(dx: rx, dy: top-y - 4pt, line(angle: 90deg, length: body-h + 10pt, stroke: (paint: colors.warn, thickness: strokes.diagram, dash: "dashed")))
      let rtag = text(size: tick-size, weight: "semibold", fill: colors.warn, reference.at(1))
      let rw = measure(rtag).width
      place(dx: calc.max(left-edge, calc.min(rx - rw / 2, avail.width - rw)), dy: legend-h - 1pt, rtag)
    }

    for (i, row) in rows.enumerate() {
      let on = i in picked
      let col = if on { colors.accent } else { colors.muted }
      let y-mid = top-y + i * (row-height + gap) + row-height / 2
      let lbl = row.at(0)
      let v-lo = float(row.at(1))
      let v-hi = float(row.at(hi-idx))

      if on {
        place(dx: 0pt, dy: y-mid - row-height / 2, rect(width: avail.width, height: row-height, fill: colors.accent-soft, stroke: none, radius: 1.5pt))
      }
      place(dx: 2pt, dy: y-mid - row-height / 2, box(width: label-w - 2pt, height: row-height, align(right + horizon, text(weight: if on { "bold" } else { "regular" }, fill: if on { colors.accent } else { colors.ink }, lbl))))
      place(dx: x(v-lo), dy: y-mid, line(length: x(v-hi) - x(v-lo), stroke: (paint: col, thickness: if on { 2.0pt } else { 1.35pt })))
      place(dx: x(v-lo) - 3.0pt, dy: y-mid - 3.0pt, dot-low(col))
      if has-mid {
        let v-md = float(row.at(2))
        place(dx: x(v-md) - 3.1pt, dy: y-mid - 3.1pt, dot-mid(col))
      }
      place(dx: x(v-hi) - 3.3pt, dy: y-mid - 3.3pt, dot-high(col))

      let hi-lbl = text(weight: if on { "bold" } else { "regular" }, fill: if on { colors.accent } else { colors.ink }, show-val(v-hi))
      place(dx: x(v-hi) + 5.5pt, dy: y-mid - row-height / 2, box(height: row-height, align(horizon, box(fill: if on { colors.accent-soft } else { colors.paper }, inset: (x: 2pt, y: 1pt), hi-lbl))))
    }
  })
})

// Stacked horizontal decomposition bar with tokenized `stacked-ramp`, WCAG interior
// ink contrast, wrapping 2-column-safe top legend, and smart interior label hiding.
#let stacked-bar(
  rows,
  segments,
  highlight: (),
  unit: "ms",
  max: auto,
  format: fmt1,
  bar-height: 16pt,
  gap: 9pt,
) = layout(avail => context {
  set text(size: label-size, number-width: "tabular", hyphenate: false)
  set par(justify: false, first-line-indent: 0pt, leading: 0.55em)
  let picked = if type(highlight) == int { (highlight,) } else { highlight }
  let compact = avail.width < 4.2in
  let show-val(v) = [#format(v)#if unit != none [ #unit]]

  let seg-styles = stacked-ramp.map(f => {
    let lum = _rel-luminance(f)
    (
      fill: f,
      text-fill: if lum < 0.34 { colors.paper } else { colors.ink },
      border: if lum > 0.72 { colors.muted } else { f },
    )
  })

  let totals = rows.map(r => r.at(1).sum())
  let raw-max = calc.max(..totals)
  let bounds = if max != auto {
    nice-bounds(float(max), target-ticks: if compact { 3 } else { 5 })
  } else {
    nice-bounds(raw-max * 1.03, target-ticks: if compact { 3 } else { 5 })
  }
  let top = if max != auto { float(max) } else { bounds.top }
  let ticks = bounds.ticks.filter(t => float(t) <= top + 1e-6)

  let label-w = calc.min(avail.width * 31%, calc.max(..rows.map(r => measure(strong(r.at(0))).width)) + 2pt)
  let total-w = calc.max(..totals.map(t => measure(strong(show-val(t))).width)) + 7pt
  let left-edge = label-w + (if compact { 7pt } else { 10pt })
  let plot-w = avail.width - left-edge - total-w - 3pt
  let sx(v) = plot-w * (float(v) / top)

  let legend-block = block(
    width: avail.width - left-edge,
    {
      set par(leading: 0.45em)
      for (k, s) in segments.enumerate() {
        let st = seg-styles.at(calc.rem(k, seg-styles.len()))
        box(
          inset: (right: 9pt, bottom: 3pt),
          stack(
            dir: ltr, spacing: 3.5pt,
            box(baseline: 15%, rect(width: 7.5pt, height: 5.8pt, fill: st.fill, stroke: 0.45pt + st.border)),
            text(size: tick-size, fill: colors.muted, s),
          ),
        )
      }
    },
  )
  let legend-h = measure(legend-block).height + 7pt
  let body-h = rows.len() * bar-height + (rows.len() - 1) * gap
  let axis-y = legend-h + body-h + 6pt

  box(width: avail.width, height: axis-y + 18pt, {
    place(dx: left-edge, dy: 0pt, legend-block)

    for (ti, t) in ticks.enumerate() {
      let tx = left-edge + sx(t)
      let is-last = ti == ticks.len() - 1
      place(dx: tx, dy: legend-h - 2pt, line(angle: 90deg, length: body-h + 8pt, stroke: strokes.grid + colors.rule))
      let t-txt = text(size: tick-size, fill: colors.muted)[#t#if is-last and unit != none [ #unit]]
      let tw = measure(t-txt).width
      place(dx: calc.max(left-edge - 2pt, calc.min(tx - tw / 2, avail.width - tw)), dy: axis-y + 5pt, t-txt)
    }
    place(dx: left-edge, dy: axis-y, line(length: plot-w, stroke: strokes.axis + colors.muted))

    for (i, row) in rows.enumerate() {
      let on = i in picked
      let y = legend-h + i * (bar-height + gap)
      let lbl = row.at(0)
      let vals = row.at(1)
      let tot = vals.sum()

      place(dy: y, box(width: label-w, height: bar-height, align(right + horizon, text(weight: if on { "bold" } else { "regular" }, fill: if on { colors.accent } else { colors.ink }, lbl))))

      let cur-x = left-edge
      for (k, v) in vals.enumerate() {
        let w = sx(v)
        let st = seg-styles.at(calc.rem(k, seg-styles.len()))
        place(dx: cur-x, dy: y, rect(width: w, height: bar-height, fill: st.fill, stroke: 0.45pt + colors.paper))
        let inner = text(size: tick-size - 0.4pt, fill: st.text-fill, weight: "semibold", format(v))
        if measure(inner).width + 5pt <= w {
          place(dx: cur-x, dy: y, box(width: w, height: bar-height, align(center + horizon, inner)))
        }
        cur-x += w
      }

      if on {
        place(dx: left-edge, dy: y, rect(width: sx(tot), height: bar-height, fill: none, stroke: 1.0pt + colors.accent))
      }
      place(dx: left-edge + sx(tot) + 5.5pt, dy: y, box(height: bar-height, align(horizon, text(weight: if on { "bold" } else { "regular" }, fill: if on { colors.accent } else { colors.ink }, show-val(tot)))))
    }
  })
})

// Native `curve` inline sparkline for `#booktabs` tables.
// Pass a shared `ylim: (lo, hi)` across rows so slopes stay comparable in one column.
#let sparkline(
  values,
  ylim: auto,
  width: 48pt,
  height: 13pt,
  stroke-color: colors.accent,
  show-band: true,
  show-dot: true,
) = {
  let vals = values.map(v => float(v))
  assert(vals.len() >= 2, message: "sparkline needs at least two values")
  let vmin = calc.min(..vals)
  let vmax = calc.max(..vals)
  let (lo, hi) = if ylim != auto {
    (float(ylim.at(0)), float(ylim.at(1)))
  } else if vmax == vmin {
    (vmin - 1.0, vmax + 1.0)
  } else {
    (vmin, vmax)
  }
  let span = calc.max(1e-9, hi - lo)
  let pad-x = 2.0pt
  let pad-y = 1.6pt
  let inner-w = width - 2 * pad-x
  let inner-h = height - 2 * pad-y
  let n = vals.len() - 1
  let px(i) = pad-x + inner-w * (float(i) / float(n))
  let py(v) = {
    let frac = calc.min(1.0, calc.max(0.0, (float(v) - lo) / span))
    pad-y + inner-h * (1.0 - frac)
  }
  let pts = range(vals.len()).map(i => (px(i), py(vals.at(i))))
  let segs = (curve.move(pts.first()), ..pts.slice(1).map(p => curve.line(p)))
  let band-top = py(vmax)
  let band-bot = py(vmin)

  box(width: width, height: height, baseline: 18%, {
    if show-band {
      place(dx: pad-x, dy: band-top, rect(
        width: inner-w,
        height: calc.max(1pt, band-bot - band-top),
        fill: stroke-color.transparentize(88%),
        stroke: none,
        radius: 0.8pt,
      ))
    }
    place(curve(
      stroke: (paint: stroke-color, thickness: 0.9pt, join: "round", cap: "round"),
      ..segs,
    ))
    if show-dot {
      let last = pts.last()
      place(dx: last.at(0) - 1.45pt, dy: last.at(1) - 1.45pt, circle(radius: 1.45pt, fill: stroke-color, stroke: none))
    }
  })
}

// Perceptually uniform sequential or diverging heatmap cell for `#booktabs` tables.
#let heat-cell(
  value,
  min-val,
  max-val,
  mode: "sequential",
  format: auto,
) = {
  let v = float(value)
  let lo = float(min-val)
  let hi = float(max-val)
  let t = if hi == lo { 0.5 } else { calc.min(1.0, calc.max(0.0, (v - lo) / (hi - lo))) }
  let stops = if mode == "diverging" { diverging-stops } else { sequential-stops }
  let fill = _sample-ramp(stops, t)
  let lum = _rel-luminance(fill)
  let ink = if lum < 0.34 { colors.paper } else { colors.ink }
  let label = if format != auto {
    format(v)
  } else {
    let r = calc.round(v, digits: 2)
    let s = str(r)
    if "." in s {
      let parts = s.split(".")
      if parts.at(1).len() == 1 { s + "0" } else { s }
    } else {
      s + ".00"
    }
  }
  box(
    fill: fill,
    inset: (x: 4.5pt, y: 2.2pt),
    radius: 1.5pt,
    text(fill: ink, weight: "semibold", number-width: "tabular", label),
  )
}

// Two-column before/after slopegraph with bidirectional collision-free flanking labels.
//   rows: array of `(label: ..., left: num, right: num, highlight: bool)`
#let slopegraph(
  left-title,
  right-title,
  rows,
  highlight: (),
  unit: none,
  format: v => str(calc.round(float(v), digits: 1)),
  height: 155pt,
) = layout(avail => context {
  set text(size: label-size, number-width: "tabular", hyphenate: false)
  set par(justify: false, first-line-indent: 0pt, leading: 0.5em)
  let picked = if type(highlight) == int { (highlight,) } else { highlight }
  let is-hi(i, r) = (i in picked) or r.at("highlight", default: false)
  let fmt-v(v) = [#format(v)#if unit != none [ #unit]]

  let all-vals = rows.map(r => float(r.left)) + rows.map(r => float(r.right))
  let vmin = calc.min(..all-vals)
  let vmax = calc.max(..all-vals)
  let span = calc.max(1e-9, vmax - vmin)

  let head-h = 20pt
  let pad-top = 10pt
  let pad-bot = 10pt
  let plot-h = height - pad-top - pad-bot
  let y-of(v) = head-h + pad-top + plot-h * (1.0 - (float(v) - vmin) / span)

  let left-labels = rows.enumerate().map(((i, r)) => {
    let hi = is-hi(i, r)
    text(weight: if hi { "bold" } else { "regular" }, fill: if hi { colors.accent } else { colors.ink })[#r.label #h(5pt) #fmt-v(r.left)]
  })
  let right-labels = rows.enumerate().map(((i, r)) => {
    let hi = is-hi(i, r)
    let pct = calc.round((float(r.right) - float(r.left)) / calc.max(1e-9, float(r.left)) * 100.0, digits: 0)
    let sign = if pct > 0 { "+" } else if pct < 0 { "−" } else { "" }
    let d-txt = text(size: tick-size, fill: if hi { colors.accent } else if pct > 0 { colors.warn } else { colors.muted })[(#sign#int(calc.abs(pct))%)]
    text(weight: if hi { "bold" } else { "regular" }, fill: if hi { colors.accent } else { colors.ink })[#fmt-v(r.right) #h(4pt) #d-txt]
  })

  let max-lw = calc.min(avail.width * 42%, calc.max(..left-labels.map(l => measure(l).width)) + 4pt)
  let max-rw = calc.min(avail.width * 30%, calc.max(..right-labels.map(l => measure(l).width)) + 4pt)
  let x-left = max-lw + 10pt
  let x-right = avail.width - max-rw - 10pt

  let min-gap = label-size * 1.48
  let left-relaxed = _relax-y(
    rows.enumerate().map(((i, r)) => (idx: i, y: y-of(r.left))),
    min-gap, head-h + 2pt, head-h + height - 2pt,
  )
  let right-relaxed = _relax-y(
    rows.enumerate().map(((i, r)) => (idx: i, y: y-of(r.right))),
    min-gap, head-h + 2pt, head-h + height - 2pt,
  )

  box(width: avail.width, height: head-h + height + 6pt, {
    let lt = text(size: label-size + 0.3pt, weight: "semibold", fill: colors.ink, left-title)
    let rt = text(size: label-size + 0.3pt, weight: "semibold", fill: colors.ink, right-title)
    place(dx: x-left - measure(lt).width / 2, dy: 0pt, lt)
    place(dx: x-right - measure(rt).width / 2, dy: 0pt, rt)

    place(dx: x-left, dy: head-h, line(angle: 90deg, length: height, stroke: strokes.axis + colors.rule))
    place(dx: x-right, dy: head-h, line(angle: 90deg, length: height, stroke: strokes.axis + colors.rule))

    for pass in (false, true) {
      for (i, r) in rows.enumerate() {
        let hi = is-hi(i, r)
        if hi != pass { continue }
        let yl = y-of(r.left)
        let yr = y-of(r.right)
        let regressed = float(r.right) > float(r.left)
        let col = if hi { colors.accent } else if regressed { colors.warn.lighten(15%) } else { colors.muted.lighten(25%) }
        let thk = if hi { 1.65pt } else { 0.85pt }
        place(line(
          start: (x-left, yl), end: (x-right, yr),
          stroke: (paint: col, thickness: thk, dash: if regressed and not hi { "dashed" } else { none }),
        ))
        let rad = if hi { 2.8pt } else { 2.1pt }
        place(dx: x-left - rad, dy: yl - rad, circle(radius: rad, fill: col, stroke: none))
        place(dx: x-right - rad, dy: yr - rad, circle(radius: rad, fill: col, stroke: none))
      }
    }

    for item in left-relaxed {
      let i = item.idx
      if calc.abs(item.y-pos - item.y) > 2pt {
        place(line(start: (x-left - 8pt, item.y-pos), end: (x-left - 2.5pt, item.y), stroke: 0.45pt + colors.rule))
      }
      place(dx: 0pt, dy: item.y-pos - 6pt, box(width: x-left - 9pt, height: 12pt, align(right + horizon, left-labels.at(i))))
    }
    for item in right-relaxed {
      let i = item.idx
      if calc.abs(item.y-pos - item.y) > 2pt {
        place(line(start: (x-right + 2.5pt, item.y), end: (x-right + 8pt, item.y-pos), stroke: 0.45pt + colors.rule))
      }
      place(dx: x-right + 9pt, dy: item.y-pos - 6pt, box(width: avail.width - x-right - 9pt, height: 12pt, align(left + horizon, right-labels.at(i))))
    }
  })
})

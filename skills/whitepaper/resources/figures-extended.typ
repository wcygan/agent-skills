// Specialized pure-Typst publication visualizations (zero external packages, offline-guaranteed).
// Imports shared tokens and core axis/contrast utilities from tokens.typ and figures.typ.
//
// Exports:
//   - lollipop-chart    — Cleveland lollipop / dot plot
//   - tornado-chart     — Diverging signed +/- delta bar chart
//   - waterfall-chart   — Cumulative optimization bridge with dotted step connectors
//   - forest-plot       — Effect sizes + 95% CIs + sample-weighted squares + pooled diamond
//   - bullet-chart      — Stephen Few bullet gauge with qualitative bands & target tick
//   - marimekko-chart   — Variable-width traffic-share x SLA mosaic chart
//   - waffle-chart      — 10x10 unit proportion grid + aligned count ledger
//   - pipeline-schedule — JSON-driven multi-lane execution / DualPipe waterfall with hatched bubbles
//   - calendar-heatmap  — 26-week daily SLA/activity heatmap grid

#import "tokens.typ": colors, strokes, stacked-ramp, sequential-stops
#import "figures.typ": label-size, tick-size, nice-bounds, fmt1, _rel-luminance

// 1. CLEVELAND LOLLIPOP / DOT PLOT
#let lollipop-chart(
  rows,
  highlight: (),
  unit: "kops/s",
  max: auto,
  format: fmt1,
  reference: none,
  row-height: 16pt,
  gap: 6pt,
) = layout(avail => context {
  set text(size: label-size, number-width: "tabular", hyphenate: false)
  set par(justify: false, first-line-indent: 0pt, leading: 0.5em)
  let picked = if type(highlight) == int { (highlight,) } else { highlight }
  let vals = rows.map(r => float(r.at(1)))
  let raw-max = calc.max(..vals, if reference != none { float(reference.at(0)) } else { 0.0 })
  let bounds = if max != auto { nice-bounds(float(max), target-ticks: 5) } else { nice-bounds(raw-max * 1.06, target-ticks: 5) }
  let y-top = if max != auto { float(max) } else { bounds.top }
  let ticks = bounds.ticks.filter(t => float(t) <= y-top + 1e-6)
  let show-val(v) = [#format(v)#if unit != none [ #unit]]

  let label-w = calc.min(avail.width * 34%, calc.max(..rows.map(r => measure(strong(r.at(0))).width)) + 4pt)
  let value-w = calc.max(..rows.map(r => measure(strong(show-val(r.at(1)))).width)) + 8pt
  let left-edge = label-w + 10pt
  let plot-w = avail.width - left-edge - value-w - 4pt
  let x(v) = left-edge + plot-w * (float(v) / y-top)

  let head = if reference != none { 16pt } else { 4pt }
  let body-h = rows.len() * row-height + (rows.len() - 1) * gap
  let axis-y = head + body-h + 6pt

  box(width: avail.width, height: axis-y + 18pt, {
    for (ti, t) in ticks.enumerate() {
      let tx = x(t)
      let is-last = ti == ticks.len() - 1
      place(dx: tx, dy: head - 2pt, line(angle: 90deg, length: body-h + 8pt, stroke: strokes.grid + colors.rule))
      let t-txt = text(size: tick-size, fill: colors.muted)[#t#if is-last and unit != none [ #unit]]
      let tw = measure(t-txt).width
      place(dx: calc.max(left-edge - 2pt, calc.min(tx - tw / 2, avail.width - tw)), dy: axis-y + 5pt, t-txt)
    }
    place(dx: left-edge, dy: head - 2pt, line(angle: 90deg, length: body-h + 8pt, stroke: strokes.axis + colors.muted))
    place(dx: left-edge, dy: axis-y, line(length: plot-w, stroke: strokes.axis + colors.muted))

    if reference != none {
      let rx = x(reference.at(0))
      place(dx: rx, dy: head - 4pt, line(angle: 90deg, length: body-h + 10pt, stroke: (paint: colors.warn, thickness: strokes.diagram, dash: "dashed")))
      let rtag = text(size: tick-size, weight: "semibold", fill: colors.warn, reference.at(1))
      let rw = measure(rtag).width
      place(dx: calc.max(left-edge, calc.min(rx - rw / 2, avail.width - rw)), dy: 0pt, rtag)
    }

    for (i, row) in rows.enumerate() {
      let on = i in picked
      let col = if on { colors.accent } else { colors.muted }
      let y-row = head + i * (row-height + gap)
      let y-mid = y-row + row-height / 2
      let v = float(row.at(1))

      if on {
        place(dx: 0pt, dy: y-row, rect(width: avail.width, height: row-height, fill: colors.accent-soft, stroke: none, radius: 1.5pt))
      }
      place(dx: 2pt, dy: y-row, box(width: label-w - 2pt, height: row-height, align(right + horizon, text(weight: if on { "bold" } else { "regular" }, fill: if on { colors.accent } else { colors.ink }, row.at(0)))))
      place(dx: left-edge, dy: y-mid, line(length: x(v) - left-edge, stroke: (paint: if on { colors.accent } else { colors.rule.darken(15%) }, thickness: if on { 1.8pt } else { 1.1pt })))
      let rad = if on { 3.8pt } else { 3.0pt }
      place(dx: x(v) - rad, dy: y-mid - rad, circle(radius: rad, fill: col, stroke: 0.7pt + colors.paper))

      let lbl = text(weight: if on { "bold" } else { "regular" }, fill: if on { colors.accent } else { colors.ink }, show-val(v))
      place(dx: x(v) + 6pt, dy: y-row, box(height: row-height, align(horizon, box(fill: if on { colors.accent-soft } else { colors.paper }, inset: (x: 2pt, y: 0.8pt), lbl))))
    }
  })
})

// 2. DIVERGING TORNADO / DELTA BAR CHART
#let tornado-chart(
  rows,
  unit: "%",
  positive-label: [Gain (faster)],
  negative-label: [Regression (slower)],
  max-abs: auto,
  bar-height: 14pt,
  gap: 7pt,
) = layout(avail => context {
  set text(size: label-size, number-width: "tabular", hyphenate: false)
  set par(justify: false, first-line-indent: 0pt, leading: 0.5em)

  let vals = rows.map(r => float(r.at(1)))
  let raw-abs = calc.max(..vals.map(v => calc.abs(v)))
  let bounds = if max-abs != auto { nice-bounds(float(max-abs), target-ticks: 2) } else { nice-bounds(raw-abs * 1.15, target-ticks: 2) }
  let lim = if max-abs != auto { float(max-abs) } else { bounds.top }

  let fmt-signed(v) = {
    let r = calc.round(float(v), digits: 1)
    let sign = if r > 0 { "+" } else if r < 0 { "−" } else { "" }
    [#sign#fmt1(calc.abs(r))#unit]
  }

  let label-w = calc.min(avail.width * 34%, calc.max(..rows.map(r => measure(strong(r.at(0))).width)) + 4pt)
  let val-pad = measure(strong[+99.9%]).width + 6pt
  let left-edge = label-w + 10pt
  let plot-w = avail.width - left-edge - 4pt
  let half-w = (plot-w - 2 * val-pad) / 2
  let x-zero = left-edge + val-pad + half-w
  let x(v) = x-zero + half-w * (float(v) / lim)

  let legend-h = 18pt
  let body-h = rows.len() * bar-height + (rows.len() - 1) * gap
  let axis-y = legend-h + body-h + 6pt

  let pos-ticks = bounds.ticks.filter(t => float(t) > 0 and float(t) <= lim + 1e-6)
  let all-ticks = pos-ticks.rev().map(t => -t) + (0,) + pos-ticks

  box(width: avail.width, height: axis-y + 18pt, {
    place(dx: left-edge, dy: 0pt, stack(
      dir: ltr, spacing: 14pt,
      stack(dir: ltr, spacing: 4pt, box(baseline: 15%, rect(width: 8pt, height: 6pt, fill: colors.warn, radius: 1pt)), text(size: tick-size, fill: colors.muted, negative-label)),
      stack(dir: ltr, spacing: 4pt, box(baseline: 15%, rect(width: 8pt, height: 6pt, fill: colors.accent, radius: 1pt)), text(size: tick-size, fill: colors.muted, positive-label)),
    ))

    for t in all-ticks {
      let tx = x(t)
      let is-zero = t == 0
      place(dx: tx, dy: legend-h - 2pt, line(angle: 90deg, length: body-h + 8pt, stroke: if is-zero { strokes.rule + colors.ink } else { strokes.grid + colors.rule }))
      let t-str = if t > 0 { [+#t#unit] } else if t < 0 { [−#calc.abs(t)#unit] } else { [0#unit] }
      let t-txt = text(size: tick-size, fill: if is-zero { colors.ink } else { colors.muted }, weight: if is-zero { "semibold" } else { "regular" }, t-str)
      let tw = measure(t-txt).width
      place(dx: tx - tw / 2, dy: axis-y + 5pt, t-txt)
    }
    place(dx: left-edge, dy: axis-y, line(length: plot-w, stroke: strokes.axis + colors.muted))

    for (i, row) in rows.enumerate() {
      let y = legend-h + i * (bar-height + gap)
      let v = float(row.at(1))
      let is-pos = v >= 0
      let col = if is-pos { colors.accent } else { colors.warn }
      let bw = calc.abs(x(v) - x-zero)
      let bx = if is-pos { x-zero } else { x(v) }

      place(dx: 2pt, dy: y, box(width: label-w - 2pt, height: bar-height, align(right + horizon, text(fill: colors.ink, row.at(0)))))
      place(dx: bx, dy: y, rect(width: bw, height: bar-height, fill: col, stroke: none, radius: if is-pos { (right: 1.5pt) } else { (left: 1.5pt) }))

      let v-lbl = box(fill: colors.paper, inset: (x: 2pt, y: 0.6pt), text(size: tick-size, weight: "semibold", fill: col, fmt-signed(v)))
      let vw = measure(v-lbl).width
      if is-pos {
        place(dx: bx + bw + 4pt, dy: y, box(height: bar-height, align(horizon, v-lbl)))
      } else {
        place(dx: bx - vw - 4pt, dy: y, box(height: bar-height, align(horizon, v-lbl)))
      }
    }
  })
})

// 3. WATERFALL / OPTIMIZATION BRIDGE CHART
#let waterfall-chart(
  steps,
  unit: "ms",
  y-label: [P99.9 Commit Latency (ms)],
  reference: none,
  height: 155pt,
) = layout(avail => context {
  set text(size: label-size, number-width: "tabular", hyphenate: false)
  set par(justify: false, first-line-indent: 0pt, leading: 0.5em)

  let running = 0.0
  let bars = ()
  for st in steps {
    let v = float(st.value)
    if st.kind == "total" {
      bars.push((label: st.label, kind: "total", lo: 0.0, hi: v, delta: v, end: v))
      running = v
    } else {
      let next = running + v
      bars.push((label: st.label, kind: "delta", lo: calc.min(running, next), hi: calc.max(running, next), delta: v, end: next))
      running = next
    }
  }

  let peak = calc.max(..bars.map(b => b.hi), if reference != none { float(reference.at(0)) } else { 0.0 })
  let bounds = nice-bounds(peak * 1.12, target-ticks: 4)
  let y-max = bounds.top
  let ticks = bounds.ticks

  let tick-w = calc.max(..ticks.map(t => measure(text(size: tick-size)[#t]).width)) + 8pt
  let left-edge = tick-w + 4pt
  let plot-w = avail.width - left-edge - 4pt
  let head-h = 18pt
  let y(v) = head-h + height * (1.0 - float(v) / y-max)

  let n = bars.len()
  let slot-w = plot-w / float(n)
  let bar-w = calc.min(46pt, slot-w * 0.56)
  let bar-x(i) = left-edge + i * slot-w + (slot-w - bar-w) / 2

  box(width: avail.width, height: head-h + height + 32pt, {
    place(dx: 0pt, dy: 0pt, text(weight: "semibold", fill: colors.ink, y-label))

    for t in ticks {
      let ty = y(t)
      place(dx: left-edge, dy: ty, line(length: plot-w, stroke: if t == 0 { strokes.axis + colors.muted } else { strokes.grid + colors.rule }))
      let t-txt = text(size: tick-size, fill: colors.muted)[#t]
      place(dx: 0pt, dy: ty - 5pt, box(width: left-edge - 7pt, height: 10pt, align(right + horizon, t-txt)))
    }

    if reference != none {
      let ry = y(reference.at(0))
      place(dx: left-edge, dy: ry, line(length: plot-w, stroke: (paint: colors.warn, thickness: strokes.diagram, dash: "dashed")))
      let rtag = box(fill: colors.paper, inset: (x: 2.5pt, y: 0.6pt), text(size: tick-size, weight: "semibold", fill: colors.warn, reference.at(1)))
      place(dx: left-edge + plot-w - measure(rtag).width - 2pt, dy: ry - 11pt, rtag)
    }

    for i in range(n - 1) {
      let cy = y(bars.at(i).end)
      let x1 = bar-x(i) + bar-w
      let x2 = bar-x(i + 1)
      place(dx: x1, dy: cy, line(length: x2 - x1, stroke: (paint: colors.muted, thickness: 0.6pt, dash: "densely-dotted")))
    }

    for (i, b) in bars.enumerate() {
      let bx = bar-x(i)
      let y-hi = y(b.hi)
      let y-lo = y(b.lo)
      let bh = calc.max(1.5pt, y-lo - y-hi)
      let is-first = i == 0
      let is-last = i == n - 1
      let fill = if is-first { colors.ink } else if is-last { colors.accent } else if b.delta < 0 { colors.accent.lighten(62%) } else { colors.warn-soft }
      let edge = if is-first { colors.ink } else if is-last { colors.accent } else if b.delta < 0 { colors.accent } else { colors.warn }

      place(dx: bx, dy: y-hi, rect(width: bar-w, height: bh, fill: fill, stroke: 0.75pt + edge, radius: 1.5pt))

      let val-str = if b.kind == "total" {
        [#int(calc.round(b.hi)) #unit]
      } else if b.delta < 0 {
        [−#int(calc.round(calc.abs(b.delta))) #unit]
      } else {
        [+#int(calc.round(b.delta)) #unit]
      }
      let near-ref = reference != none and calc.abs(y-hi - y(reference.at(0))) < 18pt
      if is-last and near-ref and bh >= 16pt {
        place(dx: bx, dy: y-hi, box(width: bar-w, height: bh, align(center + horizon, text(size: tick-size, weight: "bold", fill: colors.paper, val-str))))
      } else {
        let val-col = if is-last or b.delta < 0 { colors.accent } else if is-first { colors.ink } else { colors.warn }
        let v-txt = box(fill: colors.paper.transparentize(10%), inset: (x: 2pt, y: 0.5pt), text(size: tick-size, weight: "bold", fill: val-col, val-str))
        let vw = measure(v-txt).width
        place(dx: bx + (bar-w - vw) / 2, dy: y-hi - 12.5pt, v-txt)
      }

      place(dx: left-edge + i * slot-w + 2pt, dy: head-h + height + 5pt, box(
        width: slot-w - 4pt,
        align(center + top, text(size: tick-size, weight: if is-first or is-last { "semibold" } else { "regular" }, fill: if is-last { colors.accent } else { colors.ink }, b.label)),
      ))
    }
  })
})

// 4. FOREST PLOT (Effect Sizes + 95% CIs + Weighted Squares + Pooled Diamond)
#let forest-plot(
  studies,
  pooled,
  unit: "ms",
  null-val: 0.0,
  xlim: auto,
  row-height: 17pt,
  gap: 5pt,
) = layout(avail => context {
  set text(size: label-size, number-width: "tabular", hyphenate: false)
  set par(justify: false, first-line-indent: 0pt, leading: 0.5em)

  let all-lo = studies.map(s => float(s.lo)) + (float(pooled.lo), float(null-val))
  let all-hi = studies.map(s => float(s.hi)) + (float(pooled.hi), float(null-val))
  let x-lo = if xlim != auto { float(xlim.at(0)) } else { calc.floor(calc.min(..all-lo) / 10.0) * 10.0 - 5.0 }
  let x-hi = if xlim != auto { float(xlim.at(1)) } else { calc.ceil(calc.max(..all-hi) / 10.0) * 10.0 + 5.0 }
  let x-span = calc.max(1e-6, x-hi - x-lo)

  let fmt-ci(est, lo, hi) = {
    let s(v) = {
      let r = calc.round(float(v), digits: 1)
      let p = if r < 0 { "−" } else if r > 0 { "+" } else { "" }
      p + fmt1(calc.abs(r))
    }
    [#s(est) [#s(lo), #s(hi)]]
  }

  let label-w = calc.min(avail.width * 24%, calc.max(..studies.map(s => measure(strong(s.label)).width), measure(strong(pooled.label)).width) + 6pt)
  let ci-col-w = calc.max(..studies.map(s => measure(strong(fmt-ci(s.est, s.lo, s.hi))).width), measure(strong(fmt-ci(pooled.est, pooled.lo, pooled.hi))).width) + 6pt
  let wt-col-w = 34pt
  let left-edge = label-w + 8pt
  let right-panel-w = ci-col-w + wt-col-w + 10pt
  let plot-w = avail.width - left-edge - right-panel-w - 8pt
  let x(v) = left-edge + plot-w * ((float(v) - x-lo) / x-span)

  let head-h = 18pt
  let studies-h = studies.len() * row-height + (studies.len() - 1) * gap
  let divider-y = head-h + studies-h + 7pt
  let pooled-y = divider-y + 7pt
  let axis-y = pooled-y + row-height + 8pt

  let max-wt = calc.max(..studies.map(s => float(s.weight)))
  let tick-step = nice-bounds(x-span, target-ticks: 4).step
  let t-start = int(calc.ceil(x-lo / tick-step))
  let t-end = int(calc.floor(x-hi / tick-step))
  let ticks = range(t-start, t-end + 1).map(k => {
    let v = calc.round(k * tick-step, digits: 6)
    if calc.fract(v) == 0 { int(v) } else { v }
  })

  box(width: avail.width, height: axis-y + 20pt, {
    place(dx: 0pt, dy: 0pt, box(width: label-w, height: 14pt, align(left + bottom, text(size: tick-size, weight: "semibold", fill: colors.muted)[Deployment Region])))
    place(dx: left-edge, dy: 0pt, box(width: plot-w, height: 14pt, align(center + bottom, text(size: tick-size, weight: "semibold", fill: colors.muted)[Effect Size (#unit)])))
    place(dx: left-edge + plot-w + 8pt, dy: 0pt, box(width: ci-col-w, height: 14pt, align(right + bottom, text(size: tick-size, weight: "semibold", fill: colors.muted)[Est. [95% CI]])))
    place(dx: left-edge + plot-w + 8pt + ci-col-w + 8pt, dy: 0pt, box(width: wt-col-w, height: 14pt, align(right + bottom, text(size: tick-size, weight: "semibold", fill: colors.muted)[Wt.])))
    place(dx: 0pt, dy: head-h - 3pt, line(length: avail.width, stroke: strokes.hairline + colors.rule-strong))

    for t in ticks {
      let tx = x(t)
      let is-null = calc.abs(float(t) - float(null-val)) < 1e-6
      place(dx: tx, dy: head-h - 2pt, line(angle: 90deg, length: axis-y - head-h + 2pt, stroke: if is-null { (paint: colors.muted, thickness: strokes.diagram, dash: "dashed") } else { strokes.grid + colors.rule }))
      let t-str = if t < 0 { [−#calc.abs(t)] } else { [#t] }
      let t-txt = text(size: tick-size, fill: if is-null { colors.ink } else { colors.muted }, t-str)
      let tw = measure(t-txt).width
      place(dx: tx - tw / 2, dy: axis-y + 5pt, t-txt)
    }
    place(dx: left-edge, dy: axis-y, line(length: plot-w, stroke: strokes.axis + colors.muted))

    for (i, st) in studies.enumerate() {
      let y-row = head-h + i * (row-height + gap)
      let y-mid = y-row + row-height / 2
      let sq = 3.8pt + 3.8pt * calc.sqrt(float(st.weight) / max-wt)

      place(dx: 0pt, dy: y-row, box(width: label-w, height: row-height, align(left + horizon, st.label)))
      place(dx: x(st.lo), dy: y-mid, line(length: x(st.hi) - x(st.lo), stroke: 1.05pt + colors.ink))
      place(dx: x(st.lo), dy: y-mid - 2.5pt, line(angle: 90deg, length: 5pt, stroke: 0.9pt + colors.ink))
      place(dx: x(st.hi), dy: y-mid - 2.5pt, line(angle: 90deg, length: 5pt, stroke: 0.9pt + colors.ink))
      place(dx: x(st.est) - sq / 2, dy: y-mid - sq / 2, rect(width: sq, height: sq, fill: colors.ink, stroke: 0.5pt + colors.paper))

      place(dx: left-edge + plot-w + 8pt, dy: y-row, box(width: ci-col-w, height: row-height, align(right + horizon, text(size: tick-size, fill: colors.ink, fmt-ci(st.est, st.lo, st.hi)))))
      place(dx: left-edge + plot-w + 8pt + ci-col-w + 8pt, dy: y-row, box(width: wt-col-w, height: row-height, align(right + horizon, text(size: tick-size, fill: colors.muted)[#fmt1(st.weight)%])))
    }

    place(dx: 0pt, dy: divider-y, line(length: avail.width, stroke: strokes.hairline + colors.rule))

    let pm = pooled-y + row-height / 2
    place(dx: 0pt, dy: pooled-y, rect(width: avail.width, height: row-height, fill: colors.accent-soft, stroke: none, radius: 1.5pt))
    place(dx: 2pt, dy: pooled-y, box(width: label-w - 2pt, height: row-height, align(left + horizon, text(weight: "bold", fill: colors.accent, pooled.label))))

    let (x-l, x-c, x-r, dh) = (x(pooled.lo), x(pooled.est), x(pooled.hi), 4.6pt)
    place(curve(
      fill: colors.accent, stroke: 0.6pt + colors.accent,
      curve.move((x-l, pm)), curve.line((x-c, pm - dh)), curve.line((x-r, pm)), curve.line((x-c, pm + dh)), curve.close(),
    ))

    place(dx: left-edge + plot-w + 8pt, dy: pooled-y, box(width: ci-col-w, height: row-height, align(right + horizon, text(size: tick-size, weight: "bold", fill: colors.accent, fmt-ci(pooled.est, pooled.lo, pooled.hi)))))
    place(dx: left-edge + plot-w + 8pt + ci-col-w + 8pt, dy: pooled-y, box(width: wt-col-w, height: row-height, align(right + horizon, text(size: tick-size, weight: "bold", fill: colors.accent)[100.0%])))
  })
})

// 5. STEPHEN FEW BULLET CHART
#let bullet-chart(
  rows,
  row-height: 22pt,
  gap: 9pt,
) = layout(avail => context {
  set text(size: label-size, number-width: "tabular", hyphenate: false)
  set par(justify: false, first-line-indent: 0pt, leading: 0.45em)

  let band-fills = (colors.rule.lighten(18%), colors.rule.lighten(48%), colors.surface)
  let label-w = calc.min(avail.width * 30%, calc.max(..rows.map(r => measure(strong(r.label)).width)) + 10pt)
  let readout-w = calc.max(..rows.map(r => measure(strong(r.display) + [ \/ ] + text(size: tick-size, r.target-display)).width)) + 10pt
  let left-edge = label-w + 8pt
  let plot-w = avail.width - left-edge - readout-w - 6pt
  let legend-h = 18pt
  let body-h = rows.len() * row-height + (rows.len() - 1) * gap

  box(width: avail.width, height: legend-h + body-h + 14pt, {
    place(dx: left-edge, dy: 0pt, stack(
      dir: ltr, spacing: 10pt,
      stack(dir: ltr, spacing: 3.5pt, box(baseline: 15%, rect(width: 8pt, height: 6pt, fill: band-fills.at(0), stroke: 0.35pt + colors.rule)), text(size: tick-size, fill: colors.muted)[Poor]),
      stack(dir: ltr, spacing: 3.5pt, box(baseline: 15%, rect(width: 8pt, height: 6pt, fill: band-fills.at(1), stroke: 0.35pt + colors.rule)), text(size: tick-size, fill: colors.muted)[Acceptable]),
      stack(dir: ltr, spacing: 3.5pt, box(baseline: 15%, rect(width: 8pt, height: 6pt, fill: band-fills.at(2), stroke: 0.35pt + colors.rule)), text(size: tick-size, fill: colors.muted)[Good]),
      stack(dir: ltr, spacing: 3.5pt, box(baseline: 22%, rect(width: 9pt, height: 4pt, fill: colors.accent)), text(size: tick-size, fill: colors.muted)[Actual]),
      stack(dir: ltr, spacing: 3.5pt, box(baseline: 12%, rect(width: 2pt, height: 7.5pt, fill: colors.warn)), text(size: tick-size, fill: colors.muted)[SLO Target]),
    ))

    for (i, r) in rows.enumerate() {
      let y = legend-h + i * (row-height + gap)
      let sx(v) = plot-w * calc.min(1.0, calc.max(0.0, float(v) / float(r.max)))
      let met = r.at("met", default: true)

      place(dx: 0pt, dy: y, box(width: label-w, height: row-height, align(right + horizon, {
        text(weight: "semibold", fill: colors.ink, r.label)
        if "sub" in r {
          linebreak()
          text(size: tick-size - 0.3pt, fill: colors.muted, r.sub)
        }
      })))

      let bs = r.bands
      place(dx: left-edge, dy: y + 2pt, rect(width: sx(bs.at(2)), height: row-height - 4pt, fill: band-fills.at(2), stroke: 0.45pt + colors.rule, radius: 1pt))
      place(dx: left-edge, dy: y + 2pt, rect(width: sx(bs.at(1)), height: row-height - 4pt, fill: band-fills.at(1), stroke: none))
      place(dx: left-edge, dy: y + 2pt, rect(width: sx(bs.at(0)), height: row-height - 4pt, fill: band-fills.at(0), stroke: none))

      let bar-h = 7.5pt
      place(dx: left-edge, dy: y + (row-height - bar-h) / 2, rect(
        width: sx(r.actual), height: bar-h,
        fill: if met { colors.accent } else { colors.ink },
        stroke: none, radius: (right: 1pt),
      ))

      let tx = left-edge + sx(r.target)
      place(dx: tx - 1pt, dy: y + 1pt, rect(width: 2.0pt, height: row-height - 2pt, fill: colors.warn, stroke: none))

      place(dx: left-edge + plot-w + 8pt, dy: y, box(width: readout-w, height: row-height, align(left + horizon, {
        text(weight: "bold", fill: if met { colors.accent } else { colors.warn }, r.display)
        text(size: tick-size, fill: colors.muted)[ \/ #r.target-display]
      })))
    }

    let ax-y = legend-h + body-h + 3pt
    for pct in (0, 25, 50, 75, 100) {
      let px = left-edge + plot-w * (pct / 100.0)
      let t = text(size: tick-size - 0.3pt, fill: colors.muted)[#pct%]
      let tw = measure(t).width
      place(dx: calc.max(left-edge, calc.min(px - tw / 2, left-edge + plot-w - tw)), dy: ax-y, t)
    }
  })
})

// 6. MARIMEKKO / VARIABLE-WIDTH MOSAIC CHART
#let marimekko-chart(
  cols,
  tiers,
  height: 150pt,
) = layout(avail => context {
  set text(size: label-size, number-width: "tabular", hyphenate: false)
  set par(justify: false, first-line-indent: 0pt, leading: 0.45em)

  let seg-fills = (colors.accent, stacked-ramp.at(2), colors.warn-soft)
  let seg-borders = (colors.accent, colors.warn, colors.warn)
  let seg-inks = (colors.paper, colors.ink, colors.warn)

  let total-share = cols.map(c => float(c.share)).sum()
  let y-axis-w = 28pt
  let left-edge = y-axis-w + 6pt
  let col-gap = 2.5pt
  let plot-w = avail.width - left-edge - 2pt
  let usable-w = plot-w - col-gap * (cols.len() - 1)

  let legend-h = 18pt
  let top-hdr-h = 27pt
  let top-y = legend-h + top-hdr-h

  box(width: avail.width, height: top-y + height + 18pt, {
    place(dx: left-edge, dy: 0pt, stack(
      dir: ltr, spacing: 12pt,
      ..tiers.enumerate().map(((k, lbl)) => stack(
        dir: ltr, spacing: 4pt,
        box(baseline: 15%, rect(width: 8pt, height: 6pt, fill: seg-fills.at(k), stroke: 0.5pt + seg-borders.at(k), radius: 0.8pt)),
        text(size: tick-size, fill: colors.muted, lbl),
      )),
    ))

    for pct in (0, 25, 50, 75, 100) {
      let py = top-y + height * (1.0 - pct / 100.0)
      place(dx: left-edge - 3pt, dy: py, line(length: 3pt, stroke: strokes.axis + colors.muted))
      place(dx: 0pt, dy: py - 5pt, box(width: left-edge - 6pt, height: 10pt, align(right + horizon, text(size: tick-size, fill: colors.muted)[#pct%])))
    }
    place(dx: left-edge, dy: top-y, line(angle: 90deg, length: height, stroke: strokes.axis + colors.muted))

    let cur-x = left-edge
    for c in cols {
      let cw = usable-w * (float(c.share) / total-share)
      let seg-sum = c.segments.map(v => float(v)).sum()

      place(dx: cur-x, dy: legend-h, box(width: cw, height: top-hdr-h - 4pt, align(center + bottom, {
        text(size: if cw < 48pt { tick-size - 0.5pt } else { tick-size }, weight: "semibold", fill: colors.ink, c.name)
        linebreak()
        text(size: tick-size - 0.5pt, fill: colors.muted)[#int(calc.round(c.share))%]
      })))

      let cur-y = top-y + height
      for (k, val) in c.segments.enumerate() {
        let frac = float(val) / seg-sum
        let sh = height * frac
        let sy = cur-y - sh
        place(dx: cur-x, dy: sy, rect(width: cw, height: sh, fill: seg-fills.at(k), stroke: 0.6pt + colors.paper))
        let pct-txt = text(size: tick-size - 0.3pt, weight: "semibold", fill: seg-inks.at(k))[#int(calc.round(val))%]
        if measure(pct-txt).width + 5pt <= cw and sh >= 13pt {
          place(dx: cur-x, dy: sy, box(width: cw, height: sh, align(center + horizon, pct-txt)))
        }
        cur-y = sy
      }

      place(dx: cur-x, dy: top-y, rect(width: cw, height: height, fill: none, stroke: 0.55pt + colors.muted))
      cur-x += cw + col-gap
    }

    place(dx: left-edge, dy: top-y + height + 5pt, box(width: plot-w, align(center, text(size: tick-size, fill: colors.muted)[Column width proportional to global request share (total = 100%)])))
  })
})

// 7. WAFFLE / 10x10 UNIT PROPORTION GRID
#let waffle-chart(
  categories,
  title: [100 Incidents (1 square = 1%)],
  cell-size: 11.5pt,
  cell-gap: 2.2pt,
) = layout(avail => context {
  set text(size: label-size, number-width: "tabular", hyphenate: false)
  set par(justify: false, first-line-indent: 0pt, leading: 0.5em)

  let styles = stacked-ramp.map(f => {
    let lum = _rel-luminance(f)
    (fill: f, border: if lum > 0.72 { colors.muted } else { f })
  })

  let cells = ()
  for (ci, cat) in categories.enumerate() {
    for _ in range(int(cat.count)) { cells.push(ci) }
  }
  assert(cells.len() == 100, message: "waffle-chart category counts must sum to 100")

  let grid-side = 10 * cell-size + 9 * cell-gap
  let head-h = 16pt

  box(width: avail.width, height: head-h + grid-side + 4pt, {
    place(dx: 0pt, dy: 0pt, text(weight: "semibold", fill: colors.ink, title))

    for idx in range(100) {
      let row = 9 - calc.quo(idx, 10)
      let col = calc.rem(idx, 10)
      let st = styles.at(calc.rem(cells.at(idx), styles.len()))
      place(dx: col * (cell-size + cell-gap), dy: head-h + row * (cell-size + cell-gap), rect(
        width: cell-size, height: cell-size, fill: st.fill, stroke: 0.5pt + st.border, radius: 1.5pt,
      ))
    }

    let ledger-x = grid-side + 22pt
    place(dx: ledger-x, dy: head-h + 2pt, box(width: avail.width - ledger-x, {
      stack(
        spacing: 11pt,
        ..categories.enumerate().map(((ci, cat)) => {
          let st = styles.at(calc.rem(ci, styles.len()))
          grid(
            columns: (14pt, 1fr, auto),
            column-gutter: 6pt,
            align: (left + horizon, left + horizon, right + horizon),
            rect(width: 10pt, height: 10pt, fill: st.fill, stroke: 0.55pt + st.border, radius: 1.5pt),
            stack(
              spacing: 2pt,
              text(weight: if ci == 0 { "bold" } else { "semibold" }, fill: colors.ink, cat.label),
              if "note" in cat { text(size: tick-size - 0.3pt, fill: colors.muted, cat.note) },
            ),
            text(size: label-size + 0.5pt, weight: "bold", fill: if ci == 1 { colors.accent } else { colors.ink })[#cat.count%],
          )
        }),
      )
    }))
  })
})

// 8. PIPELINE / DUALPIPE EXECUTION SCHEDULE (native `tiling` hatched idle bubbles)
#let pipeline-schedule(
  stages,
  lanes,
  total-ms,
  unit: "ms",
  lane-height: 18pt,
  gap: 6pt,
) = layout(avail => context {
  set text(size: label-size, number-width: "tabular", hyphenate: false)
  set par(justify: false, first-line-indent: 0pt, leading: 0.5em)
  let compact = avail.width < 4.2in

  let idle-hatch = tiling(size: (5pt, 5pt), {
    place(rect(width: 100%, height: 100%, fill: colors.surface, stroke: none))
    place(line(start: (0%, 100%), end: (100%, 0%), stroke: 0.45pt + colors.rule))
  })

  let tone-map = (
    accent: (fill: colors.accent, edge: colors.accent, ink: colors.paper),
    warn:   (fill: stacked-ramp.at(2), edge: colors.warn, ink: colors.ink),
    ink:    (fill: colors.ink, edge: colors.ink, ink: colors.paper),
    muted:  (fill: idle-hatch, edge: colors.muted, ink: colors.muted),
  )
  let stage-lookup = stages.fold((:), (acc, s) => acc + ((s.id): s))

  let bounds = nice-bounds(float(total-ms), target-ticks: if compact { 4 } else { 6 })
  let y-top = float(total-ms)
  let ticks = bounds.ticks.filter(t => float(t) <= y-top + 1e-6)
  if float(ticks.last()) < y-top - 1e-6 {
    ticks.push(if calc.fract(y-top) == 0 { int(y-top) } else { y-top })
  }

  let label-w = calc.min(avail.width * 24%, calc.max(..lanes.map(l => measure(strong(l.name)).width)) + 4pt)
  let left-edge = label-w + 9pt
  let plot-w = avail.width - left-edge - 2pt
  let x(t) = left-edge + plot-w * (float(t) / y-top)

  let legend-block = block(
    width: avail.width - left-edge,
    {
      set par(leading: 0.45em)
      for s in stages {
        let st = tone-map.at(s.at("tone", default: "muted"))
        box(
          inset: (right: 10pt, bottom: 3pt),
          stack(
            dir: ltr, spacing: 4pt,
            box(baseline: 15%, rect(width: 8pt, height: 6pt, fill: st.fill, stroke: 0.5pt + st.edge, radius: 0.8pt)),
            text(size: tick-size, fill: colors.muted, s.label),
          ),
        )
      }
    },
  )
  let legend-h = measure(legend-block).height + 7pt
  let body-h = lanes.len() * lane-height + (lanes.len() - 1) * gap
  let axis-y = legend-h + body-h + 6pt

  box(width: avail.width, height: axis-y + 18pt, {
    place(dx: left-edge, dy: 0pt, legend-block)

    for (i, _lane) in lanes.enumerate() {
      let y = legend-h + i * (lane-height + gap)
      place(dx: left-edge, dy: y, rect(width: plot-w, height: lane-height, fill: colors.surface.lighten(40%), stroke: 0.35pt + colors.rule.lighten(30%), radius: 1.5pt))
    }
    for (ti, t) in ticks.enumerate() {
      let tx = x(t)
      let is-last = ti == ticks.len() - 1
      place(dx: tx, dy: legend-h - 2pt, line(angle: 90deg, length: body-h + 8pt, stroke: strokes.grid + colors.rule))
      let t-txt = text(size: tick-size, fill: colors.muted)[#t#if is-last and unit != none [ #unit]]
      let tw = measure(t-txt).width
      place(dx: calc.max(left-edge - 2pt, calc.min(tx - tw / 2, avail.width - tw)), dy: axis-y + 5pt, t-txt)
    }
    place(dx: left-edge, dy: axis-y, line(length: plot-w, stroke: strokes.axis + colors.muted))

    for (i, lane) in lanes.enumerate() {
      let y = legend-h + i * (lane-height + gap)
      place(dy: y, box(width: label-w, height: lane-height, align(right + horizon, strong(lane.name))))
      for blk in lane.blocks {
        let st-info = stage-lookup.at(blk.stage)
        let st = tone-map.at(st-info.at("tone", default: "muted"))
        let bx = x(blk.from)
        let bw = calc.max(1pt, x(blk.to) - bx)
        place(dx: bx, dy: y + 1pt, rect(width: bw, height: lane-height - 2pt, fill: st.fill, stroke: 0.55pt + st.edge, radius: 1.5pt))
        if "label" in blk {
          let lbl = text(size: tick-size - 0.5pt, weight: "semibold", fill: st.ink, blk.label)
          if measure(lbl).width + 4pt <= bw {
            let backed = if st-info.at("tone", default: "muted") == "muted" {
              box(fill: colors.surface, inset: (x: 1.5pt, y: 0.5pt), lbl)
            } else { lbl }
            place(dx: bx, dy: y + 1pt, box(width: bw, height: lane-height - 2pt, align(center + horizon, backed)))
          }
        }
      }
    }
  })
})

// 9. CALENDAR HEATMAP (26-week daily SLA / activity grid colored from sequential-stops)
//   cal: `(months: ((week: 0, label: "Jan"), ...), levels: 7 x W matrix of ints in 0..4)`
#let calendar-heatmap(
  cal,
  summary: [26-week SLA: *99.94%* · 1 degraded day (outlined)],
  legend-items: ((1, [\<99.5%], true), (2, [99.8%], false), (3, [99.95%], false), (4, [100%], false)),
) = layout(avail => context {
  set text(size: tick-size, number-width: "tabular", hyphenate: false)
  set par(justify: false, first-line-indent: 0pt)

  let n-weeks = cal.levels.at(0).len()
  let day-labels = ("Mon", "", "Wed", "", "Fri", "", "Sun")

  let left-pad = 24pt
  let gap = 2.4pt
  let cell = calc.min(13.5pt, (avail.width - left-pad - (n-weeks - 1) * gap) / float(n-weeks))
  let grid-w = n-weeks * cell + (n-weeks - 1) * gap
  let grid-h = 7 * cell + 6 * gap
  let head-h = 15pt
  let foot-h = 22pt
  let x0 = (avail.width - (left-pad + grid-w)) / 2

  box(width: avail.width, height: head-h + grid-h + foot-h, {
    for m in cal.months {
      let mx = x0 + left-pad + m.week * (cell + gap)
      place(dx: mx, dy: 0pt, text(size: tick-size, weight: "semibold", fill: colors.muted, m.label))
    }

    for (r, dl) in day-labels.enumerate() {
      if dl != "" {
        let ry = head-h + r * (cell + gap)
        place(dx: x0, dy: ry, box(width: left-pad - 4pt, height: cell, align(right + horizon, text(size: tick-size - 0.5pt, fill: colors.muted, dl))))
      }
    }

    for (r, row) in cal.levels.enumerate() {
      let ry = head-h + r * (cell + gap)
      for (c, lvl) in row.enumerate() {
        let cx = x0 + left-pad + c * (cell + gap)
        let idx = calc.min(sequential-stops.len() - 1, calc.max(0, int(lvl)))
        let is-incident = idx <= 1
        place(dx: cx, dy: ry, rect(
          width: cell, height: cell, radius: 1.8pt,
          fill: sequential-stops.at(idx),
          stroke: if is-incident { 0.9pt + colors.warn } else { 0.35pt + colors.rule.lighten(30%) },
        ))
      }
    }

    let fy = head-h + grid-h + 8pt
    if summary != none {
      place(dx: x0 + left-pad, dy: fy, text(size: tick-size, fill: colors.muted, summary))
    }
    let leg = stack(
      dir: ltr, spacing: 7pt,
      ..legend-items.map(((lvl, lbl, ring)) => {
        let idx = calc.min(sequential-stops.len() - 1, calc.max(0, int(lvl)))
        stack(
          dir: ltr, spacing: 3pt,
          box(baseline: 12%, rect(
            width: 7.5pt, height: 7.5pt, radius: 1.3pt,
            fill: sequential-stops.at(idx),
            stroke: if ring { 0.85pt + colors.warn } else { 0.35pt + colors.rule },
          )),
          text(size: tick-size - 0.5pt, fill: colors.muted, lbl),
        )
      }),
    )
    place(dx: x0 + left-pad + grid-w - measure(leg).width, dy: fy, leg)
  })
})

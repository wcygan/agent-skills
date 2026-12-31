// Shared design tokens and pure-Typst publication components.
// Single source of truth: reads tokens.json so Typst prose, tables, native
// diagrams/charts, and external Python/D2 figures stay visually identical.

#let raw-tokens = json("tokens.json")

#let colors = (
  paper: rgb(raw-tokens.palette.paper),
  surface: rgb(raw-tokens.palette.surface),
  ink: rgb(raw-tokens.palette.ink),
  muted: rgb(raw-tokens.palette.muted),
  rule: rgb(raw-tokens.palette.rule),
  rule-strong: rgb(raw-tokens.palette.rule_strong),
  accent: rgb(raw-tokens.palette.accent),
  accent-soft: rgb(raw-tokens.palette.accent_soft),
  warn: rgb(raw-tokens.palette.warn),
  warn-soft: rgb(raw-tokens.palette.warn_soft),
)

#let series-colors = raw-tokens.series.map(c => rgb(c))
#let stacked-ramp = raw-tokens.stacked_ramp.map(c => rgb(c))
#let sequential-stops = raw-tokens.sequential_stops.map(c => rgb(c))
#let diverging-stops = raw-tokens.diverging_stops.map(c => rgb(c))

#let fonts = (
  serif-whitepaper: raw-tokens.typography.serif_whitepaper,
  serif-preprint: raw-tokens.typography.serif_preprint,
  sans: raw-tokens.typography.sans,
  mono: raw-tokens.typography.mono,
)

#let strokes = (
  hairline: raw-tokens.strokes_pt.hairline * 1pt,
  rule: raw-tokens.strokes_pt.rule * 1pt,
  axis: raw-tokens.strokes_pt.axis * 1pt,
  grid: raw-tokens.strokes_pt.grid * 1pt,
  series: raw-tokens.strokes_pt.series * 1pt,
  diagram: raw-tokens.strokes_pt.diagram * 1pt,
)

// Vertical rhythm, relative to the surrounding text size. Gaps grow with the
// break in thought: within an item < between paragraphs < around a block < section.
#let space = raw-tokens.spacing_em.pairs().fold((:), (acc, kv) => acc + ((kv.at(0)): kv.at(1) * 1em))

// Booktabs-style table: no vertical rules, strong top/bottom rules, crisp midrule.
#let booktabs(
  columns: auto,
  align: auto,
  header: (),
  rows: (),
  inset: (x: 7pt, y: 6.5pt),
) = {
  set text(size: 9.4pt, number-width: "tabular")
  set par(justify: false, leading: 0.62em)
  table(
    columns: columns,
    align: align,
    stroke: none,
    inset: inset,
    table.hline(stroke: strokes.rule + colors.rule-strong),
    table.header(
      ..header.map(h => text(weight: "semibold", hyphenate: false, h)),
    ),
    table.hline(stroke: strokes.hairline + colors.rule-strong),
    ..rows.flatten(),
    table.hline(stroke: strokes.rule + colors.rule-strong),
  )
}

// Inline proportional bar for micro-visualizations inside booktabs tables.
#let micro-bar(
  value,
  max-value,
  width: 44pt,
  height: 5.5pt,
  fill: colors.accent,
  track: colors.surface,
) = {
  let ratio = calc.min(1.0, calc.max(0.0, float(value) / float(max-value)))
  box(
    width: width,
    height: height,
    radius: 1pt,
    fill: track,
    stroke: 0.35pt + colors.rule,
    baseline: 12%,
    align(left, rect(width: width * ratio, height: height, radius: 1pt, fill: fill, stroke: none)),
  )
}

// Vector Harvey ball (level in 0..4) for capability & feature matrices inside booktabs tables.
// Renders empty (0), quarter (1), half (2), three-quarter (3), or full (4) circles.
#let harvey-ball(level, diameter: 9.2pt, color: colors.ink) = {
  let r = diameter / 2
  let lvl = calc.min(4, calc.max(0, int(level)))
  let n-segs = lvl * 6
  box(width: diameter, height: diameter, baseline: 14%, {
    place(circle(radius: r, fill: colors.paper, stroke: 0.75pt + color))
    if lvl == 4 {
      place(circle(radius: r, fill: color, stroke: 0.75pt + color))
    } else if lvl > 0 {
      let sweep = lvl * 90deg
      let pts = ((r, r),) + range(n-segs + 1).map(k => {
        let ang = -90deg + sweep * (float(k) / float(n-segs))
        (r + r * calc.cos(ang), r + r * calc.sin(ang))
      })
      place(polygon(fill: color, stroke: none, ..pts))
      place(circle(radius: r, fill: none, stroke: 0.75pt + color))
    }
  })
}

// Restrained callout block (non-breakable by default so claims stay intact).
#let callout(
  title: none,
  tone: "neutral",
  breakable: false,
  body,
) = {
  let border = if tone == "accent" {
    colors.accent
  } else if tone == "warn" {
    colors.warn
  } else {
    colors.rule-strong
  }
  let bg = if tone == "accent" {
    colors.accent-soft
  } else if tone == "warn" {
    colors.warn-soft
  } else {
    colors.surface
  }
  block(
    width: 100%,
    breakable: breakable,
    above: space.block,
    below: space.block,
    fill: bg,
    stroke: (left: 2pt + border),
    inset: (x: 14pt, y: 12pt),
    radius: (right: 1.5pt),
    {
      set par(first-line-indent: 0pt)
      if title != none {
        text(weight: "semibold", fill: border, size: 10pt, hyphenate: false, title)
        v(11pt, weak: true)
      }
      set text(size: 10pt)
      body
    },
  )
}

// Academic theorem / invariant / lemma environment with optional QED proof.
#let theorem(kind: "Theorem", number: none, name: none, body) = {
  let label-text = kind + if number != none { " " + str(number) } else { "" } + if name != none { " (" + name + ")" } else { "" } + "."
  block(
    width: 100%,
    breakable: false,
    above: space.block,
    below: space.block,
    inset: (left: 12pt, y: 4pt),
    stroke: (left: 1.2pt + colors.rule),
    {
      text(weight: "semibold", hyphenate: false, label-text)
      h(0.45em)
      emph(body)
    },
  )
}

#let proof(body) = {
  block(
    width: 100%,
    above: space.paragraph,
    below: space.block,
    {
      emph("Proof.")
      h(0.45em)
      body
      h(0.5em)
      h(1fr)
      $square.stroked$
    },
  )
}

// Compact KPI strip for executive summaries (3-4 metrics max).
#let metric-strip(items) = {
  set par(justify: false, first-line-indent: 0pt, leading: 0.5em)
  set text(number-width: "tabular")
  block(
    width: 100%,
    breakable: false,
    above: space.block,
    below: space.block,
    stroke: (top: strokes.rule + colors.rule-strong, bottom: strokes.hairline + colors.rule),
    inset: (y: 12pt),
    grid(
      columns: (1fr,) * items.len(),
      column-gutter: 16pt,
      ..items.map(item => stack(
        spacing: 7pt,
        text(size: 7.6pt, fill: colors.muted, weight: "semibold", hyphenate: false, upper(item.label)),
        text(size: 16pt, weight: "bold", fill: colors.ink, item.value),
        if "note" in item {
          text(size: 8.4pt, fill: colors.muted, hyphenate: false, item.note)
        },
      )),
    ),
  )
}

// Clean algorithm / pseudocode block with top/bottom rules and hairline title bar.
#let algorithm(number: 1, title: "", body) = {
  block(
    width: 100%,
    breakable: false,
    above: space.block,
    below: space.block,
    {
      block(
        width: 100%,
        below: 0pt,
        stroke: (top: strokes.rule + colors.rule-strong, bottom: strokes.hairline + colors.rule-strong),
        inset: (y: 7pt),
        text(size: 9.6pt, hyphenate: false)[*Algorithm #number:* #title],
      )
      block(
        width: 100%,
        stroke: (bottom: strokes.rule + colors.rule-strong),
        inset: (x: 6pt, y: 10pt),
        {
          show raw.where(block: true): it => block(
            width: 100%,
            {
              set text(font: fonts.mono, size: 8.8pt, hyphenate: false)
              set par(justify: false, leading: 0.72em)
              it.text
            },
          )
          set text(size: 9.2pt)
          set par(justify: false, leading: 0.68em)
          body
        },
      )
    },
  )
}

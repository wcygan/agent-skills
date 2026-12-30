// Publication-grade Typst template supporting three registers:
//   - "whitepaper" (default): modern research-lab technical whitepaper
//   - "preprint":             classic LaTeX / arXiv research paper (1 or 2 columns)
//   - "letter":               formal technical memorandum / letter
//
// Compiles offline with zero external @preview dependencies on Typst 0.14+/0.15+.

#import "tokens.typ": colors, fonts, strokes, space, series-colors, raw-tokens, booktabs, micro-bar, callout, theorem, proof, metric-strip, algorithm

#let whitepaper(
  title: "Untitled Document",
  subtitle: none,
  authors: (),
  date: none,
  doc-id: none,
  to: none,
  from: none,
  subject: none,
  abstract: none,
  keywords: (),
  register: "whitepaper",
  columns: 1,
  paper: "us-letter",
  accent: colors.accent,
  bibliography-style: "ieee",
  bib: none,
  body,
) = {
  let is-preprint = register == "preprint"
  let is-letter = register == "letter"
  let is-two-col = columns == 2

  let body-font = if is-preprint { fonts.serif-preprint } else { fonts.serif-whitepaper }
  let typo = raw-tokens.typography
  let body-size = 1pt * if is-two-col { typo.two_col_body_pt } else if is-preprint { typo.preprint_body_pt } else { typo.body_pt }
  let margin = if is-two-col {
    (x: 0.72in, top: 0.8in, bottom: 0.82in)
  } else {
    // Leaves a 6.1in text block on US Letter, matching single_col_width.
    (x: 1.2in, top: 1.0in, bottom: 1.0in)
  }

  let running-title = if subject != none { subject } else { title }
  let author-names = authors.map(a => if type(a) == dictionary { a.name } else { str(a) })

  set document(
    title: title,
    author: author-names,
  )

  set page(
    paper: paper,
    margin: margin,
    columns: columns,
    header-ascent: 24%,
    footer-descent: 28%,
    header: context {
      if counter(page).get().first() > 1 {
        set text(size: 7.8pt, fill: colors.muted, hyphenate: false)
        block(
          width: 100%,
          stroke: (bottom: strokes.hairline + colors.rule),
          inset: (bottom: 4pt),
          grid(
            columns: (1fr, auto),
            align: (left, right),
            if is-preprint { smallcaps(running-title) } else { running-title },
            if doc-id != none { doc-id } else if date != none { date } else { "" },
          ),
        )
      }
    },
    footer: context {
      set text(size: 8pt, fill: colors.muted, number-width: "tabular")
      let page-num = counter(page).display("1")
      let total-pages = counter(page).final().first()
      if is-preprint {
        align(center, page-num)
      } else {
        block(
          width: 100%,
          stroke: (top: strokes.hairline + colors.rule),
          inset: (top: 4pt),
          grid(
            columns: (1fr, auto),
            align: (left, right),
            if author-names.len() > 0 { author-names.join(", ") } else { "" },
            [Page #page-num of #total-pages],
          ),
        )
      }
    },
  )

  set text(
    font: body-font,
    size: body-size,
    fill: colors.ink,
    lang: "en",
    hyphenate: true,
  )

  set par(
    justify: true,
    leading: if is-two-col { 0.62em } else if is-preprint { 0.68em } else { 0.78em },
    // Indented paragraphs need no extra gap; unindented ones need a visible one.
    spacing: if is-two-col { 0.62em } else if is-preprint { 0.68em } else { space.paragraph },
    first-line-indent: if is-preprint { 1.4em } else { 0pt },
  )

  // Wrapped list items must read as separate items, not one paragraph.
  let item-gap = if is-two-col { 0.75em } else { 0.95em }
  set list(spacing: item-gap, body-indent: 0.6em)
  set enum(spacing: item-gap, body-indent: 0.6em)

  // Figures, tables, and display equations otherwise inherit paragraph spacing.
  let block-gap = if is-two-col { 1.5em } else { space.block }
  show figure: set block(above: block-gap, below: block-gap)
  show math.equation.where(block: true): set block(above: 1.4em, below: 1.4em)
  set figure(gap: 0.9em)
  set place(clearance: block-gap)

  set heading(numbering: if is-letter { none } else if is-two-col { "I.A." } else { "1.1" })

  show heading: it => {
    // Multiples of body size: far from the section above, close to its own text.
    let top-space = body-size * if is-two-col { if it.level == 1 { 1.8 } else { 1.4 } } else if it.level == 1 { space.section.em } else { space.block.em }
    let bot-space = body-size * if is-two-col { 0.8 } else if it.level == 1 { 1.3 } else { 1.1 }
    let h-size = if it.level == 1 {
      if is-two-col { 10.5pt } else { 14pt }
    } else if it.level == 2 {
      if is-two-col { 9.8pt } else { 11.8pt }
    } else {
      body-size
    }
    block(
      sticky: true,
      above: top-space,
      below: bot-space,
      {
        set text(
          size: h-size,
          weight: if is-two-col and it.level == 1 { "semibold" } else { "bold" },
          fill: if not is-preprint and it.level == 1 { colors.ink } else { colors.ink },
          hyphenate: false,
        )
        if is-two-col and it.level == 1 {
          smallcaps(it)
        } else {
          it
        }
      },
    )
  }

  // Slightly scaled monospace so inline code doesn't shout over serif prose.
  show raw.where(block: false): it => text(
    font: fonts.mono,
    size: 0.86em,
    fill: colors.ink,
    it,
  )

  show raw.where(block: true): it => block(
    width: 100%,
    breakable: true,
    fill: colors.surface,
    stroke: (left: 1.5pt + colors.rule),
    inset: (x: 12pt, y: 10pt),
    radius: (right: 1.5pt),
    {
      set text(font: fonts.mono, size: 8.8pt, hyphenate: false)
      set par(justify: false, leading: 0.72em)
      it
    },
  )

  // Academic convention: captions above tables, below figures.
  show figure.where(kind: table): set figure.caption(position: top)
  show figure.caption: it => {
    set text(size: 1pt * if is-two-col { 8.4 } else { typo.caption_pt }, fill: colors.muted)
    set par(justify: true, leading: 0.62em, first-line-indent: 0pt)
    block(
      {
        text(weight: "semibold", fill: colors.ink, it.supplement + [ ] + context it.counter.display(it.numbering) + [. ])
        it.body
      },
    )
  }

  show table: set text(number-width: "tabular")
  show link: set text(fill: if is-preprint { colors.ink } else { accent })
  show bibliography: set text(size: 0.9em)
  show bibliography: set par(leading: 0.66em, spacing: 1em)
  set bibliography(title: "References", style: bibliography-style)

  // Render the document masthead (spans all columns if columns == 2).
  let masthead = {
    set par(justify: false, first-line-indent: 0pt)
    set text(hyphenate: false)

    if is-letter {
      // Formal technical memorandum / letter header
      block(
        width: 100%,
        stroke: (bottom: strokes.rule + colors.rule-strong),
        inset: (bottom: 14pt),
        {
          if doc-id != none {
            text(size: 8pt, weight: "semibold", fill: accent, tracking: 0.04em, upper(doc-id))
            v(10pt, weak: true)
          }
          text(size: 16pt, weight: "bold", fill: colors.ink, title)
          if subtitle != none {
            v(8pt, weak: true)
            text(size: 11pt, fill: colors.muted, subtitle)
          }
          v(16pt, weak: true)
          set text(size: 10pt)
          grid(
            columns: (auto, 1fr),
            column-gutter: 14pt,
            row-gutter: 7pt,
            ..if to != none { (text(weight: "semibold", fill: colors.muted, "To:"), to) } else { () },
            ..if from != none { (text(weight: "semibold", fill: colors.muted, "From:"), from) } else if author-names.len() > 0 { (text(weight: "semibold", fill: colors.muted, "From:"), author-names.join(", ")) } else { () },
            ..if date != none { (text(weight: "semibold", fill: colors.muted, "Date:"), date) } else { () },
            ..if subject != none { (text(weight: "semibold", fill: colors.muted, "Subject:"), subject) } else { () },
          )
        },
      )
      v(20pt, weak: true)
    } else if is-preprint {
      // Classic LaTeX / arXiv / IEEE preprint header
      align(center, {
        if doc-id != none {
          text(size: 8pt, fill: colors.muted, doc-id)
          v(8pt, weak: true)
        }
        block(
          width: 100%,
          stroke: (top: strokes.rule + colors.rule-strong, bottom: strokes.hairline + colors.rule-strong),
          inset: (y: 14pt),
          {
            text(size: if is-two-col { 15pt } else { 16.5pt }, weight: "bold", title)
            if subtitle != none {
              v(9pt, weak: true)
              text(size: 11pt, fill: colors.muted, subtitle)
            }
          },
        )
        if authors.len() > 0 {
          v(14pt, weak: true)
          grid(
            columns: (auto,) * calc.min(authors.len(), 3),
            column-gutter: 28pt,
            row-gutter: 12pt,
            ..authors.map(a => if type(a) == dictionary {
              stack(
                spacing: 5pt,
                text(size: 9.5pt, weight: "semibold", a.name),
                if "affiliation" in a { text(size: 8.2pt, fill: colors.muted, a.affiliation) },
                if "email" in a { text(font: fonts.mono, size: 7.4pt, fill: colors.muted, a.email) },
              )
            } else {
              text(size: 9.5pt, weight: "semibold", str(a))
            }),
          )
        }
        if date != none {
          v(10pt, weak: true)
          text(size: 8.5pt, fill: colors.muted, date)
        }
      })
      if abstract != none {
        v(16pt, weak: true)
        block(
          width: 100%,
          inset: (x: if is-two-col { 0pt } else { 24pt }, y: 6pt),
          {
            set align(left)
            set par(justify: true, leading: 0.64em, first-line-indent: 0pt)
            set text(size: if is-two-col { 9pt } else { 9.6pt }, hyphenate: true)
            [*Abstract* — ] + abstract
            if keywords.len() > 0 {
              v(8pt, weak: true)
              text(size: 8.6pt, fill: colors.muted)[*Keywords:* #keywords.join(" · ")]
            }
          },
        )
      }
      v(20pt, weak: true)
    } else {
      // Modern research-lab whitepaper header
      block(
        width: 100%,
        stroke: (bottom: strokes.rule + accent),
        inset: (bottom: 16pt),
        {
          if doc-id != none or date != none {
            grid(
              columns: (1fr, auto),
              align: (left, right),
              text(size: 8pt, weight: "semibold", fill: accent, tracking: 0.04em, upper(if doc-id != none { doc-id } else { "Technical Whitepaper" })),
              text(size: 8.2pt, fill: colors.muted, if date != none { date } else { "" }),
            )
            v(16pt, weak: true)
          }
          text(size: 22pt, weight: "bold", fill: colors.ink, title)
          if subtitle != none {
            v(11pt, weak: true)
            text(size: 12pt, fill: colors.muted, subtitle)
          }
          if authors.len() > 0 {
            v(16pt, weak: true)
            text(size: 10pt, fill: colors.ink, authors.map(a => if type(a) == dictionary {
              a.name + if "affiliation" in a { " (" + a.affiliation + ")" } else { "" }
            } else { str(a) }).join("  ·  "))
          }
        },
      )
      if abstract != none {
        v(20pt, weak: true)
        callout(title: "Executive Summary", tone: "neutral", {
          set par(justify: true, leading: 0.7em)
          set text(hyphenate: true)
          abstract
        })
      }
      v(20pt, weak: true)
    }
  }

  if is-two-col {
    place(top + center, scope: "parent", float: true, masthead)
  } else {
    masthead
  }

  body

  if bib != none {
    v(space.block, weak: true)
    bib
  }
}

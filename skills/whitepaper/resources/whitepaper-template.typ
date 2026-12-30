// Publication-grade Typst template supporting three registers:
//   - "whitepaper" (default): modern research-lab technical whitepaper
//   - "preprint":             classic LaTeX / arXiv research paper (1 or 2 columns)
//   - "letter":               formal technical memorandum / letter
//
// Compiles offline with zero external @preview dependencies on Typst 0.14+/0.15+.

#import "tokens.typ": colors, fonts, strokes, series-colors, booktabs, micro-bar, callout, theorem, proof, metric-strip, algorithm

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
  let body-size = if is-two-col { 9.2pt } else if is-preprint { 10pt } else { 10.2pt }
  let margin = if is-two-col {
    (x: 0.72in, top: 0.8in, bottom: 0.82in)
  } else if is-letter {
    (x: 1.0in, top: 0.88in, bottom: 0.88in)
  } else {
    (x: 1.05in, top: 0.88in, bottom: 0.88in)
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
    leading: if is-preprint { 0.58em } else { 0.64em },
    spacing: if is-preprint { 0.56em } else { 0.8em },
    first-line-indent: if is-preprint { 1.4em } else { 0pt },
  )

  set heading(numbering: if is-letter { none } else if is-two-col { "I.A." } else { "1.1" })

  show heading: it => {
    let top-space = if it.level == 1 { 1.3em } else { 0.95em }
    let bot-space = if it.level == 1 { 0.55em } else { 0.42em }
    let h-size = if it.level == 1 {
      if is-two-col { 10.2pt } else { 12.2pt }
    } else if it.level == 2 {
      if is-two-col { 9.5pt } else { 10.6pt }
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
    inset: (x: 9pt, y: 7pt),
    radius: (right: 1.5pt),
    {
      set text(font: fonts.mono, size: 8.1pt, hyphenate: false)
      set par(justify: false, leading: 0.55em)
      it
    },
  )

  // Academic convention: captions above tables, below figures.
  show figure.where(kind: table): set figure.caption(position: top)
  show figure.caption: it => {
    set text(size: 8.5pt, fill: colors.muted)
    set par(justify: true, leading: 0.52em, first-line-indent: 0pt)
    block(
      above: 4pt,
      below: 4pt,
      {
        text(weight: "semibold", fill: colors.ink, it.supplement + [ ] + context it.counter.display(it.numbering) + [. ])
        it.body
      },
    )
  }

  show table: set text(number-width: "tabular")
  show link: set text(fill: if is-preprint { colors.ink } else { accent })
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
        inset: (bottom: 8pt),
        {
          if doc-id != none {
            text(size: 8pt, weight: "semibold", fill: accent, tracking: 0.04em, upper(doc-id))
            v(3pt, weak: true)
          }
          text(size: 16pt, weight: "bold", fill: colors.ink, title)
          if subtitle != none {
            v(3pt, weak: true)
            text(size: 10pt, fill: colors.muted, subtitle)
          }
          v(8pt, weak: true)
          set text(size: 8.8pt)
          grid(
            columns: (auto, 1fr),
            column-gutter: 12pt,
            row-gutter: 3.5pt,
            ..if to != none { (text(weight: "semibold", fill: colors.muted, "To:"), to) } else { () },
            ..if from != none { (text(weight: "semibold", fill: colors.muted, "From:"), from) } else if author-names.len() > 0 { (text(weight: "semibold", fill: colors.muted, "From:"), author-names.join(", ")) } else { () },
            ..if date != none { (text(weight: "semibold", fill: colors.muted, "Date:"), date) } else { () },
            ..if subject != none { (text(weight: "semibold", fill: colors.muted, "Subject:"), subject) } else { () },
          )
        },
      )
      v(10pt, weak: true)
    } else if is-preprint {
      // Classic LaTeX / arXiv / IEEE preprint header
      align(center, {
        if doc-id != none {
          text(size: 8pt, fill: colors.muted, doc-id)
          v(4pt, weak: true)
        }
        block(
          width: 100%,
          stroke: (top: strokes.rule + colors.rule-strong, bottom: strokes.hairline + colors.rule-strong),
          inset: (y: 10pt),
          {
            text(size: if is-two-col { 15pt } else { 16.5pt }, weight: "bold", title)
            if subtitle != none {
              v(4pt, weak: true)
              text(size: 10.5pt, fill: colors.muted, subtitle)
            }
          },
        )
        if authors.len() > 0 {
          v(8pt, weak: true)
          grid(
            columns: (auto,) * calc.min(authors.len(), 3),
            column-gutter: 20pt,
            row-gutter: 6pt,
            ..authors.map(a => if type(a) == dictionary {
              stack(
                spacing: 2pt,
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
          v(5pt, weak: true)
          text(size: 8.5pt, fill: colors.muted, date)
        }
      })
      if abstract != none {
        v(9pt, weak: true)
        block(
          width: 100%,
          inset: (x: if is-two-col { 0pt } else { 14pt }, y: 6pt),
          {
            set par(justify: true, leading: 0.54em, first-line-indent: 0pt)
            set text(size: 8.8pt, hyphenate: true)
            [*Abstract* — ] + abstract
            if keywords.len() > 0 {
              v(4pt, weak: true)
              text(size: 8.2pt, fill: colors.muted)[*Keywords:* #keywords.join(" · ")]
            }
          },
        )
      }
      v(10pt, weak: true)
    } else {
      // Modern research-lab whitepaper header
      block(
        width: 100%,
        stroke: (bottom: strokes.rule + accent),
        inset: (bottom: 10pt),
        {
          if doc-id != none or date != none {
            grid(
              columns: (1fr, auto),
              align: (left, right),
              text(size: 8pt, weight: "semibold", fill: accent, tracking: 0.04em, upper(if doc-id != none { doc-id } else { "Technical Whitepaper" })),
              text(size: 8.2pt, fill: colors.muted, if date != none { date } else { "" }),
            )
            v(6pt, weak: true)
          }
          text(size: 18pt, weight: "bold", fill: colors.ink, title)
          if subtitle != none {
            v(7pt, weak: true)
            text(size: 10.6pt, fill: colors.muted, subtitle)
          }
          if authors.len() > 0 {
            v(8pt, weak: true)
            text(size: 9pt, fill: colors.ink, authors.map(a => if type(a) == dictionary {
              a.name + if "affiliation" in a { " (" + a.affiliation + ")" } else { "" }
            } else { str(a) }).join("  ·  "))
          }
        },
      )
      if abstract != none {
        v(9pt, weak: true)
        callout(title: "Executive Summary", tone: "neutral", {
          set par(justify: true, leading: 0.56em)
          set text(hyphenate: true)
          abstract
        })
      }
      v(10pt, weak: true)
    }
  }

  if is-two-col {
    place(top + center, scope: "parent", float: true, masthead)
  } else {
    masthead
  }

  body

  if bib != none {
    v(10pt, weak: true)
    bib
  }
}

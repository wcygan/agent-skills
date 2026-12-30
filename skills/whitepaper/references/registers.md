# Registers

[whitepaper-template.typ](../resources/whitepaper-template.typ) ships three
named registers (plus `columns: 2` for scientific letters). Switch registers by
changing one argument to `#show: whitepaper.with(...)` instead of rewriting
layout boilerplate.

## `whitepaper` (default)

Best for research-lab technical whitepapers, architecture proposals, RFCs, and
monographs read both sequentially and by jumping straight to tables or figures.

- **Typography:** `Libertinus Serif` (fallback `New Computer Modern`), `11pt`,
  unindented paragraphs with `1.2em` spacing and `0.78em` leading.
- **Geometry:** US Letter, `1.2in` side margins (6.1in text block),
  running header from page 2, bottom-rule footer with `Page X of Y`.
- **Masthead:** Accent bottom rule, optional uppercase `doc-id` + date bar,
  left-aligned title/subtitle/authors, and a shaded Executive Summary callout.

```typst
#show: whitepaper.with(
  register: "whitepaper",
  doc-id: "Technical Whitepaper · WP-2026-04",
  title: "Quorum-Paced Replication",
  subtitle: "Bounding Tail Latency Under Asymmetric WAN Jitter",
  authors: ((name: "A. Patel", affiliation: "Systems Group"),),
  date: "December 2026",
  abstract: [One-paragraph executive summary stating the claim and result.],
  bib: bibliography("refs.bib"),
)
```

## `preprint` (`columns: 1`)

Best for arXiv preprints, NeurIPS/SOSP/OSDI-style research papers, and
mathematical notes where readers expect classic LaTeX rhythm.

- **Typography:** `New Computer Modern` (fallback `STIX Two Text`), `10.5pt`,
  indented paragraphs (`1.4em` first-line indent; Typst automatically skips
  indenting the first paragraph after a heading) and tighter `0.68em` leading.
- **Geometry:** Centered double-rule title block, centered author grid with
  affiliations and monospace emails, narrow inset abstract, centered page
  numbers, monochrome links.

## `preprint` with `columns: 2`

Best for IEEE Letters, *Physical Review Letters*-style short notes, and dense
conference papers where every half-page counts.

- **Typography:** `9.5pt` body, Roman small-caps section headings (`I.`, `A.`),
  `0.72in` side margins (`3.35in` per column).
- **Spanning floats:** Use `#figure(placement: top, scope: "parent", ...)` for
  wide tables or multi-panel figures (Typst's equivalent of LaTeX `table*` /
  `figure*`).

```typst
#show: whitepaper.with(
  register: "preprint",
  columns: 2,
  doc-id: "Research Letter · Preprint",
  title: "Quorum-Paced Replication",
  authors: ((name: "A. Patel", affiliation: "Systems Lab", email: "apatel@example.org"),),
  keywords: ("Consensus", "Tail Latency", "Replication"),
  abstract: [Concise abstract spanning both columns.],
  bib: bibliography("refs.bib"),
)
```

## `letter`

Best for formal engineering memos, design reviews, executive letters, and
customer/regulator technical responses that should look crisp without cover
page ceremony.

- **Typography:** `Libertinus Serif`, `11pt`, unnumbered bold headings, clean
  `To / From / Date / Subject` header grid over a strong horizontal rule.
- **Geometry:** `1.2in` horizontal margins and the same open spacing as
  `whitepaper`, with no title page or summary box.

## Checking fonts before overriding

Never guess a system font name—Typst silently falls back to a default font and
only emits a warning. Inspect installed fonts first:

```sh
typst fonts | grep -iE 'libertin|computer modern|stix|charter|palatino|inter|menlo|dejavu'
```

Typst bundles `New Computer Modern`, `New Computer Modern Math`,
`Libertinus Serif`, and `DejaVu Sans Mono`, so the defaults in
[tokens.json](../resources/tokens.json) compile offline on every machine.

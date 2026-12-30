---
name: html-brief
description: Build a clean, light-themed standalone HTML brief, report, comparison, or summary. Use for self-contained web pages to view or print.
license: MIT
metadata:
  author: William Cygan
  kind: procedure
  maintenance: local
---

# Let the reader see the answer on the first screen

Start with the surface. This skill owns **standalone `.html` files** opened in
a browser or printed to PDF. If the task is an inline chat card in T3 Code
(`html_render`) or a Codex chat fragment (`visualize:visualize`), follow that
host surface contract instead. Never mix host CSS variables or dark widget
chrome into a standalone file.

## Structure before styling

Put the conclusion in the first viewport: a concrete headline, a 1–2 sentence
summary of what matters, and the deciding figure or comparison table before
long prose.

- Give each `<figure>` one claim and a takeaway `<figcaption>` that states the
  conclusion rather than the topic.
- Keep paragraphs to 1–3 sentences and constrain prose width to `65ch`. Use
  tables, small multiples, or crisp inline SVG diagrams instead of text walls.
- Keep primary findings, tables, and comparisons expanded by default. Reserve
  `<details data-appendix>` strictly for raw logs, full transcripts, or
  optional dumps.

## Start from the kit and keep the craft floor

Start from [page-template.html](resources/page-template.html). It provides a
zero-CDN, single-file light paper base with `:where()` rules, dual prose/figure
widths, tabular numerals, and clean `@media print` styling.

- Pick a palette swap from [registers](references/registers.md) when the
  subject fits `academic` (monochrome research paper) or `compact` (dense
  tables and contact sheets); otherwise keep the default `paper` register.
- Read [SVG and charts](references/svg-and-charts.md) before writing inline
  SVGs, charts, or canvas code. See [comparison-brief.html](examples/comparison-brief.html)
  for target density and restraint.

Hard bans for standalone briefs:

- **No silent dark mode:** keep `color-scheme: light` and omit
  `@media (prefers-color-scheme: dark)` unless the user explicitly asks for a
  dark theme.
- **No external CDNs by default:** do not import Google Fonts, Tailwind CDN,
  React, or Mermaid CDN unless requested or needed.
- **Quiet ground, one signal:** keep ~90% of the page neutral paper/ink and
  use at most one restrained accent. Never use rainbow callout boxes, nested
  cards, colored left accent bars on rounded cards, `999px` pill overload,
  drop-shadow + hairline mixing, tracked ALL-CAPS eyebrow kickers above every
  heading, `01 / 02 / 03` numbering on non-sequences, or emoji icons.

## Verify in a headless browser before finishing

Run the [HTML checker](scripts/check_html.py) as a black-box CLI (call with
`--help` if needed; do not read its source into context):

```sh
uv run --script scripts/check_html.py FILE.html --shot /tmp/brief-sheet.png
```

Inspect the generated `1200×900` contact sheet PNG with fresh eyes for density,
alignment, contrast, and clipping. Fix every confirmed finding and re-run until
it exits `0`. If a headless browser cannot launch, run `--static-only` and
state clearly which rendered checks did not run.

Nearby skills, each at `../<name>/SKILL.md`: `$whitepaper` for typeset Typst
PDFs, `$distill` for long interactive teaching articles, `$present` for
standalone diagrams, decks, or storyboards, and `$web-design` for interactive
web applications.

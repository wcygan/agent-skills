---
name: whitepaper
description: Build publication-grade Typst whitepapers, research papers, and technical letters with matching vector figures. Use for typeset PDFs.
license: MIT
metadata:
  author: William Cygan
  kind: procedure
  maintenance: local
---

# Make the argument hold up in print and at a glance

This skill owns **typeset Typst (`.typ`) documents compiled to PDF**—technical
whitepapers, academic preprints, two-column research letters, and formal
technical memoranda. For standalone web/print HTML pages, use `$html-brief`
instead.

## Pick a register and start from the hardest content

Start from [whitepaper-template.typ](resources/whitepaper-template.typ) and
[tokens.json](resources/tokens.json). They compile offline on Typst 0.14+/0.15+
with zero external packages and share one palette, type scale, and geometry
across prose, tables, and figures.

- Pick the document register from [registers](references/registers.md):
  `whitepaper` (default editorial monograph), `preprint` (classic 1- or 2-col
  LaTeX-style paper), or `letter` (compact technical memo).
- Lay out the most demanding content first—the widest table, longest code or
  algorithm block, densest equation, and primary figure—so measure, captions,
  and breaks hold up before polishing the title block.
- Keep one source of truth for numbers: put benchmark or table data in
  `data/*.json` or `data/*.csv` and read it with Typst's native `json()` /
  `csv()` so inline prose, tables, and figures cannot contradict each other.

## Keep the craft floor

- **Booktabs tables and tabular numerals:** use `stroke: none` with top, mid,
  and bottom `table.hline` rules (via `#booktabs`), `number-width: "tabular"`,
  right-aligned numbers, and captions **above** tables and **below** figures.
- **No silent typography defects:** wrap headings in `block(sticky: true)`,
  disable hyphenation on titles, table headers, and metadata, set
  `justify: false` on code blocks, and scale inline monospace to `~0.86em`.
- **Quiet ground, one signal:** keep ~90% of the page neutral white and ink,
  with at most one restrained accent. Never use vertical table cages, rainbow
  callout boxes, unverified font names (check `typst fonts` first), or
  scaled-down raster screenshots where vector figures belong.
- **Version hygiene:** check [Typst pitfalls](references/typst-pitfalls.md)
  before writing `curve`, `context`, two-column floats, or bibliographies.

## Give the page room

Cramped pages come from fitting the text to a page count. Let the content set
the length, and spend the extra space on separation.

- Keep the template's type size, leading, margins, and gaps. Don't override
  them with `#set text`, `#set par`, smaller table insets, or negative `v()` to
  save a page.
- When the user sets a page limit, meet it by cutting words, merging repeated
  points, or moving detail to an appendix. If the content still doesn't fit at
  the default spacing, tell the user what you would cut or how many pages it
  needs.
- Space should show structure: least within an item, more between paragraphs,
  more around a figure or table, most before a section. Use the `space` values
  in [tokens.typ](resources/tokens.typ) for custom blocks.
- Fill gaps at the foot of a page by moving content, not by squeezing it. Give
  tall tables and charts `placement: auto` so prose flows into the space, or
  make a cramped figure taller.
- Avoid long runs of full-width prose, stacked boxes, and paragraph-length table
  cells. They look dense at any spacing. Split them or cut them.

## Build visualizations that match the page

Read [visualizations](references/visualizations.md) before adding charts or
diagrams. Every figure must share [tokens.json](resources/tokens.json), render
at **1:1 target column width** (never shrink a 12-inch plot to fit a 6-inch
page), label key series directly when there are ≤5 series, and state its
takeaway, units, and sample size in the caption.

- **Tier 1 (data plots):** `@preview/lilaq` or native Typst vector charts reading
  the same JSON/CSV data file.
- **Tier 2 (diagrams):** `@preview/fletcher` for node-and-edge flows/state
  machines; `@preview/cetz` or native `curve` for custom schematics.
- **Tier 3 (heavy stats / large graphs):** Python (using
  [figure_style.py](resources/figure_style.py)) or D2/Graphviz exporting vector
  SVG/PDF at exact column width.
- **Tier 4 (micro-visuals):** inline `#micro-bar` strips and `#metric-strip`
  blocks inside booktabs tables.

See [quorum-whitepaper.typ](examples/quorum-whitepaper.typ) for a complete
offline reference with data-driven tables, vector charts, diagrams, equations,
and citations.

## Verify the rendered PDF before finishing

A clean `typst compile` proves almost nothing—clipped tables, hyphenated
headers, half-empty pages, and font fallbacks compile with exit code `0`.
Run [check_whitepaper.py](scripts/check_whitepaper.py) as a black-box CLI
(pass `--help` if needed; do not read its source into context):

```sh
uv run --script scripts/check_whitepaper.py FILE.typ --sheet /tmp/whitepaper-sheet.png
```

Inspect the rendered page contact sheet PNG (and individual pages for dense
tables or figures) for crowding, uneven gaps, alignment, clipping, awkward page breaks, and grayscale
readability. Fix confirmed findings and re-run until it exits `0`. If `typst`
is unavailable, run `--static-only` and state clearly which compiled and visual
checks did not run.

Nearby skills, each at `../<name>/SKILL.md`: `$html-brief` for standalone HTML
briefs, `$data-visualization` for statistical and chart accuracy, `$present`
for standalone diagrams and decks, `$visual-audit` for visual review, and
`$write` for prose.

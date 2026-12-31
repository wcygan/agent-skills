# Typst 0.14 / 0.15+ Pitfalls

High-frequency mistakes models make when writing modern Typst (0.14–0.15+),
especially when carrying over LaTeX habits or older Typst 0.11/0.12 examples.

## Deprecated APIs to avoid

| Legacy (avoid) | Modern Typst 0.14/0.15+ |
| --- | --- |
| `#path((0pt, 0pt), (10pt, 5pt))` | `#curve(curve.move((0pt, 0pt)), curve.line((10pt, 5pt)))` |
| `locate(loc => counter(page).at(loc))` | `context counter(page).get()` |
| `state("x").display()` | `context state("x").get()` |
| `counter(page).display()` at top level | `context counter(page).display("1")` |
| `style(styles => measure(body, styles))` | `context measure(body)` |

## Layout and pagination traps

- **Orphaned headings:** Typst headings can occasionally separate from complex
  following blocks unless wrapped in `block(sticky: true, ...)` inside
  `#show heading`. The included template handles this automatically.
- **Unbreakable long tables:** Wrapping a multi-page table inside a `#figure`
  makes it non-breakable by default (`#show figure: set block(breakable: true)`
  if you intentionally want a table figure to split across pages, and always use
  `table.header(...)` so headers repeat cleanly).
- **Two-column spanning floats:** Replace LaTeX's `table*` / `figure*` with
  `#figure(placement: top, scope: "parent", ...)`. Never use bare `place(...)`
  without `float: true` for body figures, or prose will flow over the figure.
- **Rule spacing on headers/footers:** Prefer
  `block(stroke: (bottom: 0.45pt + gray), inset: (bottom: 4pt), ...)` over
  drawing a manual `#line()` plus negative `#v()`—the block approach never
  collides with descenders or ascenders.
- **Sparse trailing orphan page:** A 2–4 line spillover onto a final page looks
  unfinished. Cut verbose phrasing, or float a figure so prose fills an earlier
  gap. Don't shrink type or spacing across the document to pull the lines back.
- **Gap before a tall figure:** A table or chart that doesn't fit moves to the
  next page and leaves a hole. Give it `placement: auto` so later prose fills it.
- **Weak spacing that does nothing:** `v(4pt, weak: true)` between two lines of
  text collapses into the larger paragraph gap. Use a value above the current
  leading. Adjacent `block`s also get paragraph spacing unless you set
  `above` / `below`.

## Tables, labels, and citations

- **Captions above tables, below figures:** Set
  `#show figure.where(kind: table): set figure.caption(position: top)` once in
  the template; Typst puts figure captions below by default.
- **Math subscripts followed by parentheses:** In Typst math mode, `$L_i(t)$`
  attaches `i(t)` together as the subscript ($L_{i(t)}$). Insert a space
  (`$L_i (t)$`) to get $L_i(t)$.
- **Avoid doubled supplements:** Typst's `@fig-latency` automatically expands to
  `Figure 1` (and `@tab-bench` to `Table 1`). Write `As shown in @fig-latency`,
  **not** `As shown in Figure @fig-latency` (which prints `Figure Figure 1`).
- **Hyphenated table headers:** Disable hyphenation (`hyphenate: false`) inside
  `table.header`, author strips, and titles so words like `Throughput` or
  `Latency` never split mid-header.
- **BibTeX / Hayagriva quirks:** Typst reads both `.bib` (BibTeX/BibLaTeX) and
  `.yml` (Hayagriva) natively via `#bibliography("refs.bib", style: "ieee")`.
  Always quote titles with acronyms in `{...}` inside `.bib` (`{WAN}`, `{TCP}`)
  so IEEE sentence-casing preserves capitalization.

## Fonts and packages

- **Silent font fallback and missing-fallback warnings:** Typst does not fail
  with a non-zero exit code when a font is missing—it warns on *every* missing
  family in a fallback list and substitutes another face. Stick to Typst's
  universally embedded fonts (`Libertinus Serif`, `New Computer Modern`,
  `New Computer Modern Math`, `DejaVu Sans Mono`) unless you verified extra
  faces with `typst fonts`. Treat any `unknown font family` warning as a defect.
- **Typst 0.15 introspection CLI:** `typst query` is deprecated in Typst 0.15+;
  prefer `typst eval 'query(figure)' --in doc.typ`.
- **Pin `@preview` versions:** Always specify `@preview/pkg:x.y.z`. Remember
  that first-time `@preview` imports fetch from the Typst Universe registry, so
  verify whether the environment is offline before depending on third-party
  packages.
- **Project `--root` for parent imports:** If a document in `examples/` imports
  `../resources/whitepaper-template.typ`, pass `--root ..` (or the repo root)
  to `typst compile`; Typst forbids escaping `--root` for security.
- **Paths inside imported templates:** Calling `bibliography("refs.bib")` or
  `image("fig.svg")` inside a helper function in `resources/template.typ`
  resolves relative to `resources/`, not the calling document. Pass the
  constructed content (`bib: bibliography("refs.bib")`) from the caller file.
- **No backslashes in Typst 0.15+ paths:** Typst 0.15 raises a hard compile
  error on `\` in `#import`, `#image`, `#json`, or `#bibliography` paths—always
  use forward slashes (`/`), even on Windows.
- **Embedded `.pdf` figures under strict PDF/A-3 or PDF/UA-1:** Typst 0.14+
  renders external vector `#image("fig.pdf")` cleanly for standard PDFs, but
  forbids embedded PDF images when `--pdf-standard` targets strict PDF/A-3 or
  PDF/UA-1 compliance; export `.svg` (`svg.fonttype = "none"`) for those builds.
- **`subpar:0.2.2` paired with `#show: lq.layout`:** When placing Lilaq plots
  inside `@preview/subpar:0.2.2` subfigure grids, set `columns: (auto, auto)`
  rather than `(1fr, 1fr)` so Lilaq's layout pass can measure and synchronize
  inner plot spines instead of misaligning axes.

---
name: distill
description: Write a Distill-style interactive web article that teaches a complex idea through prose, margin notes, and inline visuals. Use for long-form technical explainers, tutorials, or research articles modeled on distill.pub. Don't use for standalone diagrams (use visual-explainer) or quick decision summaries (use brief).
license: MIT
metadata:
  author: William Cygan
  kind: procedure
  maintenance: local
---

# Distill

What should the reader be able to see, predict, or explain by the end?
Use prose, margin notes, math, and inline figures to build that understanding.

For a new article, copy the [article template](resources/article-template.html).
It supplies the grid, contents, and popovers. The checker relies on its
landmark and trigger names. When editing an article, preserve the existing
structure where it works.

## Build intuition before formalism

- **Open with the phenomenon.** Use the title, deck, and a concrete example
  or visual to show what is at stake before introducing formal definitions.
- **Step one idea at a time.** Introduce a single building block or variable
  before combining parts. Earn equations after the intuition is in place, then
  annotate or color-link their terms so no symbol sits unexplained.
- **Keep the main column flowing.** Offload brief caveats and translations to
  right-margin `<aside>` notes, technical digressions to hover `<d-footnote>`
  entries, and long derivations to shaded optional boxes.
- **State where the model breaks.** Put limitations where they affect what
  the reader can infer.

## Let the grid and palette stay quiet

The Distill template uses a white page, system sans-serif type, shades of
black, hairline rules, and a responsive 14-track CSS Grid.

- Keep prose in the comfortable reading column (`l-body`), side notes in
  `l-gutter`, and step diagrams out to `l-body-outset`, `l-page`, or a
  full-bleed `l-screen shaded-figure` band only when the visual earns the room.
- Keep figures mostly neutral ink and paper. Carry one or two purposeful accent
  hues identically across prose, equations, and SVG labels so readers never hunt
  for a detached legend.
- Use the actual author or site identity in the header. Avoid implying that
  *Distill* published the article.

## Earn every interaction

Let the reader test a prediction. A draggable point can reveal sensitivity
to a parameter. Linked highlighting can connect an equation to a curve.
Static comparisons help readers see multiple states at once.

- Render an illuminating default state before any click, so skimmers, mobile
  readers, and printouts still get the lesson.
- Give each control a purpose. Presets can help readers find revealing cases.
- Choose whatever implementation fits the subject (inline SVG, Canvas, vanilla
  JS, precomputed frames, or optional KaTeX). Favor a single self-contained HTML
  file when the article should travel offline.

## Check the rendered article

Inspect the finished page at desktop and mobile widths, test hover footnotes and
citations, and exercise every interactive control. Verify that equations, margin
notes, and wide figures stay legible without sideways scrolling. For animated
figures, watch the motion between keyframes and compare intermediate states
with the process or equation they depict.

Run the [article checker](scripts/check_article.py) (see `--help`). Fix
confirmed problems and explain any findings you dismiss. If the checker
can't launch a browser, run `--static-only` and try another available
renderer. Report any checks that remain incomplete and why.

The [worked example](examples/exponential-moving-averages.html) shows how
the pieces fit together. Consult the guides for details on the
[design system](references/design-system.md),
[components and layout](references/components-and-layout.md), or
[editorial craft](references/editorial-craft.md).

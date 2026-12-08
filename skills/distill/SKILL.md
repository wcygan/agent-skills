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

Pay off the reader’s interpretive work up front. A Distill-style article turns a
hard concept into a calm, web-native reading experience where prose, margin
notes, math, and inline figures carry one argument together.

## Build intuition before formalism

Start from what the reader should be able to see, predict, or reason through by
the end.

- **Open with the phenomenon.** Pair a declarative title and a one-sentence deck
  with a concrete example, mystery, or visual teaser so the reader sees what is
  at stake before meeting formal definitions.
- **Step one idea at a time.** Introduce a single building block or variable
  before combining parts. Earn equations after the intuition is in place, then
  annotate or color-link their terms so no symbol sits unexplained.
- **Keep the main column flowing.** Offload brief caveats and translations to
  right-margin `<aside>` notes, technical digressions to hover `<d-footnote>`
  entries, and long derivations to shaded optional boxes.
- **State where the model breaks.** Close with caveats, failure modes, or open
  questions so the explanation stays honest.

## Let the grid and palette stay quiet

Distill’s visual clarity comes from restraint: a white page, system sans-serif
type, black-alpha ink hierarchy, hairline rules, and a 14-track CSS Grid that
changes width with the reader’s mode.

- Keep prose in the comfortable reading column (`l-body`), side notes in
  `l-gutter`, and step diagrams out to `l-body-outset`, `l-page`, or a
  full-bleed `l-screen shaded-figure` band only when the visual earns the room.
- Keep figures mostly neutral ink and paper. Carry one or two purposeful accent
  hues identically across prose, equations, and SVG labels so readers never hunt
  for a detached legend.
- Put your own site or author mark in the header rather than claiming
  publication in *Distill*.

## Earn every interaction

Well-crafted static diagrams and small-multiple strips often teach better than
animation. Reach for interactivity when direct manipulation, parameter
sensitivity, or linked hover-highlighting genuinely reduces cognitive load.

- Render an illuminating default state before any click, so skimmers, mobile
  readers, and printouts still get the lesson.
- Expose only the 1–3 high-leverage controls that matter—preferring direct
  manipulation on the figure and curated presets over form chrome.
- Choose whatever implementation fits the subject (inline SVG, Canvas, vanilla
  JS, precomputed frames, or optional KaTeX). Favor a single self-contained HTML
  file when the article should travel offline.

## Check the rendered article

Inspect the finished page at desktop and mobile widths, test hover footnotes and
citations, and exercise every interactive control. Verify that equations, margin
notes, and wide figures stay legible without sideways scrolling.

The article is done when that inspection is clean and the
[article checker](scripts/check_article.py) reports no findings. Run it with
`--help` rather than reading its source. If a finding is wrong for this
article, keep your design and say why in your reply.

Start by copying the [article template](resources/article-template.html) and
editing the copy rather than retyping it: about 1,700 of its 1,900 lines are
the grid, popover, and contents styles and script, and the checker finds
landmarks and popover triggers by the template's names. The
[worked example](examples/exponential-moving-averages.html) (86 KB) shows the
standard to aim for. Consult the guides when you need exact details on the
[design system](references/design-system.md),
[components and layout](references/components-and-layout.md), or
[editorial craft](references/editorial-craft.md).

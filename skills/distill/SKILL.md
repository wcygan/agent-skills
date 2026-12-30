---
name: distill
description: Teach a technical idea as an interactive web article. Use for long explanations with inline experiments, figures, and margin notes.
license: MIT
metadata:
  author: William Cygan
  kind: procedure
  maintenance: local
---

# What will the reader be able to predict?

Give the reader a small experiment that changes how they see the subject.
Start with a phenomenon they can recognize and a question worth getting
wrong. Find a case where two plausible explanations predict different
outcomes. Let the reader see which one survives.

For example, a smoother can start at the right level and still trail a
sudden change. Move the jump earlier or later. Which part of the tracking
error is caused by the starting value? What remains after it fades?

## Build the explanation around the discovery

Make the central idea visible before the first click. A reader on paper
should still learn from the initial figure. Use controls to let a curious
reader change the evidence. Sometimes two traces side by side explain
more than a slider.

Let the prose, labels, and equations refer to the same things in the same
colors. Give symbols meaning through the example. Put optional detail in
the margin or a footnote. Keep assumptions that could reverse the conclusion
beside the claim. Give readers a fresh case they can now reason through.

For a new article, start with the [article template](resources/article-template.html).
It supplies the responsive grid, contents, and popovers. Preserve the landmarks
and trigger names the checker uses. When editing, keep working structure.
Use the actual author or site identity. Favor self-contained HTML for offline
reading.

The [worked example](examples/exponential-moving-averages.html) shows the
style in use. Consult the [design system](references/design-system.md) for
the grid and palette, [components and layout](references/components-and-layout.md)
for implementation, or [editorial craft](references/editorial-craft.md)
for ways to sequence an explanation.

## Try to make the article contradict itself

Choose settings where a caption or intuitive rule might fail. Check a
plotted value against an independent calculation or the underlying data.
Watch intermediate states of animations. If the figure tells a different
story, correct the explanation or computation and replay that case.

Run the [article checker](scripts/check_article.py) with the finished file
(see `--help`). Inspect desktop and mobile layouts, including the squeeze at
1100px. Exercise controls, footnotes, and citations. Check that labels and
equations remain legible without sideways scrolling. The checker cannot
judge the lesson or verify the math.

Fix confirmed problems and explain any findings you dismiss. If the browser
cannot launch, run `--static-only` and try another available renderer.
Report any checks that remain incomplete and why.

Nearby skills, each at `../<name>/SKILL.md`: `$html-brief` for concise
standalone HTML briefs, reports, and comparisons.

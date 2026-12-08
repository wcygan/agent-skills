---
name: visual-explainer
description: Explain a system, change, or dataset with a simple visual. Use when someone wants to see how something works, what changed, or why it matters.
license: MIT
---

# Visual explainer

What should the reader be able to explain or decide after looking? Give each
visual one clear job. Choose a form that makes the answer easy to see.

## Lead with the finding

When the evidence supports a conclusion, put it in the headline. Be concrete.
“Replay p95 fell from 110 to 30 ms” names the operation, metric, and magnitude.
For a process, a plain sentence about what happens can do the same work.

Give an unfamiliar reader enough context to understand why it matters. To
explain a scheduling change, show the usual rhythm so the gap stands out.
In a longer explanation, it can help to show what changed first, then its
impact, with detailed evidence available to readers who want to dig deeper.

Let the question shape the picture. If readers care how much each wait
changed, plotting paired differences around zero makes even small slowdowns
visible. If they care how many waits met a target, show the distribution
and label the count at the threshold. Preserve uncertainty and mixed results.

## Start with a quiet, precise design

Use the look developed for [Nemo](https://github.com/nu-sync/nemo/pull/63)
as the default across subjects.

- Start with white space, near-black text, a clean sans serif such as Avenir
  Next or the system font, and light guides. Give the headline clear weight.
- Reserve a strong blue for what deserves attention. In comparisons, a muted
  gray baseline works well. Make the distinction readable without color.
- Put short labels where the eye needs them. If the gap between two lines
  is the finding, try shading the relevant region and writing the measured
  difference inside it. Keep axes sparse, with familiar units and intervals.
- In diagrams, use alignment to show what stays the same. For example, trace
  a retry through a service in blue while keeping the shared path visible.

Adapt the style to the medium, subject, and requested look. A map may need
several colors. A spatial explanation may work best as an illustration.
The [gallery](examples/index.html) offers ideas for showing relationships.
Borrow its forms rather than its colors, which predate this look. Feel free
to invent a better way to show this one.

## Check what comes through

Render at the intended size. If neither the request nor the medium fixes a
width, say in your reply which widths you checked. Type drawn at 15px on a
720-unit canvas is 10px on a 480px phone, so a figure that must read there
needs its own check.

Cover the headline. Can you see the relationship it describes? Hide the
surrounding prose. Can a newcomer tell what the marks mean? Check the labels,
scale, and emphasis against the evidence.

When exploring alternatives, show rendered examples with the actual content
and explain which you recommend. If none land, reconsider the question or
comparison. Once a direction works, preserve what the user liked and vary
the part still in doubt.

For SVG, the [drawing guide](references/building-svg-figures.md),
[common mistakes](references/drawn-figures.md), and
[figure checker](scripts/check_figure.py) can help with layout and legibility.

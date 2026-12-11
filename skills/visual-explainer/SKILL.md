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

Follow the requested look and the conventions of the medium. When the style
is open, start with the look developed for [Nemo](https://github.com/nu-sync/nemo/pull/63).

- Start with white space, near-black text, a clean sans serif such as Avenir
  Next or the system font, and light guides. Give the headline clear weight.
- Reserve a strong blue for what deserves attention. In comparisons, a muted
  gray baseline works well. Make the distinction readable without color.
- Put short labels where the eye needs them. If the gap between two lines
  is the finding, try shading the relevant region and writing the measured
  difference inside it. Keep axes sparse, with familiar units and intervals.
- In diagrams, use alignment to show what stays the same. For example, trace
  a retry through a service in blue while keeping the shared path visible.

The [gallery](examples/index.html) offers ideas for showing relationships.
Its colors predate this look.

## Check what comes through

Render at the intended size. When the destination is uncertain, check likely
viewing widths and flag any limits on legibility. Type drawn at 15px on a
720-unit canvas is 10px on a 480px phone.

Cover the headline. Can you see the relationship it describes? Hide the
surrounding prose. Can a newcomer tell what the marks mean? Check the labels,
scale, and emphasis against the evidence.

For an animation, decide what changes and what stays fixed. Watch the
transition for misleading intermediate states. For example, a step change
in a counter should never appear to pass through fractional values.

When asked for alternatives, show rendered examples with the actual content
and explain which you recommend. If none land, reconsider the question or
comparison. Once a direction works, preserve what the user liked and vary
the part still in doubt.

For SVG, the [drawing guide](references/building-svg-figures.md),
[common mistakes](references/drawn-figures.md), and
[figure checker](scripts/check_figure.py) can help with layout and legibility.

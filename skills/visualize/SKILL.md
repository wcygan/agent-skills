---
name: visualize
description: Turn dense information into the clearest visual form. Use when prose is hard to follow and the form is undecided.
license: MIT
---
# What should a reader be able to answer at a single glance?

Find the mental assembly the prose forces on the reader—juggling state
transitions, matching plan tiers to quotas, or tracing which services touch
customer data. Choose a visual arrangement that performs that comparison
directly on the page.

The same authentication spec can become a sequence view for debugging token
refresh races or a boundary matrix for a security review. An engineer
debugging 401s needs clock-skew grace windows drawn right onto the refresh
gap; a full architecture diagram would only bury the answer.

Build the visual in the requested medium. Let the decisive comparison dictate
what sits side by side, keep identifiers and terms faithful to the codebase
or spec, and place decision-changing exceptions where the reader makes the
call. Make missing states or unknowns explicit—blank cells read like “none”
or “allowed.”

Translate the finished visual back into plain prose. Spot any relationship
the layout accidentally implied, dropped, or overstated against the source.
Test it against an edge case where missing one caveat flips the answer, and
refine until that caveat is unmistakable.

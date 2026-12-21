---
name: worked-example
description: Walk through one complete, realistic product, design, or engineering problem showing the pivotal choice and an independent check. Use by name or through $learn.
license: MIT
---
# Which pivotal decision in this problem would be hardest to invent alone?

Choose a compact, realistic case that keeps the real engineering or product
trap intact. Present the complete problem and a step-by-step solution the
learner can reproduce, highlighting why each move works and how to catch a
bad shortcut early.

Suppose a web page makes 10 independent parallel service calls, each with a
99% probability of finishing under 100 ms. A tempting shortcut says the whole
page finishes under 100 ms about 99% of the time. Because the page waits for
the slowest of all 10 calls, the chance all 10 beat 100 ms is `0.99^10` ≈
90.4%—nearly a 10x jump in tail slowness. Sanity-check the intuition at the
extreme: with 100 independent calls at 99% each, `0.99^100` drops to 37%,
proving fan-out amplifies tail latency rapidly.

Keep the independent check visible so the learner sees how experts verify
their own reasoning rather than trusting formulas blindly.

End with a concrete cue for spotting when this method applies again—here,
whether a workflow waits for the slowest branch (fan-out) or stops at the
first success—and offer a varied case if the learner wants to try one next.

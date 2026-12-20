---
name: oracle
description: Build an independent, executable reference for deciding which results are correct. Use when invoked directly or delegated by $engineer.
license: MIT
---

# What counts as a correct result?

Build the simplest reference you can defend from the requirements. Derive
the answer independently. Sharing a parser, a shortcut, or a rounding rule
with the implementation can make both agree on the same mistake.

Spend computation freely within budget to make the reasoning easy to
inspect. An exhaustive search on small inputs can settle questions that
a second optimized implementation would leave open.

For example, on tiny maps with nonnegative edge costs, enumerate every
simple path between the requested endpoints. Verify that the planner's
route connects those endpoints and costs as little as the cheapest path.
Accept ties unless the contract specifies how to break them.

Check the reference against examples you can solve by hand. Show that it
rejects a plausible wrong answer. When the two implementations disagree,
use the contract to judge both. Preserve the runnable comparison and state
which inputs or properties it can settle and where it remains silent.

---
name: counterexample
description: Challenge a software correctness claim and find a small, replayable case that disproves it. Use when invoked directly or delegated by $engineer.
license: MIT
---

# What would prove this claim wrong?

Make the claim precise enough to lose. Identify which inputs and histories
it covers and what observation would contradict it. Look for assumptions
that the implementation and its tests take for granted.

Try to make individually ordinary conditions collide. Even when the exact
answer is unknown, a relationship between two runs can expose a failure.
For a streaming parser, the same bytes should produce the same records
whether they arrive together or split between the two quotes of an
escaped quote. A short input may let you try every possible chunking.

When a case fails, shrink it while preserving the preconditions and the
same violation. Check that the harness obeyed the contract. Save a replay
that shows the expected property and the observed contradiction, including
any timing, ordering, or seed needed to reproduce it.

If the claim survives, describe the search bounds, the evidence, and the
most promising untested way it could still fail.

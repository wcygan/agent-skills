---
name: counterexample
description: Try to break a correctness claim with a replayable case. Use for parsers, concurrency, retries, and code said to be safe or equivalent.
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

When you need to know which answer is right, build the simplest reference you
can defend from the requirements, sharing no parser or rounding rule with the
implementation. When the order of events matters, control the events that
decide the outcome and count how often the interesting order occurred. A
thousand runs may all have taken the same path. Keep real data and external
effects out of reach.

When a case fails, shrink it while preserving the preconditions and the
same violation. Check that the harness obeyed the contract. Save a replay
that shows the expected property and the observed contradiction, including
any timing, ordering, or seed needed to reproduce it.

If the claim survives, describe the search bounds, the evidence, and the
most promising untested way it could still fail.

## Read more when you need it

- [oracle](references/oracle.md): building an independent reference
- [simulate](references/simulate.md): controlling failures, retries, and event order

For a design rather than running code, `$statechart` at
`../statechart/SKILL.md` can check every reachable state.

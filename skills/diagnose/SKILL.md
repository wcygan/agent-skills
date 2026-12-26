---
name: diagnose
description: Find the misunderstanding behind a learner's repeated mistakes. Use when practice or explanation is not fixing the error.
license: MIT
---
# Which exact misunderstanding explains this mistake?

Inspect what the learner actually wrote, drew, or decided alongside what
they want to do unaided. Find the first choice that does not follow from the
rest of their work—a single wrong answer often fits several rival mental
models.

An engineer writes `await Promise.all(items.map(updateRow))` and believes
the updates execute sequentially in array order. Did they misunderstand how
`Promise.all` schedules async calls, or do they assume the database serializes
writes per connection? Show two short traces where the second item finishes
before the first on a pooled connection. Their prediction immediately tells
you which model needs work.

Use the smallest diagnostic probe that changes what you teach next; existing
code, reviews, or PR diffs may already contain it. When reviewing submitted
work, state what the artifact establishes and what one follow-up would clear
up any remaining ambiguity.

Report what the learner already handles reliably, the strongest explanation
for the gap, one focused next move to practice, and what a fresh attempt
should look like if your diagnosis holds.

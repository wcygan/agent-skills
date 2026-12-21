---
name: curriculum
description: Design a milestone-based onboarding or skill-building path around real product, design, or engineering tasks and available time. Use by name or through $learn.
license: MIT
---
# What real work should the learner be able to ship independently at the end?

Start from a concrete target performance and its real environment—such as
shipping a safe schema migration, debugging production traces, or auditing a
new UI flow—and work backward from the decisions that make it hard. Use
existing work to locate where the learner already stands so prerequisites
they already know get skipped.

Suppose a frontend engineer needs to own backend API changes in two weeks.
An early milestone could be adding one validated endpoint with an integration
test that fails on an invalid payload and passes on a valid one, before
touching auth middleware or database migrations. Comparing what breaks when
validation moves to the boundary teaches contract thinking faster than reading
twenty pages of framework docs.

Fit the sequence to the learner's real time, repo, and tools, giving them a
concrete first exercise they can run today. For every milestone, specify the
artifact they will build or critique, how to verify it independently, and
how to adapt if it proves too easy or too steep.

Reserve the final stretch for an unfamiliar end-to-end task with only normal
production references. If the timeline is tight, state clearly what fits and
what stays out of scope.

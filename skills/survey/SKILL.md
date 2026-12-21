---
name: survey
description: Map a technical ecosystem, architecture space, or product category by core questions, competing approaches, evidence, and open tradeoffs. Use by name or through $investigate.
license: MIT
---
# What map lets a team choose a starting direction without blind spots?

Clarify the team's product or engineering goal and set clear scope bounds.
Organize the survey around axes that actually change architecture or buying
decisions—consistency model, operational burden, latency profile, ecosystem
maturity, licensing—not vendor marketing labels. Search across neighboring
vocabularies that solve the same problem under different names.

A survey of local-first web sync engines might open with how each handles
offline edits and conflict resolution: CRDTs, server-authoritative mutation
queues, or snapshot-and-rebase sync. Now test each category against
row-level authorization and schema migrations—which approaches stay clean
and where do the hard tradeoffs surface?

Inspect representative primary work (docs, source, benchmarks, real postmortems)
for each approach. Show what each family excels at, what constraints it
assumes, where comparisons mislead, and notable hybrids that cross categories.

Deliver a decision-ready map with vetted entry points for each approach,
live unresolved debates, explicit coverage limits, and the survey date
whenever fast-moving releases or pricing affect relevance.

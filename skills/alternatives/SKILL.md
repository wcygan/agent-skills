---
name: alternatives
description: Expand a narrow build-or-buy, feature, or architecture choice into genuinely distinct, feasible options. Use by name or through $product.
license: MIT
---
# What viable path is missing from the table?

Find the assumption shared by every option currently being debated. Does the
team assume it must build the full engine in-house, support every legacy plan
on day one, or solve synchronous and batch cases with one pipeline? Hold the
real user and reliability requirements fixed while varying the mechanism.

A team debating whether to build a custom search index or pay for a hosted
cluster assumes search needs sub-50 ms fuzzy matching across every tenant.
Postgres trigram search might handle 95% of accounts cleanly, while a
client-side index handles single-workspace filtering with zero backend load.
Each option trades away a different constraint.

Keep the current setup in the set whenever it remains viable. Give unfamiliar
options the same scrutiny as familiar ones: who must maintain it, what
migration or vendor limits apply, and what condition rules it out.

Cut cosmetic variations. Leave a shortlist of genuinely distinct options and
the fastest check or spike that tells whether the strongest newcomer belongs
on the shortlist.

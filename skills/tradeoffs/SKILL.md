---
name: tradeoffs
description: Compare feasible product, design, or architecture options against stated priorities and show what each gain costs and who bears it. Use by name or through $product.
license: MIT
---
# What does each option give up, and who pays for it?

State the non-negotiable requirements every candidate must clear first.
Compare the survivors on equal terms—including keeping the current system
when viable. Watch for one benefit counted twice under different names
(such as “simpler code” and “faster onboarding” for the same deletion).

Adding optimistic UI updates makes task edits feel instant for active users,
while pushing conflict resolution and rollback edge cases onto engineering
and risking confusing reverts on flaky mobile connections. Measuring only
median interaction speed hides the cost paid by offline users and on-call
maintainers.

Show decisive differences in concrete units people can judge: latency, error
risk, engineering weeks, ongoing maintenance, user friction, or dollars.
Name who gains, who pays, and when the cost shows up. Highlight any option
that improves a priority without degrading another.

State which option fits the user's priorities, why the strongest runner-up
loses, and where an unstated value judgment would flip the recommendation.
Use numeric weights only when they reflect real, explicit priorities.

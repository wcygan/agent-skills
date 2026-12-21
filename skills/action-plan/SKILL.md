---
name: action-plan
description: Turn a release, launch, migration, or operational goal into a workable sequence of actions, dependencies, and exit checks. Use by name or through $operate.
license: MIT
---
# What must already be true before the final ship step can succeed?

Start from the live end state—users hitting the feature or the migration
running safely in production—and work backward through every prerequisite,
review gate, external lead time, and rollback dependency. Inspect what is
already built or merged; a simpler cut or feature flag may collapse several
steps at once.

Suppose a team wants a mobile billing update live by Friday. App-store review
takes up to 48 hours after submission, backend endpoints must deploy before
reviewers test the binary, and legal must sign off on updated subscription
copy before the build gets cut. A target date for merging code alone leaves
all three critical-path gates invisible.

Give each owner a concrete entry condition, show which streams run in
parallel, and define an observable check proving each step is ready for the
next. Keep proposed owners and dates clearly separate from confirmed
commitments—a request for a plan authorizes no external actions.

Stress-test the sequence against the tightest real deadline or deploy freeze.
If even a zero-bug run misses the window, show explicitly which scope,
sequence, or deadline must move.

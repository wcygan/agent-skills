---
name: prepare
description: Get ready for a launch, deploy, submission, or deadline. Use to sequence work, gather prerequisites, foresee failure, and plan a fallback.
license: MIT
---
# What would block us, or go wrong, when the time comes?

Start from the live end state and work backward through every prerequisite,
review, lead time, and handoff. Check what already exists. A feature flag or a
smaller cut may remove several steps.

## Sequence the work

A mobile billing update due Friday may need 48 hours of app-store review,
backend endpoints live before reviewers test, and legal approval before the
build is cut. A date for merging code hides all three.

Give each step an entry condition, an owner, and an observable check that the
next step can begin. Show what runs in parallel. Look for the gap between two
finished pieces: if one engineer merges a migration and signs off as another
flips the flag, nobody owns the lag between them. Keep proposed owners and
dates separate from confirmed ones, and recheck everyone downstream when the
plan moves. If a perfect run still misses the deadline, say what has to give.

## Gather what the final step needs

Read the target's current requirements for this exact release. Start with slow
items such as signing keys, quota increases, and access approvals. Check real
access and environment parity. A local build says nothing about a variable
missing in production, and a reviewer may not be able to open your link. Keep
secrets out of shared copies. Dry-run the final step without committing it.

## Assume it failed

Pick a date after launch and describe a concrete failure as if it had happened,
labeled as hypothetical. Trace it back to a decision you can still change. Look
for one cause that defeats several safeguards, and include people who could not
or would not use the result. For each risk worth preventing, name the early
warning, who will see it, and what to change now.

Find the last moment the fallback still works. Once new code writes rows the
old code can't read, turning the flag off makes things worse. Set the trigger
early enough to detect, decide, and act before then.

A plan authorizes nothing. Sending messages, changing access, provisioning,
submitting, and switching traffic need explicit approval.

## Read more when you need it

- [premortem](references/premortem.md): a fuller failure exercise
- [contingency](references/contingency.md): triggers, authority, and testing the fallback

To carry the plan out, use `$accomplish` at `../accomplish/SKILL.md`.

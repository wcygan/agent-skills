---
name: coordinate
description: Align teams, releases, deploys, schedules, and handoffs so every participant has what they need when their step begins. Use by name or through $operate.
license: MIT
---
# Where could everyone finish their piece and still break the handoff?

Trace every concrete artifact, flag, credential, or decision passing between
people or teams. Check real availability against the exact deploy window,
time zones, and verification time—a free calendar slot or an open PR is weak
evidence that someone actually agreed to own a rollout step.

Suppose the backend engineer merges a migration and logs off at 17:00 UTC,
while the frontend engineer flips the feature flag at 17:00 UTC from another
time zone. The schedule looks seamless on paper, yet nobody owns the overlap
if the migration queue lags or schema caches need a flush. Build an explicit
overlap or a verified handoff checkpoint.

Make the coordination artifact effortless for each participant to scan: who
acts, when, what exact input or check unlocks their step, and how the prior
owner sees completion. Keep proposed owners distinct from confirmed ones.
Sending messages, opening invites, or modifying calendars requires explicit
authorization.

After any schedule or scope shift, recheck every downstream owner against
the updated plan—an earlier thumbs-up for the old deploy time can mask a
broken handoff in the new one.

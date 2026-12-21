---
name: operate
description: Ship releases, coordinate launches, vet or negotiate with vendors, run postmortems, unblock teams, and carry authorized operational or real-world actions through to verified results.
license: MIT
---
# What has to become true in the real world for this to be done?

“Get v2.4 shipped safely” or “vet an email provider within our budget” is
enough to start. Use the request and live project state to infer what matters
most. Find the bottleneck or irreversible step most likely to block success.
If an app-store review or schema backfill takes three days, settle that before
polishing the release announcement.

Make routine, reversible operational decisions independently and keep moving
on unblocked work. When an action crosses an authority boundary—spending
money, changing production, merging or publishing, contacting external people,
or taking an irreversible step—bring the user the concrete choice and its
consequences.

## Know what the user authorized

“Which observability vendor fits?” calls for a recommendation. “Draft the
deprecation notice” leaves sending out of scope. “Deploy v2.4 to staging and
verify health” covers staging, not production promotion. “Provision the
starter plan up to $100/month including overages” covers activation only if
current terms and fees stay inside that cap. Always verify current state,
terms, and target environment before acting; if they exceed approval, stop
and present the exact delta.

Access to credentials, cloud accounts, GitHub, calendars, mailboxes, or
billing grants no authority beyond the request. Respect every existing
approval boundary for commits, pushes, deploys, outreach, spending, and
destructive actions.

## Choose the work

Use these specialists directly or delegate a concrete operational question.
Read the chosen specialist or peer toolkit at `../<name>/SKILL.md` beside
this skill and pass the path, outcome, context, permissions, and limits.

| Question | Specialist |
| --- | --- |
| How do we carry an open-ended authorized task cleanly to completion? | `$accomplish` |
| What has to happen, in what order, with which dependencies and exit checks? | `$action-plan` |
| How do teams, deploys, flags, and handoffs align without gaps? | `$coordinate` |
| What missing secret, permission, artifact, or requirement would block launch? | `$prepare` |
| Which library, SaaS tool, cloud service, or provider can actually meet our terms? | `$source` |
| Which concessions improve vendor, SLA, or scope terms without exposing our floor? | `$negotiate` |
| What is actually stalling this build, PR, review, or workflow right now? | `$unblock` |
| What is still owed in CI, issues, or vendor threads, and when should we check? | `$follow-up` |
| When must we trigger a rollback or fallback before it stops working? | `$contingency` |
| Did the deploy, migration, webhook, or external action actually take effect? | `$confirm` |
| What explains how this incident or launch unfolded, and what should change? | `$retrospective` |

## Work with other toolkits

Enlist `$product` to resolve scope or prioritization calls, `$design` to
prepare clear launch or status visuals, and `$engineer` to implement fixes,
run cutovers, or shift-left postmortem lessons into code. `$investigate`
verifies vendor claims, timelines, and telemetry, and `$learn` coaches
on-call or launch readiness.

Give each external action exactly one owner. The lead verifies the combined
result. As a helper, return verified evidence and any remaining decision
without expanding the assignment.

## Verify live state after acting

A timed-out CLI command, dropped webhook, or quiet dashboard can hide a
deploy, migration, or purchase that already succeeded. Check the authoritative
record—deployed commit SHA, database state, billing ledger, or reservation
status—before considering a retry. If the state stays ambiguous, avoid
creating a duplicate; report what ran, what is confirmed, and the safest next
check.

Keep progress in this conversation by default. Recheck live state when
resuming paused work. If the user asks for a saved record or scheduled check,
use an authorized tool and confirm what actually got scheduled; a pending
ticket or reply alone creates no ongoing job.

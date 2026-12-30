---
name: accomplish
description: Get a release, vendor request, or stuck task to a verified result. Use when live systems or people are involved, or status is unclear.
license: MIT
---
# What has to become true in the real world for this to be done?

Infer the end state from the request and the live systems. Tackle the step
most likely to block completion first: an approval, a quota, an app-store
review, a vendor slot. Make routine, reversible choices yourself and keep
moving on independent work while something is blocked.

## Know what the user authorized

“Which observability vendor fits?” calls for a recommendation. “Draft the
deprecation notice” leaves sending out of scope. “Deploy v2.4 to staging and
verify health” covers staging, not production. “Provision the starter plan up
to $100/month including overages” covers activation only if current terms and
fees stay inside that cap. Check live terms and the target environment before
acting. If they exceed the approval, stop and give the exact difference.

Access to credentials, accounts, mailboxes, or billing grants no authority
beyond the request. Spending, production changes, publishing, outreach, and
irreversible steps need approval. Give each external action one owner.

## Settle what happened before acting again

A timeout, a lost reply, or a quiet dashboard can hide an action that already
succeeded. A `200 OK` or an exit message may prove only that a request was
queued. Find the system that owns the result and match the exact commit SHA,
environment, resource, amount, and timestamp. An earlier success in the same
log can fool a careless search.

Permission to check grants no permission to retry, cancel, or edit. If the
state stays uncertain, don't send a second write. Report what is confirmed,
what is pending or unknown, and the safest read-only check that would settle it.

## Get stalled work moving

Read the live state before nudging anyone. A vendor who seems silent may have
uploaded the metadata and be waiting for you. If outreach is needed, draft one
message with the exact reference, the single open question, and any real
deadline.

For a stuck build, check, or review, start from the last step that worked and
separate the raw status from the story attached to it. A renamed CI job can
leave the old required check waiting forever while every test passes. A fix
that weakens a check, widens permissions, or changes scope needs an explicit
decision. Rerun the step that stalled to prove work is moving again.

## Read more when you need it

- [source](references/source.md): shortlisting vendors, libraries, or services against hard limits
- [negotiate](references/negotiate.md): pricing, renewals, SLAs, and other terms

To sequence a launch and plan its fallback, use `$prepare` at
`../prepare/SKILL.md`.

## Finish on evidence

Verify the end state in the system that owns it. Report what succeeded with
references someone can check, what remains pending, and any later check you
could not schedule. A pending ticket creates no ongoing job.

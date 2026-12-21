---
name: unblock
description: Diagnose what is actually stalling a build, CI pipeline, PR, release, or external dependency and restore a working path. Use by name or through $operate.
license: MIT
---
# What concrete condition is stopping forward progress right now?

Start from the last known-good commit, job, or step. Separate the raw error
or status from the story someone attached to it, and pick one small,
reversible check that rules out an entire class of causes.

Suppose a release PR is blocked with “required checks failing,” while the
engineer sees every unit test passing locally. Before rewriting tests or
re-running CI blindly, inspect the exact branch-protection rule and check
name: a renamed workflow job leaves the old required check stuck in
“Expected — waiting for status to be reported” forever.

Apply an authorized fix that respects existing quality and security bounds.
Any workaround that weakens a check, requires broader permissions, or alters
shipped scope calls for an explicit decision. If another person or vendor
must act, draft a tight request containing the exact ID, failing signal, and
minimum context they need—and get approval before sending.

Re-run the step that originally stalled to prove flow is restored. If an
external gate stays blocked, report precisely what remains stuck and carry
forward every independent piece of work that still adds value.

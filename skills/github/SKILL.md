---
name: github
description: Prepare or publish GitHub issues and pull requests. Use for PR descriptions, review evidence, attachments, stacks, and follow-up.
license: MIT
metadata:
  kind: procedure
---

# What would let a reviewer decide without checking out the branch?

Find the most consequential claim a skeptical reviewer might doubt.
Give them a way to judge it in the post itself. If asked to draft, produce
a draft ready to use. Keep it local until authorized to publish. Check
permission separately for commits, pushes, uploads, and posts. Leave merging
to the user.

## Make the evidence do the work

Read the actual change against its intended base. Check the issue, project
template, and relevant conventions. Lead with the result where the format
allows it. Call out a tradeoff or an assumption that could change the decision.

For a bug, find the shortest case that fails before the fix and succeeds
after it. For example, if a client loses the response to an order, show the
order count after a retry. A successful response alone could hide a duplicate.
For an issue, give maintainers a way to reproduce the gap between expected
and observed behavior. Keep theories about the cause separate.

Choose the evidence that makes the difference easiest to see. A visible
change may take one frame. A performance claim needs comparable workloads.
Name the checks run against this revision and explain material gaps. Link
the issue where relevant. Split work when each piece can stand on its own
and a reviewer can make a useful decision at each step.

## Protect the handoff

Inspect the audience, target repository, base, body, and attachments before
publishing. Keep private notes and unrelated work out. An uploaded file
may outlive its comment. `gh pr create --dry-run` can still push changes.

The checker needs a POSIX shell and uses `gh` for remote reads.
Run [the body checker](scripts/pr-body.sh) on a local draft or PR number
when useful. It flags likely home paths and email addresses and checks
published inline image references. Read the result in context. The script
cannot assess evidence or tell who can see an upload.

Use the [CLI guide](references/cli.md) for media, stacks, or monitoring.
After a write, read the result back. A failed upload can leave a published
PR. Locate it before retrying so the reviewer gets one coherent thread.
Check review suggestions against the code. When the revision changes, rerun
affected checks and update evidence within the user's authorization.

# GitHub CLI field guide

Check `gh <command> --help` on the machine doing the work. `gh help reference`
lists commands. Availability varies across installations. These examples
involve separate actions and assume the required approvals.

## Check the draft

From the intended repository, pass the path to the skill's script.

```sh
sh "$skill_dir/scripts/pr-body.sh" pr.md
sh "$skill_dir/scripts/pr-body.sh" 12
```

The first form checks a local file. The second reads the PR with `gh`.
An existing file named `12` takes precedence. Local images can be pending
upload in a draft. For a published post, inspect flagged URLs and verify
that readers can see the intended media.

## Show the change

Use `--attach` on supported PR and issue commands. A matching reference in
the body such as `![Before](./before.png)` places an image beside its claim.
Describe the visible change in the alt text. For video, describe it beside
the player. An issue artifact can hold a document that will evolve.

```sh
gh pr create --draft --title "…" --body-file pr.md --attach './before.png#Before' --attach './after.png#After'
gh pr comment 12 --body "The retry now returns the original order." --attach ./retry.mp4
gh issue artifact create 7 'notes.md#Research notes' --attach ./diagram.png
```

On partial failure check stdout for the created URL. Inspect the actual
post or comment. For a PR description use `gh pr view 12 --json body,url`.
Repair missing uploads in place when authorized.

## Stack changes

`gh stack init` can adopt existing branches in dependency order. Inspect
the result with `gh stack view --short`. Check each branch against its own
base. Explain the part each review covers and how to verify it.

`gh stack submit --auto` pushes the stack and creates or updates PRs.
Review titles, bases, and draft status on GitHub. Use `gh pr edit` for
individual bodies. Treat `gh stack sync` as a history change and a push.
It can rebase multiple branches and force-push with a lease.

## Monitor only when requested

Use `gh event listen --help` to select a PR URL and event types. Read the
current state after the listener attaches and after a notification. A
single check completing tells you little about the rest of the suite.
Confirm the current head and relevant checks with `gh pr view` and
`gh pr checks`. Report meaningful changes. Stop at the requested condition,
merge, closure, or a decision only the user can make.

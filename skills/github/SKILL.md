---
name: github
description: Put work on GitHub so a reviewer can judge it without checking out the branch. Use when opening, updating, splitting or stacking pull requests, filing issues, or attaching images and video to either.
license: MIT
compatibility: Uses the GitHub CLI (gh). Attachments, issue artifacts and event listening need a late-2026 release; stacks need the gh-stack extension.
metadata:
  kind: procedure
---

# GitHub

What does the reviewer need to see to judge the change without building it? Give them the result,
the evidence, and the limits of the checks. Keep private notes and unrelated discussion out of the post.

Keep drafts local until authorized to publish. Follow the user's approval rules for commits, pushes,
and posts. Inspect each file before uploading it because it can outlive the comment. Leave merging to the user.

## Ask `gh` what it can do

`gh` changes faster than anyone's memory of it. Before saying it lacks something, or reaching for a browser, read
`gh <command> --help`; `gh help reference` lists everything. Several of these were added in 2026 and are previews:

- `--attach '<file>#<alt text>'` uploads an image or video on `gh pr create|edit|comment` and
  `gh issue create|edit|comment`. A reference in the body such as `![alt](./still.png)` is rewritten to the upload.
- `gh issue artifact` keeps versioned documents, HTML pages and links on an issue (issues only).
- `gh stack` manages stacked pull requests.
- `gh event listen` waits for a review, push, check or merge, so nothing needs polling.

## A pull request a reviewer can trust

Follow the requested format and project template. Recent merged pull requests can clarify local conventions
(`gh pr list --state merged`, `gh pr view <n>`). Where the format is open, lead with the result.

Choose evidence that makes the claim easy to check. Before and after measurements need comparable conditions.
A screenshot or short clip can make a visible change obvious. Name the checks that ran, explain material
omissions, and link the issue the change resolves when applicable.

[`scripts/pr-body.sh`](scripts/pr-body.sh) flags local paths, email addresses, and images that didn't upload.
Its checks for testing language and a literal “Not run” assume a particular format. Use judgment when
the project conveys that information differently.

## Media

Choose the one frame or few seconds where the change is obvious. A video renders as a player and takes no alt
text, so say beside it what it shows.

```bash
gh pr create --title "…" --body-file pr.md --attach './before.png#What to notice' --attach './after.png#What changed'
gh pr comment 12 --body "The same case after the fix:" --attach ./clip.mp4
gh issue artifact create 7 'notes.md#Research notes' --attach ./diagram.png   # evidence that will be revised
```

Read the result back (`gh pr view <n> --json body`) and confirm each reference became an uploaded address.

## Stacks

Stack when a change has parts a reviewer can accept in order and each builds and passes alone. Small diffs get
read; a part that only makes sense with the next one is not a part.

```bash
gh stack init first-part             # on the default branch; commit the first part here
gh stack add -Am "…" second-part     # the next part on a new branch (on a branch with no commit yet, add
                                     # commits there and makes no branch)
gh stack view --short
gh stack submit --auto               # pushes every branch and opens drafts; write each body with gh pr edit
gh stack sync                        # after changes below: fetch, rebase the rest, push
```

`submit` without `--auto`, `modify`, `switch` and `merge` open screens an agent cannot drive. Each pull request
says where it sits in the stack, and the checks are run on each branch, not only the top.

## Afterwards

Verify the published result. When asked to monitor a pull request, use events (`gh event listen --help`)
to recheck its state. Report meaningful changes or requests for input. Stop at the requested condition,
merge, closure, or a decision only the user can make.

Check review suggestions against the code and evidence. If the code changes, rerun affected checks
and keep the description accurate within the user's authorization.

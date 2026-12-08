---
name: github
description: Put work on GitHub so a reviewer can judge it without checking out the branch. Use when opening, updating, splitting or stacking pull requests, filing issues, or attaching images and video to either.
license: MIT
compatibility: Uses the GitHub CLI (gh). Attachments, issue artifacts and event listening need a late-2026 release; stacks need the gh-stack extension.
metadata:
  kind: procedure
---

# GitHub

Who will decide on this without building it, and what would they need to see to trust it? Write for that reader:
the result, the evidence, and what was not checked.

Everything here publishes. Follow the user's rules on approval, look at each file before it is uploaded (an upload
can outlive the comment that held it), and leave merging to them.

## Ask `gh` what it can do

`gh` changes faster than anyone's memory of it. Before saying it lacks something, or reaching for a browser, read
`gh <command> --help`; `gh help reference` lists everything. Several of these were added in 2026 and are previews:

- `--attach '<file>#<alt text>'` uploads an image or video on `gh pr create|edit|comment` and
  `gh issue create|edit|comment`. A reference in the body such as `![alt](./still.png)` is rewritten to the upload.
- `gh issue artifact` keeps versioned documents, HTML pages and links on an issue (issues only).
- `gh stack` manages stacked pull requests.
- `gh event listen` waits for a review, push, check or merge, so nothing needs polling.

## A pull request a reviewer can trust

The project's own conventions come first: its instructions, its template, and two or three merged pull requests
(`gh pr list --state merged`, `gh pr view <n>`). Where it has none, these earn their place:

- **The title is the result**, as a changelog would say it, not the activity.
- **The opening says what someone gets and how that was established**, before any heading.
- **Evidence a reader can check by eye.** Numbers as a table of before beside after, with how they were measured.
  A change to anything visible as a picture or a short clip, with alt text saying what to look at.
- **What was checked, and what was not run and why.** The second list is what makes the first believable,
  most of all where no CI runs.
- A link to the issue it settles, so each points at the other.

[`scripts/pr-body.sh`](scripts/pr-body.sh) checks a draft file or a published pull request for the slips that are
easy to make in public: no list of what was not run, a local path or email address in the text, an image that is
not an upload.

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

Wait on events (`gh event listen --help`) and read the pull request again after each. Stop when it merges or
closes, or when the next move is the user's: an approval, the merge, a question only they can answer. When
review changes the code, run the checks again and bring the description back in line with what is now true.

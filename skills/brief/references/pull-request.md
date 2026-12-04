# Briefing someone on a change

What would the reviewer otherwise have to reconstruct from the diff?
A caller may care about compatibility, an operator about rollout, and a
maintainer about why a refactor preserves behavior. Choose the explanation
that helps this reader judge the change.

Compare the author's intent with the affected paths, callers, and tests at
the revisions under review. Flag material differences or missing evidence.
A recorded review, a passing check, and behavior you observed answer different
questions. A local range alone says nothing about CI or review status.

The [worked example](../assets/pull-request-brief.html) lets a reader skim
the change and inspect its supporting lines. Other changes may be clearer
through a single failure trace, a measurement, or a short explanation.

## Gathering facts

The optional [helper](../scripts/change_facts.py) accepts a PR number, URL,
branch, or local range. A local range also works after fetching a diff too
large for GitHub to return.

```sh
uv run --script "<skill dir>/scripts/change_facts.py" 412 -R OWNER/REPO
uv run --script "<skill dir>/scripts/change_facts.py" main...feature --out DIR
```

It prints a digest and writes three files to the reported directory.

- `facts.json` contains revisions, file metadata, and available PR context
  such as the description, comments, checks, and reviews.
- `diff.txt` prefixes lines with their anchors. For a GitHub diff link,
  append the anchor to the file's `link`. An `R` line belongs to the new
  revision and an `L` line to the old one. For surrounding code, combine
  `blob_at_head` or `blob_at_base` with the path and `#L` plus the line number.
- `size.svg` shows where changed lines concentrate. Classification uses
  paths and recognizes Rust `mod tests` blocks. Embedded tests in other
  languages can count as code. Check the split if it affects the story.

For context beyond the diff, `git show SHA:PATH` reads the exact revision.
Without a checkout, these calls read a file or list the tree at that revision.
A default-branch search can show different code.

```sh
gh api "repos/OWNER/REPO/contents/PATH?ref=SHA" -H "Accept: application/vnd.github.raw"
gh api "repos/OWNER/REPO/git/trees/SHA?recursive=1"
```

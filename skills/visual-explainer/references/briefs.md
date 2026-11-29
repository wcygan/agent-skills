# Composing a brief

A brief brings a reader up to speed on one thing they did not work on. They
ask "what is this, can I trust it, and where should I look", and they have
about a minute. The page holds a lot because every answer links to the line it
was read from, and it stays short because every answer is one figure, one row
of marks, or one sentence.

## What makes a brief

- **A fixed order of answers.** The page is a list of slots. Each slot is one
  question the reader has, in the order they would ask. A slot has a short
  name that never changes and a heading that states this brief's answer. The
  reader learns the order once and finds the same thing in the same place in
  every brief.
- **One carrier for each answer.** Draw it, mark it, or say it. A figure and a
  paragraph that say the same thing are two carriers. When two slots would
  state one fact, state it in the first and name it in a few words in the
  second.
- **Three depths.** The first view holds the claim and its figure. The slots
  below take a minute. Behind a slot sit a closed disclosure and links to the
  exact lines, for the reader who doubts an answer. Depth goes into links and
  disclosures, never into paragraphs.
- **A source on every fact.** A mark that states a fact ends in the
  `path:line` or the record it came from. A mark that states an absence, such
  as "No run against a real server is recorded", has nothing to cite.
- **Empty is an answer.** When a slot's question matters and you found
  nothing, the heading says so: "No test covers the new branch". Drop a slot
  only when its question does not apply.

Aim for under about 250 words outside the drawings. The check prints the
count, and slot names and sources are part of it. When you are over, shorten
headings and marks before you drop a mark.

## Start from the finished brief

Copy [the example brief](../assets/pull-request-brief.html) and replace every
word, number, link, and figure. Its change is made up. Keep its slots, their
order, and its styles, unless the user or the project gives a look to follow.

The page gives all its figures one look, so that they read as one document:

- Draw each figure inline, as an `<svg>` inside a `<figure>`, 720 wide at
  most. Give it a `viewBox`, a `width` and `height`, a white ground, a
  `<title>`, and an `aria-label`.
- Use the classes in the page's style block. They are the ones the
  [example figures](../examples/index.html) use, so what you read there can be
  drawn here unchanged. Leave a figure without a style block of its own.
- The arrowheads are defined once, at the top of the page. A second
  definition with the same id is ignored, so do not repeat them. To use an
  icon, copy its `<symbol>` from an example file into that block, and copy the
  `.ic` rules from the example's style block into the page's.
- A rule in the page beats an attribute on a figure. Where one figure must
  differ, set `style="..."` on the element. A figure made elsewhere keeps its
  own look only where it sets `style`.

A row of marks is a list with one class on each item:

| Class | Mark | Says |
| --- | --- | --- |
| `yes` | ✓ | it holds, or it passed |
| `no` | ✗ | it is missing, or it failed |
| `add` `chg` `del` | + ~ − | added, changed, removed |
| `unk` | ? | not known |

[Building an SVG figure](building-svg-figures.md) and
[the faults that have reached review](drawn-figures.md) apply to each figure
you draw. Read finished figures for the header's figure as the skill's
entrypoint describes. The example brief shows one form, and yours may need
another.

## A pull request brief

The reader wants to know what the change does without trusting its
description. Work from the diff.

1. Gather the facts:

   ```sh
   uv run --script "<skill dir>/scripts/change_facts.py" 412 -R OWNER/REPO
   ```

   It takes a number, a URL, or a branch. It prints the base and head commits,
   the size by kind, the checks, the reviews, each file with the first changed
   line of each hunk, and the commits. It writes three files into a folder it
   names: `diff.txt`, `facts.json`, and `size.svg`. For work that has no pull
   request, pass a local range such as `main...feature`. GitHub refuses a diff
   over about 20,000 lines. Fetch the branch and pass a range then.
2. Read `diff.txt`. Each line starts with its anchor: `R` and the line number
   in the new file, or `L` and the line number in the old file for a removed
   line. Where the diff does not show what the code did before, read the file
   at the base commit: `git show SHA:PATH` in a checkout, or

   ```sh
   gh api "repos/OWNER/REPO/contents/PATH?ref=SHA" -H "Accept: application/vnd.github.raw"
   ```

   Decide what behaves differently once this merges. That sentence is the
   claim.
3. Now read the description, which the script kept out of its digest and put
   in `facts.json`. It is the author's account, and a model may have written
   it. Check each of its claims against what you found. Write your own claim
   and marks from the diff, and quote the description only where the page
   reports what the author said.
4. Fill the slots, then check the page as the skill's entrypoint describes.
5. Save the page as `brief.html` in the folder the script named, unless the
   user names a place. Reply with its path, the claim, and what you did not
   check. A brief is for its reader. Posting it to the pull request speaks in
   the user's name and needs a go-ahead.

| Slot | The reader asks | It holds |
| --- | --- | --- |
| Header | What does this do, and why? | A line with the target, the author, the state (open, draft, merged with its date, or closed), and the head commit. The claim as the page's heading. One line of why with its source: a linked issue, the description, or a comment in the diff. When none of them states a reason, write "No reason given". Then the change drawn before and after in the same layout, and a disclosure that links the lines behind the drawing. |
| Surface | What will a caller, a user, or an operator notice? | A mark for each thing added, changed, or removed where others can see it: a setting, a flag, an endpoint, an error, a schema, a dependency. Drop the slot when the figure already shows all of it. |
| Size | How big is it, and where is the bulk? | `size.svg`, pasted as it is, under its own title as the heading. Put the full file list in a disclosure. |
| Proof | What shows that it works? | A tick for the checks that passed, as one count. A tick for the tests added, as one count with what they exercise, and a disclosure that lists them when there are more than three. A tick for each review recorded and for each thing you ran. A cross for what is missing: a check that failed or was skipped and matters, a changed branch with no test, no review. |
| Description | Does the author's account match the diff? | Three counts: claims that hold, claims the diff does not show, and changes it does not mention. Name each of the last two in a few words and link it. With no description, say so in the heading. |
| Read first | Where should my attention go? | At most three places, each with the question it raises. |
| Not checked | What does this brief not establish? | What you did not run or could not read. |
| Footer | Where did this come from? | The base and head commits, the date, and anything else you read or ran. |

- Choose the header figure's form from the table of examples in the skill's
  entrypoint. A changed behavior is most often
  [before and after](../examples/what-changed/README.md). For something new
  with no before, draw where it sits among the parts that exist and mark it.
  For a refactor, say in the claim that nothing behaves differently, and draw
  what moved.
- Add one more figure when the mechanism needs it, such as the order of calls
  across services. Give it its own slot under the header's.
- Link a line of the diff with the file's `link` from `facts.json` followed by
  the line's anchor from `diff.txt`. Link a line of a file the change does not
  touch with `blob_at_head` or `blob_at_base`, the path, and `#L` with the
  line number. Label either link with the file's `short` name and the line,
  and add "at base" for the old side.
- The size figure judges each file by its path, and counts a Rust `mod tests`
  block as tests. When that split is wrong for this change, leave the figure
  out and state the true split in the slot's heading.
- In the Description slot's counts, give the class `flag` to each of the last
  two boxes whose count is above zero.
- A local range has no description and no CI record. The Description slot
  says so, and Proof holds what you ran.
- A brief reports and does not judge. When something looks wrong, put its
  place and the question under Read first. For findings and a verdict, use
  `review-changes`.

# A pull request brief

This is [the frame](../SKILL.md#the-frame) applied to a change. The material
is the diff, and the account is the description, so the Account slot is named
Description. The subject adds two slots of its own, Surface and Size. The
reader reviews the change next, and wants to know what it does without
trusting its description.

1. Gather the facts:

   ```sh
   uv run --script "<skill dir>/scripts/change_facts.py" 412 -R OWNER/REPO
   ```

   It takes a number, a URL, or a branch. It prints the base and head commits,
   the size by kind, the checks, the reviews, each file with the first changed
   line of each hunk, and the commits. It writes three files into a folder it
   names, or into the one you pass as `--out`: `diff.txt`, `facts.json`, and
   `size.svg`. For work that has no pull
   request, pass a local range such as `main...feature`. GitHub refuses a diff
   over about 20,000 lines. Fetch the branch and pass a range then.
2. Read `diff.txt`. Each line starts with its anchor: `R` and the line number
   in the new file, or `L` and the line number in the old file for a removed
   line. Where the diff does not show what the code did before, or what calls
   the code it changed, read those files at the base or the head commit:
   `git show SHA:PATH` in a checkout, or

   ```sh
   gh api "repos/OWNER/REPO/contents/PATH?ref=SHA" -H "Accept: application/vnd.github.raw"
   ```

   Without a checkout, list a commit's files with
   `gh api "repos/OWNER/REPO/git/trees/SHA?recursive=1"`. Code search reads
   the default branch, not these commits. Decide what behaves differently
   once this merges. That sentence is the claim.
3. Now read the description and the comments, which the script kept out of
   its digest and put in `facts.json`. It is the author's account, and a model may have written
   it. Check each of its claims against what you found. Write your own claim
   and marks from the diff, and quote the description only where the page
   reports what the author said.
4. Fill the slots below, then check the page as [the entrypoint](../SKILL.md)
   describes.
5. Save the page as `brief.html` in the folder the script named, unless the
   user names a place.

| Slot | The reader asks | It holds |
| --- | --- | --- |
| Header | What does this do, and why? | A line with the target, the author, the state (open, draft, merged with its date, or closed), and the head commit. The claim as the page's heading. One line of why with its source: a linked issue, the description, a comment on the pull request, or a comment in the diff. When none of them states a reason, write "No reason given". Then the change drawn before and after in the same layout, and a disclosure that links the lines behind the drawing. |
| Surface | What will a caller, a user, or an operator notice? | A mark for each thing added, changed, or removed where others can see it: a setting, a flag, an endpoint, an error, a schema, a dependency, a file or record that an earlier version wrote. Drop the slot when the figure already shows all of it. |
| Size | How big is it, and where is the bulk? | `size.svg`, pasted as it is, under its own title as the heading. Put the full file list in a disclosure. |
| Proof | What shows that it works? | A tick for the checks that passed, as one count. A tick for the tests added or changed, as one count with what they exercise, and a disclosure that lists them when there are more than three. A tick for each review recorded and for each thing you ran. A cross for what is missing: a check that failed or was skipped and matters, a changed branch with no test, no test added, no review. |
| Description | Does the author's account match the diff? | Three counts: claims that hold, claims the diff does not show, and changes it does not mention. Name each of the last two in a few words and link it. With no description, say so in the heading, leave out the counts, and check the title as the one claim. |
| Read first | Where should my attention go? | At most three places, each with the question it raises. |
| Not checked | What does this brief not establish? | What you did not run or could not read. |
| Footer | Where did this come from? | The base and head commits, the date, and anything else you read or ran. |

- A changed behavior is most often drawn before and after in the same layout,
  as the what-changed examples in `visual-explainer` do. For something new
  with no before, draw where it sits among the parts that exist and mark it.
  For a refactor, say in the claim that nothing behaves differently, and draw
  what moved.
- Add one more figure when the mechanism needs it, such as the order of calls
  across services. Give it its own slot under the header's.
- Link a line of the diff with the file's `link` from `facts.json` followed by
  the line's anchor from `diff.txt`. Link any other line, in a changed file
  or not, with `blob_at_head` or `blob_at_base`, the path, and `#L` with the
  line number. Label a link with the file's `short` name, or its file name
  when the change does not touch it, and the line. Add "at base" for the old
  side.
- `size.svg` sets its type with `style`, so it keeps its look inside the
  page. It judges each file by its path, and counts a Rust `mod tests` block
  as tests. When that split is wrong for this change, leave the figure out
  and state the true split in the slot's heading.
- In the Description slot's counts, give the class `flag` to each of the last
  two boxes whose count is above zero.
- A local range has no description and no CI record. The Description slot
  says so, and Proof holds what you ran.
- For findings and a verdict on the change, use `review-changes`. To describe
  your own change for its reviewers, use `prepare-pull-request`.

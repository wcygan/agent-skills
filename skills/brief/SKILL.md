---
name: brief
description: "Bring a reader up to speed on something they did not work on, such as a pull request, an incident, a design, a system, or a dataset: a one-minute HTML page of fixed questions, each answered by a figure or a sourced mark. Use for \"brief me on\", \"catch me up on\", and \"what do I need to know about\"."
license: MIT
metadata:
  author: William Cygan
  kind: procedure
  maintenance: local
---

# Brief

A brief brings a reader up to speed on one thing they did not work on. They
ask "what is this, can I trust it, and where should I look", and they have
about a minute before they act on it. The page holds a lot because every
answer links to the place it was read from, and it stays short because every
answer is one figure, one row of marks, or one sentence.

## What makes a brief

- **A fixed order of answers.** The page is a list of slots. Each slot is one
  question the reader has, in the order they would ask. A slot has a short
  name that never changes and a heading that states this brief's answer. The
  reader learns the order once and finds the same thing in the same place in
  every brief of that subject.
- **One carrier for each answer.** Draw it, mark it, or say it. A figure and a
  paragraph that say the same thing are two carriers. When two slots would
  state one fact, state it in the first and name it in a few words in the
  second.
- **Three depths.** The first view holds the claim and its figure. The slots
  below take a minute. Behind a slot sit a closed disclosure and links to the
  exact places, for the reader who doubts an answer. Depth goes into links and
  disclosures, never into paragraphs.
- **A source on every fact.** A mark that states a fact ends in the place it
  came from: a line of a file, a time in a log, a page of a document, a query.
  Make the source a link when the place has an address, and plain text when
  it does not. A mark that states an absence, such as "Nobody has reproduced
  it", has nothing to cite.
- **Empty is an answer.** When a slot's question matters and you found
  nothing, the heading says so. Drop a slot only when its question does not
  apply.
- **Report, do not judge.** State what the material shows. A consequence you
  traced through it, place by place, is a fact with those places as its
  source. One that rests on behavior you did not see is a question under Read
  first. Word a mismatch as what happens, not as a grade of the account.

Aim for under about 250 words in view outside the drawings. Slot names and
sources are part of that count, and what a closed disclosure holds is not. A
slot with many sourced facts keeps the few that matter in view and puts the
rest in a disclosure. When you are still over, shorten headings and marks
before you drop a mark. Use one name for each thing, and put a condition next
to the claim it limits.

## The frame

Every brief has these slots, in this order, whatever its subject:

| Slot | The reader asks | It holds |
| --- | --- | --- |
| Header | What is this, and what is the one thing to know? | A line that identifies the subject and the version or date you read, with its owner and its state when it has them. The claim as the page's heading. One line of why it exists or matters, with its source. The figure that shows the claim, and a disclosure that links what is behind the drawing. |
| The subject's own slots | What does only this subject raise? | At most three slots, each one question. |
| Proof | What shows that the claim is true? | A tick for each thing that supports it, saying how you know: you ran it, you read it, or a record says so. A cross for what is missing. |
| Account | Does what the subject says about itself hold up? | The account is a description, a summary, a README, an abstract, or a status update. With several, check the one the reader is most likely to act on. Three counts: claims that hold, claims that do not hold as stated, and things it leaves unsaid. Count the claims a reader would act on, not every sentence. Name each of the last two in a few words and give its source. Name the slot for what the account is. With no account, say so in the heading and leave out the counts. |
| Read first | Where should my attention go? | At most three places, each with the question it raises. |
| Not checked | What does this brief not establish? | What you did not run, could not read, or took on someone's word. |
| Footer | Where did this come from? | What you read, at which version, on what date, and any account you had seen before you read the material. |

## Subjects worked out so far

| The subject | It adds | Steps and slots | A finished example |
| --- | --- | --- | --- |
| a pull request, or commits that have none yet | Surface and Size, with a script that gathers the facts | [a pull request brief](references/pull-request.md) | [the page](assets/pull-request-brief.html) |

When the subject is in this table, follow its steps and skip the next section.

## Brief a new subject

1. Name the reader and what they do next: review it, decide on it, take it
   over, or respond to it. Their next move decides which questions matter.
   When the request does not say, take them to be deciding whether to rely
   on it.
2. Read the material itself before anyone's account of it: the code before
   its README, the logs before the incident summary, the data before the
   abstract, the whole document before its first paragraph. Keep the place
   each fact came from as you read. Read the account last, as a claim to
   check, and take your own wording from the material.
3. Write the claim: the one thing the reader must know, as a sentence that
   the material shows to be true and no stronger than it shows.
4. Choose the subject's own slots. Ask what this reader would ask that the
   frame does not. An incident raises who was affected and what happened
   when. A design raises which options were weighed and what each costs. A
   system raises what its parts are and where its state lives. Give each
   slot a name of one or two words, and keep those names for every later
   brief of this kind.
5. Choose each slot's carrier. Draw what has structure, order, or quantity.
   Mark what is a fact with a source. Say the rest in the heading.

## Build the page

Copy a finished example from the table of subjects and replace every word,
number, link, and figure. Its content is made up, and its slots belong to its
own subject. Its styles and parts serve any subject: a row of marks (`ul.marks`) for sourced facts, a row of counts
(`div.tally`) for up to three numbers, a numbered list of places (`ol.read`),
a plain list (`ul.files`), and a disclosure (`details`) for what backs a
slot. Keep the styles unless the user or the project gives a look to follow.

Draw each figure with `visual-explainer`. This skill has already chosen the
page, its look, and its check, so take three things from that one: its table
of examples, to choose a form and read two or three figures of that form;
`references/building-svg-figures.md`, to build the drawing; and
`references/drawn-figures.md`, to compare with your render. The example brief
shows one form, and yours may need another. When `visual-explainer` is not
installed, draw the figure plainly and say in your reply that no check ran
on it.

The page gives all its figures one look, so that they read as one document:

- Draw each figure inline, as an `<svg>` inside a `<figure>`, 720 wide at
  most. Give it a `viewBox`, a `width` and `height`, a white ground, a
  `<title>`, and an `aria-label`.
- Use the classes in the page's style block. They are the ones the examples
  in `visual-explainer` use. Take the drawing from an example and leave
  behind its style block, its drawn heading, and its wrapper group: the page
  styles the figure, and the slot's heading states its claim.
- The arrowheads are defined once, at the top of the page. A second
  definition with the same id is ignored, so do not repeat them. To use an
  icon, copy its `<symbol>` from an example file into that block, and copy the
  `.ic` rules from the example's style block into the page's.
- A rule in the page beats an attribute on a figure. Where one figure must
  differ, set `style="..."` on the element.

A row of marks is a list with one class on each item:

| Class | Mark | Says |
| --- | --- | --- |
| `yes` | ✓ | it holds, or it passed |
| `no` | ✗ | it is missing, or it failed |
| `add` `chg` `del` | + ~ − | added, changed, removed, for a subject that changes something |
| `unk` | ? | not known |
| no class | · | a fact that is none of these |

In a row of counts, give the class `flag` to each count that needs the
reader's attention.

## Check and hand over

Check the page with the script that `visual-explainer` ships:

```sh
uv run --script "<visual-explainer dir>/scripts/check_figure.py" brief.html --shot brief.png
```

It lints every drawing, looks inside each disclosure, and prints the count of
words in view outside the drawings. Then look at the screenshot. Its top 800
pixels are the first view, and they hold the claim and its figure. Nothing is
cut off, and each source names the place it points to. Run the check once
more with `--zoom 3` and look at the joins of what you drew.

Save the page as `brief.html` where the user names. Without a place, use a
folder of its own under the system's temporary directory, outside any
repository. Reply with the page's path, its claim, the slots you chose for a
new subject, and what you did not check. A brief is for its reader. Sending
or posting it speaks in the user's name and needs a go-ahead.

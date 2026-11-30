---
name: brief
description: "Bring a reader up to speed on something they did not work on, such as a pull request, an essay or proposal, an incident, a design, a system, or a dataset: a one-minute HTML page that opens with an executive summary and its key points, then shows how it works in as many drawn figures and charts as it needs and answers fixed questions with sourced marks. Use for \"brief me on\", \"catch me up on\", and \"what do I need to know about\"."
license: MIT
metadata:
  author: William Cygan
  kind: procedure
  maintenance: local
---

# Brief

A brief brings a reader up to speed on one thing they did not work on. They
ask "what is this, what should I keep in mind, and where do I look next", and they have
about a minute before they act on it. The page opens the way an executive
summary does: the answer first, in plain sentences, then the few points that
support it. A reader who stops there knows what the subject is, what it
concludes or does, and why it matters to them. The page holds a lot because
every answer links to the place it was read from, and it stays short because
every answer below the summary is one figure, one row of marks, or one
sentence.

## What makes a brief

- **A fixed order of answers.** The page is a list of slots. Each slot is one
  question the reader has, in the order they would ask. A slot has a short
  name that never changes and a heading that states this brief's answer. The
  reader learns the order once and finds the same thing in the same place in
  every brief of that subject.
- **Orient before detail.** The reader cannot use a table or a finding until
  they know what the subject is and what it says. The summary names the
  subject in plain words, states its own point, and then states yours. A
  first view that opens on a figure, or on your verdict about material the
  reader has not met, leaves them to reconstruct the high level themselves.
- **One carrier for each answer.** Draw it, mark it, or say it. A figure and a
  paragraph that say the same thing are two carriers. When two slots would
  state one fact, state it in the first and name it in a few words in the
  second. The summary is the one exception: it states in words the answer
  that a figure or slot below shows in detail, without repeating its numbers
  or listing its rows.
- **As many figures as the subject needs.** A reader takes in a picture
  faster than the sentences that describe it, so draw whatever they need to
  see. You decide how many figures that is, and the count follows the
  subject. A small one may need a single figure. One with a flow, a
  structure, and a rollout may need four. Each figure answers its own
  question, and its heading states the answer. Leave out a figure that would
  answer a question another figure already answers.
- **Room to read.** A crowded page reads as a wall, and the reader skims past
  the point. Give the first view three blocks with clear space between them:
  a short heading, a short summary in larger type, and the key points under
  their own label. Each block after it is a section with the same gap above
  it. When a block feels dense, cut words or move a mark into a disclosure;
  do not tighten the spacing. The example's styles set these gaps, so keep
  them.
- **One step deeper at a time.** The page discloses itself in order, and the
  reader can stop after any step with a complete picture at that depth. The
  summary says it. The key points support it. The figures show it, the whole
  subject before its parts. The caveats limit it. Read next points into the material. The checks, closed,
  show how you know. The summary is the page's only paragraph. Each figure
  opens with a lead-in of one or two sentences that says why it is there, and
  other depth goes into links and disclosures.
- **Every section answers to the one above.** Below the figures, each mark
  names the claim, key point, or part of a figure it is about, in the same
  words used there. A section the reader cannot connect to something above
  it reads as an audit form: fold it into Caveats if it changes what they
  should believe, into the closed checks if it only shows your work, and
  drop it otherwise.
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
  next. Word a mismatch as what happens, not as a grade of the account.

Aim for under about 310 words in view outside the drawings, of which the
heading, summary, and key points take about 90. Each slot of the subject's
own adds about 30, and each figure after the first adds about 55 for its
label, its heading, its lead-in, and the title of its disclosure. Slot names
and sources are part of that count. What a closed
disclosure holds is not, and neither are the labels inside a drawing. A
slot with many sourced facts keeps the few that matter in view and puts the
rest in a disclosure. When you are still over, move a mark into a disclosure
or drop it. Do not clip a sentence into a fragment to save words.

## Write the words

Every word on the page follows `write-clearly`. Read its `SKILL.md` and
`references/examples.md` before you write the heading, and
`references/repeated-items.md` before you write a row of marks. A brief is
short, so each weak word costs more than it would in a document. When
`write-clearly` is not installed, follow the rules below and say in your
reply that you wrote without it.

- **Whole sentences.** The heading, each slot's heading, and each mark that
  states a fact is a sentence with a subject and a verb, short enough to fit
  one line at full width. Write "Anthropic waits 14 days; the rule would
  require 60 to 90", not "14 days adopted, not 60–90". A mark that only names
  a thing, such as a setting or a file, stays a name.
- **A named actor.** Say who does it: "Amodei rejects a pause", not "A pause
  is rejected" or "No pause". Write what you did and did not do in the first
  person.
- **One term for each thing.** Choose the subject's own word and use it in
  the heading, the summary, the figure, and the marks. Two words for one
  thing read as two things.
- **No private shorthand.** Spell out an abbreviation the reader may not
  know, or say what it means where it first appears. Name a source by its
  place in words the reader would search for: "Footnote 8", not "fn 8".
- **Marks as a set.** Within one slot, give the marks the same shape, and
  start each with the word that tells it apart from the others.
- **The right strength.** Keep a condition next to the claim it limits, and
  keep "the essay says" apart from "I confirmed".

## The frame

Every brief has these slots, in this order, whatever its subject:

| Slot | The reader asks | It holds |
| --- | --- | --- |
| Header | What is this, and what is the one thing to know? | A line that identifies the subject and the version or date you read, with its owner and its state when it has them. The claim as the page's heading, in about ten words. |
| Summary | What is it about, what does it conclude, and why does it matter to me? | Two or three plain sentences, about 45 words, unlabelled, under the heading. Say what the subject is and what it says, does, or asks, in terms a reader new to it would use. Then say what you found that the reader should act on. Name a group a figure lists ("five rules") without listing its members. Define any term the reader needs, or leave it out. It carries no links; the key points carry its sources. |
| Key points | What supports that? | At most three marks under the label Key points, with no heading of their own. Each is one line: a fact the summary rests on that no figure shows, with its source. A slot below may go deeper on a point; name the point there rather than restate it. |
| Figure | What does it look like? | One section labelled Figure for each thing the reader needs to see, straight after the key points. You decide how many. Each has a heading that states what its drawing shows, a lead-in of one or two sentences that says why the reader needs it, a picture drawn with `visual-explainer`, and a disclosure that holds the detail the picture leaves out, with its sources. The first shows the subject whole, and each one after it goes a step deeper. Every brief has at least one unless the subject has no parts, order, or quantity to draw; say so in your reply when you leave them out. |
| The subject's own slots | What does only this subject raise? | At most two slots, each one question that goes deeper on a key point or a part of a figure. Most briefs need none: leave them out when the summary, key points, and figures already answer the reader. |
| Caveats | What should I keep in mind before I rely on this? | A heading that states the limit in one sentence, and at most three marks. Each mark limits something stated above it: a claim that rests only on the subject's own word, something the subject's own account leaves out or gets wrong, a condition, or a check that failed or was never made. With nothing to keep in mind, the heading says so. |
| Read next | Where do I go deeper? | At most three places in the material, each named by the part of a figure or the key point it belongs to, with the question it raises. |
| Checks | How do you know? | A closed disclosure titled "How this brief was checked", with nothing in view. Inside, a tick for each thing that supports the summary, saying how you know: you ran it, you read it, or a record says so. Then the check of the subject's own account, such as its description, abstract, README, or status update: a tick with the count of its claims that hold, and a cross for each claim that does not hold or fact it leaves unsaid. Then a question mark for each thing you did not run, could not read, or took on someone's word. Whatever here would change what the reader believes also appears in Caveats. |
| Footer | Where did this come from? | What you read, at which version, on what date, and any account you had seen before you read the material. |

## Subjects worked out so far

| The subject | It adds | Steps and slots | A finished example |
| --- | --- | --- | --- |
| a pull request, or commits that have none yet | Surface and Size, with a script that gathers the facts | [a pull request brief](references/pull-request.md) | [the page](assets/pull-request-brief.html) |
| an essay, a proposal, a memo, or a paper | no slots, and a way to link each fact to its passage | [a document brief](references/document.md) | none yet; start from [the page above](assets/pull-request-brief.html) and leave out its own two slots |

When the subject is in this table, follow its steps and skip the next section.

## Brief a new subject

1. Name the reader and what they do next: review it, decide on it, take it
   over, or respond to it. Their next move decides which questions matter.
   When the request does not say, take them to be deciding whether to rely
   on it.
2. Read the material itself before anyone's account of it: the code before
   its README, the logs before the incident summary, the data before the
   abstract, the whole document before its first paragraph. Keep the place
   each fact came from as you read. Keep every number too, with its unit, its
   date, and its place, and open the data behind anything the material
   plots: a series of numbers is a chart you will draw. Read the account
   last, as a claim to check, and take your own wording from the material.
3. Write the summary before anything else, as if it were the whole page.
   First say what the subject is and what it says or does, in its own terms.
   Then say what you found and why it matters to this reader. Turn it into
   the claim: the one thing the reader must know, as a sentence that the
   material shows to be true and no stronger than it shows. When the subject
   argues or proposes something, such as an essay, a proposal, or a design,
   its argument belongs in the summary before your finding about it. Then
   pick up to three key points that the summary rests on. Cut the summary
   until each sentence would be missed.
4. Decide whether the subject needs slots of its own. Ask what this reader
   would still ask after the summary, the key points, and the figures. An
   incident may need what happened when. A change may need what callers will
   notice. Give each slot a name of one or two words, and keep those names
   for every later brief of this kind. When the answer is a limit on what
   came above, it is a caveat, not a slot.
5. Choose each slot's carrier. Draw what has structure, order, or quantity.
   Mark what is a fact with a source. Say the rest in the heading. List the
   figures, one question for each, before you write the slots below them, so
   that no slot repeats a figure. A row of marks that lists steps, parts, or
   amounts is a figure you have not drawn yet.

## Build the page

Copy a finished example from the table of subjects and replace every word,
number, link, and figure. Its content is made up, and its slots belong to its
own subject. Its styles and parts serve any subject: a summary paragraph (`p.summary`), a row of marks (`ul.marks`) for sourced facts and key points, a numbered list of places (`ol.read`),
a plain list (`ul.files`), a lead-in under a figure's heading (`p.lead`),
and a disclosure (`details`) for what backs a slot. Keep the styles unless the user or the project gives a look to follow.

## Draw the figures

The figures are where the reader sees how the subject works, so each is a
picture and not a table. You decide how many to draw. Write down what this
reader needs to see before they act, as questions. A subject may raise any
of these, and few raise them all: how its parts connect, what happens in
what order, what repeats, what it was before, who hands what to whom, how a
quantity compares with its limit, how a measure changed over time, how a
whole splits. Draw one figure for each question that a
picture answers faster than a row of marks would. Put first the one that
shows the subject whole, then the ones that go a step deeper. Stop when the
next figure would show the same parts in the same arrangement as one above
it, or when this reader would not miss it.

Draw each figure with `visual-explainer`, new for each brief. This skill has
already chosen the page, its look, and its check, so take three things from
that one:

1. Its table of examples. Open the lists for every row that could fit a
   question on your list, and read five or more finished figures across at
   least three rows before you settle on a form for each figure. Questions of
   different kinds take different forms: a path for an order, bars for
   amounts, a map for parts. Combine forms in one figure when one question
   needs it, such as a path with a loop and one pair of bars drawn to scale.
2. `references/building-svg-figures.md`, to lay out and build the drawing.
3. `references/drawn-figures.md`, to compare with your render.

A figure that is a grid of words has failed, however tidy. These hold for
every figure in a brief:

- **One question for each figure.** Its heading answers that question in one
  sentence. A drawing that needs two headings to explain it is two figures:
  split it, and keep each to its own label budget.
- **Shapes carry the answer.** Boxes, arrows, positions, lengths, and
  numbered marks say what happens. Words only name the parts and give the
  units. Keep each drawing to about 30 label words; the check prints the
  total and the count in the largest drawing.
- **Draw the mechanism first.** When the subject proposes or changes
  something, draw where each piece acts on the thing it governs, not a list
  of the pieces. A reader who sees where a rule or a change sits understands
  what it is.
- **Draw quantities to scale.** A number the material gives becomes a
  length or a position. A comparison the material gives only in words stays
  out of the drawing.
- **Chart what the subject measures.** A subject that reports a metric, a
  count, a cost, or a result gets a figure of it. One number is a mark. Two
  on one measure are a pair of bars. Three or more, or a series over time,
  are a chart: a line for a measure over time, bars for amounts by kind or
  against a limit. Plot only numbers the material gives, and save them
  beside the page. On the chart, name the unit and which direction is
  better, and write the point in a few words, such as the size of a change
  and how long it took. Arithmetic of your own goes in the disclosure, as
  yours.
- **A lead-in before each drawing.** Under the heading, one or two sentences
  of about 30 words say why the reader needs this figure: the question it
  answers, and how it follows from the summary or the figure above. The
  heading states what the drawing shows, so the lead-in never describes it.
  Define there any term the drawing uses. A fact in a lead-in links to its
  source on a few of its own words.
- **Detail goes behind it.** What each part requires, and the comparison row
  by row, belong in the disclosure under the figure as sourced sentences.

The example brief draws two figures in two forms. Take neither the count nor
the forms from it: both follow your subject. When `visual-explainer` is not
installed, draw the figures plainly and say in your reply that no check ran
on them.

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


## Check and hand over

Check the page with the script that `visual-explainer` ships:

```sh
uv run --script "<visual-explainer dir>/scripts/check_figure.py" brief.html --shot brief.png
```

It lints every drawing, looks inside each disclosure, and prints the count of
words in view outside the drawings. Then look at the screenshot. Its top 800
pixels are the first view, and they hold the heading, the summary, and the
key points. Read only those, as someone who has never heard of the subject:
they should be able to say what it is, what it concludes or does, and why it
matters to them. If they cannot, rewrite the summary before touching anything
below it. Then read down from the first figure. Say the question each figure
answers: where two figures share one, keep the better. Cover each drawing
and read its lead-in: it gives the reason for the figure, and repeats neither
the heading nor the drawing. Where a row of marks in view lists steps, parts,
or amounts, draw it, and where the material gave a series of numbers that no
figure plots, chart it. Each caveat and each place
under Read next names something the reader has already met above, and
nothing in view only shows your work. Read every heading and mark aloud once, as `write-clearly`
describes: each is a sentence a new reader understands without the rest of
the page, and each thing has one name throughout. Then look at the page as a
shape: no block runs past about four
lines of text or five rows of marks, and the gaps between blocks are even. Nothing is
cut off, and each source names the place it points to. Run the check once
more with `--zoom 3` and look at the joins of what you drew.

Save the page as `brief.html` where the user names. Without a place, use a
folder of its own under the system's temporary directory, outside any
repository. Reply with the page's path, its claim, the slots you chose for a
new subject, and what you did not check. A brief is for its reader. Sending
or posting it speaks in the user's name and needs a go-ahead.

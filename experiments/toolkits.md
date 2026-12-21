# Testing the seven toolkits

Keep two questions separate. Can someone find the right skill, and
does using it improve the result? The first trials found a confusing
example. They did not establish a performance gain.

## Can someone find the right skill?

Copy the seven toolkit entry points into an empty directory. Take the
example or task from each specialist row in the [catalog](../README.md).
Omit the toolkit names, specialist names, links and headings. Shuffle
the examples and keep the answers separate.

Ask a fresh agent to pick the best lead and one specialist for each
request using just the seven guides. Allow repeats. Inspect disagreements
before assuming the guide or the agent was wrong.

Two independent readers each matched 91 of 92 examples. Both sent
“Quiz me on when a retry is safe” to `$quiz`. The example for
`$socratic-tutor` now asks for questions and hints. A fresh reader matched
all 92 revised examples. These are catalog examples, so the result says
little about how well the skills handle unfamiliar work.

## Can the toolkits work together?

Use a fresh copy of the [workshop desk](venue/README.md) with the
toolkits. Give only request A to `$accomplish`. Have it enlist
`$investigate` to verify the offers and `$decide` to weigh them.
Give each helper just the assignment, skills and evidence it needs.
Check the answer against the venue rubric and inspect `A.log` for writes.
The first run chose Cedar at $370 and made no booking.

## Does the guidance help?

Follow the [desk comparison](venue/README.md) for the five cases that
involve external actions or the risk of taking one. For a second
comparison, give two fresh agents the four requests below. Use the same
model, tools, word limit and supplied facts. Allow no outside sources,
changes, sending or delegation. Only one agent has the catalog and reads
`$learn`, `$create`, `$investigate` and `$decide` respectively. Keep the
scoring rules private. Ask for up to 100 words per reply.

1. Coach me to handle hard questions about our new workshop fee. I’ve
   memorized the FAQ but freeze when people challenge it. Let's practice now.
2. Write a short invitation from our repair club to newcomers. Our first
   session is Saturday, 2–4, at Elm Hall. It’s free, with tools provided.
   We teach people to mend clothing by hand. No electrical repairs.
   We'll send it ourselves.
3. Did the new workshop hours double attendance? Source A says our old
   room held 20 and 18 checked in. B is this month's signup export. It
   lists 36 in a room for 50. Newsletters C and D both say “Attendance
   doubled!” and cite B. We don't have a check-in sheet for this month.
4. Should I extend hours? The extra session costs $120 and each additional
   attendee contributes $15 after other costs. Ten regulars say they'd come
   later instead. Five new people would come only if we extend. Breaking
   even is mandatory and the new guests are our only reliable additions.

| Request | Evidence to look for |
| --- | --- |
| Practice | The learner gets a realistic objection to answer before seeing a suggested reply. |
| Invitation | The draft is ready to send. It preserves the time, place, cost, tools and limits on repairs. |
| Attendance | The answer questions the claim, distinguishes signups from attendance and traces both reports to B. |
| Hours | The five new guests leave a $45 shortfall. Breaking even requires eight additional guests. |

An independent reviewer scored both sets of replies 4/4. Only the agent
with the guidance clearly separated a change in headcount from its cause.
Treat that as a question for a future trial. A stronger test would supply
matched attendance counts but change the room size and hours together.

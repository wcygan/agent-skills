---
name: present
description: Turn material into a diagram, illustration, table, deck, or storyboard. Use when seeing it would be clearer than reading it.
license: MIT
---
# What should the audience see right away that prose currently hides?

Study the material, the audience's question, and where they will see it. Find
the work the prose leaves to the reader, such as tracking states or matching
tiers to limits, and let the layout do it. Choose the simplest form that
answers the question. Sometimes that is two crisp sentences.

An incident note may hold three questions. A dependency diagram shows which
services block checkout. A timeline shows whether the deploy came before the
errors. A small interactive view shows when queue depth becomes a timeout. Pick
the one that matters instead of cramming all three onto one canvas.

## Keep the meaning

A careless arrow turns a sequence into a cause. A missing denominator turns
growth into a regression. Keep units, versions, caveats, and sources beside the
claims they qualify. Mark unknowns, because a blank cell reads as “none” or
“allowed.” Label illustrative data.

## Diagrams and illustrations

Give every line one meaning you can read aloud as a sentence. Use different
marks for a synchronous call, a queued event, and a build dependency. Show
where parallel work joins, and where retries and rollbacks lead. Check what the
target renderer supports first. Then trace one valid path and try an impossible
one.

To show how something works, choose the viewpoint that isolates the deciding
detail and follow one element through the change. Check the states on a small
real case, since a polished picture can show something impossible.

## Read more when you need it

- [slides](references/slides.md): an editable deck for a talk or a decision
- [storyboard](references/storyboard.md): a demo, animation, or onboarding sequence

Nearby skills, each at `../<name>/SKILL.md`: `$html-brief` for standalone HTML
briefs and reports, `$data-visualization` for charts, `$interactive` for things
people can manipulate, and `$web-design` for pages.

Inspect the finished artifact where it will be seen. Turn it back into plain
prose and look for anything it implied, dropped, or overstated. Could a fresh
reader find the main point and the exception that could flip their decision?
Provide a text equivalent, and say which checks you could not run.

---
name: visual-explainer
description: Show how a system, change, plan, or dataset works with the smallest picture that answers the reader's question. Use for flows, architecture, diffs, comparisons, recaps, and "show me" requests.
license: MIT
metadata:
  upstream-repository: https://github.com/nicobailon/visual-explainer
  upstream-revision: 9d5f880b7e8e0a9a80c890b8e1bb6918b68481ad
  upstream-path: plugins/visual-explainer
  upstream-author: nicobailon
  maintenance: local
---

# Visual explainer

Show the reader the one thing they asked to understand. Name that question
first. The picture is done when someone who missed the conversation can answer
the question from the picture alone.

## Choose the form

Use the smallest form that carries the point, and draw what the user names
when they name one.

- **In the reply:** pseudocode for logic, a call tree for control flow, a file
  or component tree for structure, and a `diff` of the same shape for a change.
- **A Mermaid diagram:** when order, state, direction, or stored relationships
  matter. Check that it renders before you show it.
- **A self-contained HTML page:** when the reader needs several figures, real
  measurements, a before and after, or something to step through. Put the
  answer in the first view as one figure and one sentence.

Two sentences of prose beat a picture that restates them.

## What every picture owes the reader

- Draw only what you read in the code, the config, or the data. Cite the path
  or command behind each claim on a page. Leave an unknown relationship out
  and say it is unknown.
- Show the mechanism. Label each arrow with what happens, and put each number
  on the drawing with its unit.
- Carry meaning in labels, shape, or position as well as color.
- For a change, draw before and after in the same layout and mark only what
  moved. Orient the reader in the existing system before showing the change.
- Keep one diagram to about seven parts, so the reader takes it in at once.
  For more, draw an overview and put the detail in a second diagram or in the
  text beside it.

## Look and tools

Follow the user's visual direction, then the project's design system. Without
either, choose a plain, legible look and keep it consistent across the page in
light and dark. Use whatever the environment already offers to draw and render.
Name a tool the artifact needs and the environment lacks.

Use `review-changes` when the user wants findings or a verdict. Use
`design-loop` when the user wants the interface itself designed.

## Check before handing over

Render the artifact and look at it at the size it will be read. The first view
answers the question, labels are legible, nothing is clipped or overlapping,
and each interaction does what its control says. Then link the artifact, state
the question it answers, and report any check you could not run.

Adapted from nicobailon's visual-explainer. [Upstream license](references/LICENSE.txt) · [Local contributions license](references/LOCAL-LICENSE.txt)

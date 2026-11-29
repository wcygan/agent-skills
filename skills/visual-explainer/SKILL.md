---
name: visual-explainer
description: Show how a system, change, plan, or dataset works with the smallest picture that answers the reader's question. Use for flows, architecture, diffs, comparisons, recaps, pull request briefs, and "show me" requests.
---

# Visual explainer

Show the reader the one thing they asked to understand. Name that question
first. The picture is done when someone who missed the conversation can answer
the question from the picture alone.

## Choose the form

Draw a standalone SVG figure unless the user names another form or one of
these fits better:

- **In the reply:** when the user asks for text, or the answer is a few lines
  of pseudocode, a call tree, a file tree, or a `diff`.
- **A Mermaid diagram:** when the user asks for one, or the destination
  renders Mermaid and cannot show an SVG.
- **A self-contained HTML page:** when the reader needs several figures, real
  measurements, a before and after, or something to step through. Put the
  answer in the first view as one figure and one sentence.
- **A brief:** when the reader wants to be brought up to speed on one thing
  they did not work on, such as a pull request. It is a page with a fixed
  order of answers. Follow [composing a brief](references/briefs.md).

Two sentences of prose beat a picture that restates them.

## What every picture owes the reader

- Draw only what you read in the code, the config, or the data. Cite the path
  or command behind each claim on a page. Leave an unknown relationship out
  and say it is unknown.
- Let the figure carry the answer. On a page, keep the words to a title,
  labels, units, and the source. Cut a sentence or table that repeats what a
  figure shows, and draw a number instead of writing it in a paragraph.
- Show the mechanism. Label each arrow with what happens, and put each number
  on the drawing with its unit.
- Carry meaning in labels, shape, or position as well as color.
- For a change, draw before and after in the same layout and mark only what
  moved. Orient the reader in the existing system before showing the change.
- Keep one diagram to about seven parts, so the reader takes it in at once.
  For more, draw an overview and put the detail in a second diagram or in the
  text beside it.

## Start a drawn figure from a finished one

This section is for a figure you draw yourself as SVG or HTML. A reply or a
Mermaid diagram needs none of it.

Before you draw, write the figure's answer as one sentence. That sentence is
the figure's title. Then read a finished figure that answers the same kind of
question. `examples/` holds them, one SVG file each, grouped by what the
picture shows. Each file renders on its own, with its claim as the heading.

| The picture shows | Examples |
| --- | --- |
| which parts exist and what passes between them | [how-parts-connect](examples/how-parts-connect/README.md) |
| what happens in what order, and who tells whom | [what-happens-in-order](examples/what-happens-in-order/README.md) |
| when each thing happens on a shared time axis | [what-happens-over-time](examples/what-happens-over-time/README.md) |
| where the time of one request or pipeline goes | [where-time-goes](examples/where-time-goes/README.md) |
| before and after a change, in the same layout | [what-changed](examples/what-changed/README.md) |
| how options differ and what each gives up | [which-option-fits](examples/which-option-fits/README.md) |
| which branch or state comes next | [which-path-it-takes](examples/which-path-it-takes/README.md) |
| the shares of a whole | [how-a-whole-splits](examples/how-a-whole-splits/README.md) |
| a measure against its limit, target, or usual level | [how-close-to-a-limit](examples/how-close-to-a-limit/README.md) |
| how values are spread, or how two measures relate | [how-values-spread](examples/how-values-spread/README.md) |
| how likely something is, or how sure we are | [how-sure-we-are](examples/how-sure-we-are/README.md) |
| where things are, and how far apart | [where-things-are](examples/where-things-are/README.md) |
| what repeats, and what brings it back to the start | [what-repeats](examples/what-repeats/README.md) |
| how bytes, records, or copies are arranged | [how-data-is-laid-out](examples/how-data-is-laid-out/README.md) |
| how a lookup narrows to its answer | [how-a-lookup-finds-it](examples/how-a-lookup-finds-it/README.md) |

Open the lists for every row that could fit before you settle on a form. Each
names its files with their claims. Read five to ten examples across those
rows, in forms that differ from each other, so that no single example decides
your drawing. Then choose the form that fits your claim, or combine what
works from several. Borrow how they work: what
it draws and leaves out, where each number sits, how few words it needs, and
the short label that states the point on the drawing itself. Cover your title
and check that the point is still there. An example's numbers are made up, so
take yours from what you read. Their colours and type are one plain look, not a
house style, and the next section decides the look of your picture. When no
row fits, draw without an example. For how to lay out and write the SVG
itself, read [building an SVG figure](references/building-svg-figures.md). A
person who wants to browse every example can open `examples/index.html`.

## Look and tools

Follow the user's visual direction, then the project's design system. Without
either, choose a plain, legible look and keep it consistent across the page.
Draw one light theme and no dark variant, so the page looks the same whatever
the reader's system setting. Use whatever the environment already offers to draw and render.
Name a tool the artifact needs and the environment lacks.

Use `review-changes` when the user wants findings or a verdict. Use
`design-loop` when the user wants the interface itself designed.

## Check before handing over

Render the artifact and look at it at the size it will be read. The first view
answers the question, labels are legible, nothing is clipped or overlapping,
and each interaction does what its control says.

For a drawn figure, run the check and then look at the screenshot it saves:

```sh
uv run --script "<skill dir>/scripts/check_figure.py" figure.html --shot figure.png
```

It opens the file in a local Chrome, Chromium, or Edge and reports text that
is cut off, overlapping, under 12px, or wider than its box. For a page, it
also counts the words outside the drawings. It says so when it finds no browser. Without `uv`, run it with `python3`. It cannot judge the drawing, so compare your render with
[the faults that have reached review](references/drawn-figures.md).

Then link the artifact, state the question it answers, and report any check
you could not run.

---
name: statechart
description: Model-check TLA+ with everystate or TLC and explain the result with a Mermaid statechart. Use for lifecycle rules, deadlocks, and counterexamples.
license: MIT
metadata:
  kind: component
  upstream-repository: https://github.com/cursor/plugins
  upstream-revision: 0b46ec399d55f2829e88822998f53b84944837d3
  upstream-path: pstack/skills/statechart
  upstream-author: Lauren Tan
  maintenance: local
---

# Which sequence of events could break the promise?

Start with a concrete decision. Can a retry revive a cancelled job? Can
two participants disagree about a commit? Translate the question into a
rule you can check. When the user brings a system instead of a spec, model
the smallest part that still admits the competing orders of events.

## Challenge the model

Look for a way the model could pass while the system fails. An atomic
“save and reply” action hides a crash between the write and the reply.
One worker can hide a race. Separate what must never happen from what
must eventually happen, and name the assumptions that let work progress.

When a surprising pass matters, try a deliberately broken variant in a
scratch copy. If the checker accepts that too, investigate what the rule
or model leaves out. Preserve requested properties, bounds, and checker.
Ask before substituting a smaller check.

## Run the check

Use Node 22.18–22.x or 23.6+, Bun 1.1.5+, or Deno 2+. The default checker
is everystate 0.4.2. TLC requires Java. From the skill directory, run the
launcher with a new or empty output directory.

```sh
sh scripts/statechart SPEC.tla --out OUTPUT
```

The launcher may install missing tools through mise. Unless the user
explicitly requested a model check, get approval before triggering a
download. Check for everystate with
`mise where github:mattzcarey/everystate@0.4.2` or set `EVERYSTATE` to
an existing binary. See [setup and coverage](references/checking.md)
for TLC, Java, and other platforms.

## Show the decisive path

Read `report.md` for each rule. Name the checker actually used, even when
the report says TLC. Explain the relevant path with the shortest useful
trace or the generated Mermaid chart. Grouped states can hide steps.
Report unchecked rules and the limits of the explored model.

For a fix, rerun the same case and show a legitimate operation can still
succeed. A system that never commits can satisfy an agreement rule.
Where possible, turn the trace into a replay against the implementation.
Distinguish what happened there from what the model permits.

See [labels and grouping](references/view.md), [TLC reporting details](references/tlc.md),
or [rendering annotated images](references/render.md) as needed.

[Pstack license and attribution](references/LICENSE.txt)

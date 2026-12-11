---
name: statechart
description: Model-check TLA+ with everystate or TLC and explain the result with a Mermaid statechart. Use for lifecycle rules, deadlocks, and counterexamples.
license: MIT
compatibility: Requires Node 22.18–22.x or 23.6+, Bun 1.1.5+, or Deno 2+. Uses everystate 0.4.2 via EVERYSTATE or mise; TLC with Java on request.
metadata:
  kind: component
  upstream-repository: https://github.com/cursor/plugins
  upstream-revision: 0b46ec399d55f2829e88822998f53b84944837d3
  upstream-path: pstack/skills/statechart
  upstream-author: Lauren Tan
  maintenance: local
---

# Statechart

Which behavior does the reader need to understand? Choose a model and bounds
that expose it. Ask before substituting a smaller check for one the user
specified. Use names that let the reader follow a transition or explain a
failure.

The bundled checker writes a report and, when available, a Mermaid chart.
From the skill directory, give it a new or empty output directory.

```sh
sh scripts/statechart SPEC.tla --out OUTPUT
```

With no checker installed, this command downloads one through mise without
asking (everystate 0.4.2, or Java and TLC under `STATECHART_CHECKER=tlc`).
Unless the user explicitly asked for a model check, get a go-ahead first.
`mise where github:mattzcarey/everystate@0.4.2` exits 0 when it is already
there, and a set `EVERYSTATE` skips mise.

Choose the clearest way to show what held, failed, or went unchecked within
those bounds. Trace any violation. For claims about real code, distinguish
what the model permits from what you verified in the implementation.

See [checker setup and coverage](references/checking.md),
[labels and grouping](references/view.md), [TLC nuances](references/tlc.md),
or [rendering annotated images](references/render.md) as needed.

[Pstack license and attribution](references/LICENSE.txt)

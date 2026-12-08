---
name: freehand
description: Write or simplify task prompts, SKILL.md files, and AGENTS.md guidance while leaving the agent free to choose an effective approach.
license: MIT
---

# Give the model room to decide

[FreeHand](https://microsoft.github.io/FreeHand/) lets the model choose how to
work, what context to retain, and how to spend its budget. Apply that idea when
writing instructions. **What do you know now that the model needs? What can
it decide better once it sees the task?**

## Asking for something

Describe what someone should be able to do with the result and how to
recognize success. Preserve explicit choices, permissions, and real limits on
time or cost. Leave room to change tools or strategy as evidence comes in.

> Help a new teammate see how a request moves through this system. Make it
> simple enough that they can point to where a retry could duplicate a write.
> Check the explanation against the code.

The model can choose the diagram. If the destination only renders Mermaid,
say so. That fact changes the answer.

## Authoring a reusable skill

Keep one skill to one job. If a file covers unrelated workflows, split it so
each stays short and triggers cleanly.

Treat `description` as routing metadata loaded on every turn. State what the
skill does and when to reach for it in a few concrete words. When another skill
shares its vocabulary, add a brief exclusion pointing to the right alternative.

Keep the judgment, personal taste, and local knowledge that carry across
requests, and drop generic advice the model already knows. The retry scenario
belongs in the prompt. The visual skill might say this.

> Choose the simplest picture that answers the reader’s question. Label the
> important relationship directly so the reader can see it at a glance.

Keep `SKILL.md` short enough to load in one read. Move bulky tables, schemas,
examples, and sub-workflows one level down into `references/`, and say when to
open each file. Keep approvals, boundaries, and anything that should apply by
default in `SKILL.md` itself: a reference is opened to answer a question, and
an agent about to act rarely has one. Put repeatable checks and recipes in
`scripts/` with `--help` so the agent can run them as black boxes instead of
reading their source. Only add branching guidance where the situation changes
which constraints or tools apply. Reserve `AGENTS.md` for guidance that applies
across the project.

For size ceilings, token budgets, and triggering examples when writing or
trimming a `SKILL.md`, read [skill mechanics](references/skill-mechanics.md).

## Does a rule help?

Ask what would go wrong if the model chose differently. If a step prevents a
specific failure, explain why and when it matters. Otherwise try leaving it open.

When unsure, compare results on the same real request with and without the
rule. If you're testing diagram choice, leave the diagram unspecified. Judge
what the reader understood, what needed correction, and what it cost. Revisit
the rule as models and tools change.

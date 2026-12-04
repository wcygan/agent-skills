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

Describe what someone should be able to do with the result. Preserve explicit
choices, permissions, and real limits on time or cost. Leave room to change
tools or strategy as evidence comes in.

> Help a new teammate see how a request moves through this system. Make it
> simple enough that they can point to where a retry could duplicate a write.
> Check the explanation against the code.

The model can choose the diagram. If the destination only renders Mermaid,
say so. That fact changes the answer.

## Authoring a reusable skill

Describe when someone would reach for the skill. Keep the judgment, personal
taste, and local knowledge that carry across those requests. The retry scenario
belongs in the prompt. The visual skill might say this.

> Choose the simplest picture that answers the reader’s question. Label the
> important relationship directly so the reader can see it at a glance.

Link to examples, tools, and references so the model can consult them as
needed. Explain what makes an example useful. Put repeatable checks in code.
Reserve AGENTS.md for guidance that applies across the project.

## Does a rule help?

Ask what would go wrong if the model chose differently. If a step prevents a
specific failure, explain why and when it matters. Otherwise try leaving it open.

When unsure, compare results on the same real request with and without the
rule. If you're testing diagram choice, leave the diagram unspecified. Judge
what the reader understood, what needed correction, and what it cost. Revisit
the rule as models and tools change.

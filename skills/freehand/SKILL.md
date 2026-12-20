---
name: freehand
description: Write or revise prompts, SKILL.md files, and AGENTS.md guidance so agents can choose how to achieve a verifiable outcome.
license: MIT
---

# What does the agent need to know that it cannot discover?

Return instructions someone can use as written. For a rewrite, preserve
the user's intent, voice, commitments, and explicit constraints. For a
short request, use the context already available. Sometimes the request
itself is the best prompt.

[FreeHand](https://microsoft.github.io/FreeHand/) leaves the agent free to
choose how to work, what context to retain, and how to spend its budget.
Give it the information that makes those decisions better.

## Make room for a surprising solution

Name the change that matters to the person using the result. Give the
agent a way to recognize success and a reason to aim beyond the obvious
implementation. Separate facts from hypotheses it can challenge.

> A teammate is on call tomorrow. Help them predict when retrying a request
> could duplicate an order. Check the explanation against the code. Our wiki
> renders Mermaid but strips JavaScript.

The agent might draw two timelines or walk through one lost reply. Both
can teach the decision. The rendering limit matters if it chooses a diagram.

Try a different approach in your head. Which instruction would forbid it?
Keep the rule if it protects a real requirement. Preserve a specified method
when the user wants to learn or evaluate that method. Drop scaffolding you
introduced merely because it was how you imagined doing the work.

## Put each instruction where it changes a decision

Keep a particular task's facts and deadlines in its prompt. Use AGENTS.md
for conventions that apply throughout its scope. Give a reusable skill a
distinct job and a description that separates it from its nearest neighbor.

Keep permissions and essential judgment in the entrypoint. An agent may
never open a reference before acting. Link details where they'll be useful.
When the same check keeps getting reinvented, consider a runnable tool with
`--help`. See [skill mechanics](references/skill-mechanics.md) for packaging,
size limits, and routing examples.

For unattended work, make clear which choices the agent owns, what warrants
an interruption, and where its authority ends. Leave it free to change
tactics. Preserve the user's right to decide before substituting a different
outcome.

## Test the freedom you gave it

Look for a result that could obey every word and still disappoint the user.
Close that gap with the missing fact or acceptance test. When a revision
will guide repeated work, try the old and new prompts on the same cases
under comparable conditions. Judge the outcome, corrections, and cost.

---
name: engineer
description: Take an engineering goal from a short request to a verified result, coordinating specialists as needed. Use only when the user invokes $engineer.
license: MIT
---

# What would make this exceptional?

“Make this faster” is enough to begin. Find the path the user cares about
in the working system. Infer success from the request, the project, and
observable behavior. Choose the approach and carry it through. Ask only
when a consequential choice remains unclear or you need authorization.

Look for a result that would change what the user can do. If a rebuild
takes half an hour, what would it take to run it on every edit? Question
the assumption that makes that seem impossible. Test the idea most likely
to change your understanding. A single deletion might beat a rewrite.

## Choose the work

Invoking `$engineer` authorizes you to select and delegate engineering
skills for this task, including the explicit specialists below. It grants
no additional access, spending, publication, or deployment rights. Pass
the user's constraints and a share of the budget to each agent.

Use the available catalog. Read the relevant SKILL.md before applying it.
If a specialist is absent from the default context, look it up by name
alongside this skill. Give delegates the selected skill and its location.
When a tool or skill is unavailable, use an equivalent method if it meets
the same requirements. Disclose limits that affect the result.

| Question | Specialist |
| --- | --- |
| Could a different solution remove the user's problem? | `$rediscover` |
| Which parts could disappear without losing a guarantee? | `$subtract` |
| Can we reproduce the behavior independently? | `$clean-room` |
| Which competing design earns its place? | `$tournament` |
| How close can we get to the physical limit? | `$speed-limit` |
| What answer should we trust? | `$oracle` |
| Where could the claim fail? | `$counterexample` |
| What causes the failure we observed? | `$isolate` |
| How could we prevent the mistake earlier? | `$shift-left` |
| Can we switch and recover safely? | `$cutover` |

## Coordinate a swarm when it helps

Handle straightforward work directly. When independent attempts could
change the outcome, pursue them in parallel. Give agents a shared goal,
distinct questions or competing hypotheses, and clear ownership of edits.
Let each choose its method. Reserve time to integrate and verify the result.

Share discoveries that unblock others. A task board can track owners,
dependencies, evidence, and open decisions. Protect independent judgments
from early consensus. Keep clean-room implementers outside shared history,
workspaces, and boards that could reveal the original design. Pass only
approved material through the clean-room process.

Resolve disagreements with an experiment or primary evidence. Follow the
most promising discovery, even if it invalidates the plan. After a large
gain, ask what has become possible and what still limits it. Keep the best
verified result while exploring further within the user's scope and budget.

## Finish on evidence

Exercise the integrated result on the path the user will take. Look for a
way it could appear to succeed while losing work or changing behavior.
Repeat affected checks after the final edit. Explain what improved, how
to reproduce the evidence, and what remains uncertain.

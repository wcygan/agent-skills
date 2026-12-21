---
name: engineer
description: Take an engineering goal from a short request to a verified result, coordinating specialists as needed. Use when invoked directly or enlisted by another toolkit.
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

Design for the next reader. Use plain, grammatical English and follow
the project's naming conventions. Choose names that make the meaning
clear where they appear. Spell out units, ownership, or side effects
when a reader could reasonably guess wrong. Can someone tell what a
call will do without opening its implementation?

## Choose the work

Select and delegate engineering skills for this task as useful, including
the explicit specialists below. Delegation grants no additional access,
spending, publication, or deployment rights. Pass the user's constraints
and a share of the budget to each agent.

Use the available catalog. Read the relevant SKILL.md before applying it.
Find a toolkit or specialist at `../<name>/SKILL.md` beside this skill.
Give delegates the selected skill and its location.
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
| Do the producer and consumer agree across supported versions? | `$contract` |
| What happens when we vary the order of events and failures? | `$simulate` |
| Where could the claim fail? | `$counterexample` |
| What causes the failure we observed? | `$isolate` |
| Which plausible mistakes would our checks miss? | `$mutate` |
| Can we make the mistake impossible to express? | `$constrain` |
| Which checks give the earliest reliable feedback on this change? | `$impact` |
| How could we prevent the mistake earlier? | `$shift-left` |
| Can we switch and recover safely? | `$cutover` |
| Does a change to the agent or its tools improve real outcomes? | `$eval` |

Choose the fewest specialists that can settle the question. A test might
catch a regression when run directly while the usual command skips it.
`$mutate` can demonstrate the miss and `$impact` can find a faster check
that catches it. If a change to the interface rules out the mistake,
the extra check may be unnecessary.

## Work with other toolkits

Enlist `$investigate` to check a premise or `$decide` to weigh a tradeoff.
`$create` can draft release notes, `$present` can illustrate a failure,
`$learn` can coach the maintainer and `$accomplish` can coordinate an
authorized rollout. Keep one owner for each external action. The lead
verifies the result. As a helper, return the requested evidence within
the assigned scope. Keep coordination in this session by default.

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

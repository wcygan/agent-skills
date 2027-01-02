---
name: swarm
description: Run a T3 Code swarm with Neon, Helium and Astra. Use when asked to split coding work across parallel agents and review the result.
license: MIT
---

# Coordinate a coding task in T3 Code

Use the task after `$swarm`, or the active goal in this conversation when
invoked alone. If there's no clear task, ask what to work on. A question
about swarms calls for advice only. For an investigation or review, keep
every task read-only and have the reviewer check the combined evidence.

## Choose the team

Use T3 Code's `delegate_task` for this workflow. Antigravity's `/swarm` is a
separate command. Check `orchestrator_capabilities` once per thread before
delegating. Set `target.providerInstanceId` to the matching enabled instance,
`target.model` to the model ID and `target.options` to its effort settings.

| Role | Provider and model | Options |
| --- | --- | --- |
| Plan and divide the work | Antigravity `gemini-4-neon` | `{"thought_level":"high"}` |
| Implement independent parts | Antigravity `gemini-helium` | `{"thought_level":"high"}` |
| Review the integrated result | Codex `gpt-6.3-astra` | `{"reasoningEffort":"xhigh"}` |

Honor the user's overrides. If a required tool, model or option is missing,
identify the blocked role. Continue independent work and ask before
substituting a model or dropping a review. Use existing access and limits.

Keep this thread in charge. On Neon High, plan here. Otherwise ask Neon
for a read-only plan in the shared checkout and coordinate it here. Keep
the current thread's model unchanged.

## Give each worker a result it can verify

Record the starting commit, staged and unstaged edits and untracked files.
T3 creates worktrees from the parent commit. If a worker needs pending
changes, supply the relevant patch and new files without secrets, or keep
that part with the lead. Never commit or stash someone's work just to start
the swarm.

Settle shared interfaces first. Launch up to three Helium tasks concurrently
with `mode: "async"`. Give each writer disjoint paths and its own
`isolation: "worktree"`. Read-only tasks can share the checkout. For a
tightly coupled change, keep one writer and parallelize reproduction or
test design where useful.

Children get only their brief. Include the goal, owned paths, dependencies,
constraints, permissions and acceptance check. Ask for the worktree path,
changes including new files, test results and remaining doubts. Keep
delegation and any authorized external actions with the lead. Give workers
no authority to commit, push or publish.

Track each task ID and follow its `next` instruction. A timeout can leave
a worker running. If replacing one, cancel it with `task_cancel` and
account for its edits before reassigning the work.

## Verify the combined change

Inspect each diff and new file against the baseline the worker received.
Integrate only the intended changes into the parent checkout, preserve
existing work and run the checks that exercise the parts together.

Give a fresh Astra reviewer the original requirements and the combined
change. Use `isolation: "shared"` for a read-only review of uncommitted
work. Identify the baseline and any unrelated edits. Ask for reproducible
defects, especially where parts meet, at security boundaries and in edge
cases. Verify findings, fix confirmed issues within scope and rerun affected
checks. Report the result, which checks passed and anything unverified.

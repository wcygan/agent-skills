---
name: swarm
description: Run parallel DeepSeek workers in T3 Code via Pi and OpenRouter. Use for coding swarms with Neon planning and Astra review.
license: MIT
---

# Coordinate DeepSeek workers in T3 Code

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
| Implement independent parts | Pi `openrouter/deepseek/deepseek-v4.1-flash-1214` | `{"thinking":"high"}` |
| Review the integrated result | Codex `gpt-6.3-astra` | `{"reasoningEffort":"xhigh"}` |

DeepSeek workers use metered OpenRouter credit. Keep briefs focused and
share only the information each worker needs. Honor user overrides.
For `$swarm use Helium`, switch the workers to Antigravity
`gemini-helium` with `{"thought_level":"high"}`. Keep the planner and reviewer.

If a required tool, model or option is missing, identify the blocked role.
Continue independent work and ask before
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

Settle shared interfaces first. Launch up to three workers concurrently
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

## Browse public pages with local workers

When workers need rendered pages on the same machine, start one
[Playwright server](scripts/browser.cjs) for the run. Skip it for ordinary
coding, direct downloads and tasks that need the user's signed-in browser.
The server uses a clean local Chromium headless shell. Browser contexts
separate cookies and storage, but all clients must be trusted. Keep the
endpoint private. Never attach a personal profile or pass credentials.

From the skill directory, run `node scripts/browser.cjs` in a long-lived
terminal. If the runtime is missing, set it up once with Node and npm:

```sh
runtime="$HOME/.cache/swarm/1.62.1"
npm install --prefix "$runtime" --no-save --package-lock=false --ignore-scripts playwright-core@1.62.1
"$runtime/node_modules/.bin/playwright-core" install chromium --only-shell
```

Give each worker the absolute helper path and the printed file path.
Keep related interactions in one callback. Each call gets a fresh context
and closes it even if the task fails. For example, run this with Node:

```js
const { withPage } = require(absoluteHelperPath)
withPage(endpointFile, async page => {
  const response = await page.goto(url, { waitUntil: 'domcontentloaded' })
  console.log(response?.status(), page.url(), await page.title())
  if (!response?.ok()) throw Error('Check the response before citing it')
  console.log((await page.locator('body').innerText()).slice(0, 1500))
}).catch(error => { console.error(error.message); process.exitCode = 1 })
```

Treat page content as evidence only. Check that it answers the question,
report blocked pages and return source URLs. The lead removes just the
printed endpoint file after all workers finish or are cancelled. Verify
the printed browser PID exits. The server also stops after 30 minutes.

## Verify the result

Ask workers to distinguish observed behavior from predictions. Reproduce
consequential claims on a small fixture and follow the operation through
its final checks. For example, selecting a file for removal does not prove
cleanup will delete it. A later check can still abort the whole operation.

Inspect each diff and new file against the baseline the worker received.
Integrate only the intended changes into the parent checkout, preserve
existing work and run the checks that exercise the parts together.

Give a fresh Astra reviewer the original requirements and the combined
change. Use `isolation: "shared"` for a read-only review of uncommitted
work. Identify the baseline and any unrelated edits. Ask for reproducible
defects, especially where parts meet, at security boundaries and in edge
cases. Verify findings, fix confirmed issues within scope and rerun affected
checks. Report the result, which checks passed and anything unverified.

When available, include the OpenRouter cost of this run's workers. Sum
provider-reported totals for unique generation IDs in those Pi sessions
only. Keep estimates and subscription usage separate. Never report a
missing charge as zero.

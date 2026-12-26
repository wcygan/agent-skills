# Agent Skills

A Product, Design, and Engineering toolkit for agent-supported software teams
building high-quality, easy-to-use, and easy-to-maintain applications—with
general-purpose utility as a natural byproduct.

Describe the outcome you want. A short request is enough. The agent chooses
the skills that fit. Name one if you want it to lead.

| Start with | Try asking | Browse |
| --- | --- | --- |
| [`$product`](skills/product/SKILL.md) | “Should we build custom sync or ship offline drafts first? Weigh tradeoffs and write an ADR.” | [Product specialists](#product-specialists) |
| [`$design`](skills/design/SKILL.md) | “Redesign the billing settings screen so plan limits and next invoice are clear on mobile.” | [Design specialists](#design-specialists) |
| [`$engineer`](skills/engineer/SKILL.md) | “Fix duplicate charges when concurrent webhook retries hit checkout.” | [Engineering specialists](#engineering-specialists) |
| [`$investigate`](skills/investigate/SKILL.md) | “Why did signup conversion drop after Tuesday's release?” | [Investigation specialists](#investigation-specialists) |
| [`$operate`](skills/operate/SKILL.md) | “Coordinate the v2.4 release and schema migration. I'll approve production promotion.” | [Operations specialists](#operations-specialists) |
| [`$learn`](skills/learn/SKILL.md) | “Onboard me to this payment worker and quiz me on retry safety.” | [Learning specialists](#learning-specialists) |

Each toolkit can work directly, route to its own specialists, or enlist any
other toolkit. One lead stays responsible for the outcome. Give it the goal
and any constraints that matter. Leave the approach open.

> `$operate` Deploy v2.4 to staging, verify the migration and webhook health,
> and confirm the exact SHA running there. Stop before production promotion.

Here `$investigate` can check telemetry against raw logs, `$product` can
weigh a scope or rollback tradeoff, and `$engineer` can fix a failing contract
or migration guard. Only one agent runs the authorized deploy. If the CLI
times out, `$operate` checks live deployment status before retrying so it
never triggers a duplicate rollout. Asking whether the release is ready stops
at a read-only recommendation.

Work stays in the conversation by default. Existing approval boundaries apply
to every helper. A request to check again later can use an authorized
scheduling tool when available, and the agent verifies what got scheduled or
says plainly if it could not arrange the check.

Agents can choose any skill in this catalog from an ordinary request. Toolkits
lead broad work, and an agent can also go straight to a specialist.

Agents choose better when they can see every description. Two clients need
settings for that. Restart them afterward.

| Client | Setting |
| --- | --- |
| Codex | `omit_skill_descriptions = false` under `[features]` in `~/.codex/config.toml` |
| Codex | `max_context_tokens = 10000` under `[skills]` in the same file |
| Claude Code | `"skillListingBudgetFraction": 0.08` in `~/.claude/settings.json` |

Pi and Antigravity show descriptions by default. After installing, run
`just harnesses` to check what each client loaded.

Use `$action-plan` for a sequenced delivery plan. The bundled `@Plan` skill
runs an interactive planning interview.

## Product specialists

### Strategy and decisions

| Skill | Try asking |
| --- | --- |
| [`$decide`](skills/decide/SKILL.md) | “Should we keep Postgres queues or move to a managed broker this quarter?” |
| [`$reframe`](skills/reframe/SKILL.md) | “Do users actually need CSV export, or bulk refunds right in the orders view?” |
| [`$first-principles`](skills/first-principles/SKILL.md) | “What hard latency and concurrency limits govern our webhook burst worker?” |
| [`$alternatives`](skills/alternatives/SKILL.md) | “What options exist besides building custom search or paying for a hosted cluster?” |
| [`$tradeoffs`](skills/tradeoffs/SKILL.md) | “Compare optimistic UI updates against server-confirmed writes for mobile edits.” |
| [`$steelman`](skills/steelman/SKILL.md) | “Make the strongest case for keeping billing inside the monolith.” |
| [`$premortem`](skills/premortem/SKILL.md) | “Imagine the v2 API rollout broke 30% of integrations. What warnings did we miss?” |
| [`$forecast`](skills/forecast/SKILL.md) | “How likely are we to hit 30-day paid activation targets after onboarding ships?” |
| [`$sensitivity`](skills/sensitivity/SKILL.md) | “At what request volume or burst concurrency does dedicated GPU beat hosted inference?” |
| [`$second-order`](skills/second-order/SKILL.md) | “What happens during a database blip if we make client retries more aggressive?” |
| [`$reversibility`](skills/reversibility/SKILL.md) | “Where does adding this webhook field become a one-way door?” |
| [`$decision-record`](skills/decision-record/SKILL.md) | “Write an ADR for using Postgres advisory locks and when to revisit it.” |

### Concept, scoping, and positioning

| Skill | Try asking |
| --- | --- |
| [`$prioritize`](skills/prioritize/SKILL.md) | “We have one day before beta opens—what ships now and what waits?” |
| [`$create`](skills/create/SKILL.md) | “Take this CLI migration tool from rough idea to a clear launch post.” |
| [`$brainstorm`](skills/brainstorm/SKILL.md) | “Find genuinely different ways to let developers try our pipeline before adding API keys.” |
| [`$combine`](skills/combine/SKILL.md) | “What could our B2B billing settings borrow from git diffs and commits?” |
| [`$concept`](skills/concept/SKILL.md) | “Turn per-PR backend deploy previews into a crisp product concept with clear non-goals.” |
| [`$name`](skills/name/SKILL.md) | “Name our pre-deploy migration checker so it reads cleanly in CLI flags and docs.” |
| [`$pitch`](skills/pitch/SKILL.md) | “Give me a two-minute pitch to pilot webhook contract tests in CI.” |

### Writing and alignment

| Skill | Try asking |
| --- | --- |
| [`$write`](skills/write/SKILL.md) | “Write the v1-to-v2 payments API deprecation guide for on-call engineers.” |
| [`$edit`](skills/edit/SKILL.md) | “Tighten this architecture RFC without softening the benchmark caveats.” |
| [`$persuade`](skills/persuade/SKILL.md) | “Make the case for incremental design-token migration to engineers worried about churn.” |
| [`$correspond`](skills/correspond/SKILL.md) | “Draft a reply to this enterprise customer asking for a v1 API extension without promising an SLA.” |
| [`$rehearse`](skills/rehearse/SKILL.md) | “Play a skeptical staff engineer reviewing my caching RFC.” |

## Design specialists

Try two illustrative PDE examples. Vary schema backfill duration in the
[interactive rollout schedule](skills/design/examples/rollout-schedule.html)
to see when v2.4 misses the deploy freeze. Use the
[checkout failover map](skills/design/examples/service-map.svg) to decide
whether failover is safe while the webhook worker is degraded.

### Product UX and interface systems

| Skill | Try asking |
| --- | --- |
| [`$web-design`](skills/web-design/SKILL.md) | “Build a responsive billing settings screen that handles empty, loading, and error states cleanly.” |
| [`$design-system`](skills/design-system/SKILL.md) | “Turn these recurring table and status patterns into reusable tokens and components.” |
| [`$typography`](skills/typography/SKILL.md) | “Align long feature names with tabular prices and latencies on our usage screen.” |
| [`$interactive`](skills/interactive/SKILL.md) | “Let engineers vary token-bucket burst size to see exactly when 429 retries pile up.” |
| [`$design-critique`](skills/design-critique/SKILL.md) | “What hurts usability most on this deploy modal? Show me a stronger version.” |
| [`$simplify-interface`](skills/simplify-interface/SKILL.md) | “Make this role-permissions matrix scannable without hiding billing and SSO exceptions.” |

### Visual thinking and technical explanation

| Skill | Try asking |
| --- | --- |
| [`$present`](skills/present/SKILL.md) | “Turn these incident notes into the clearest visual summary for leadership.” |
| [`$visualize`](skills/visualize/SKILL.md) | “Turn this token-refresh spec into a visual that makes clock-skew 401s obvious.” |
| [`$diagram`](skills/diagram/SKILL.md) | “Draw our release pipeline showing parallel checks, migration locks, and rollback loops.” |
| [`$data-visualization`](skills/data-visualization/SKILL.md) | “Chart checkout volume alongside conversion rate and p95 latency without hiding variance.” |
| [`$slides`](skills/slides/SKILL.md) | “Build an editable ten-minute deck making the case for two sprints on CI speed.” |
| [`$editorial-design`](skills/editorial-design/SKILL.md) | “Structure our API reference and handbook for both sequential reading and fast search.” |
| [`$adapt`](skills/adapt/SKILL.md) | “Adapt this breaking webhook notice into a two-line CLI warning and a customer email.” |

### Brand, visual, and narrative craft

| Skill | Try asking |
| --- | --- |
| [`$moodboard`](skills/moodboard/SKILL.md) | “Compare three distinct visual directions tested on our real filter bar and data table.” |
| [`$art-direction`](skills/art-direction/SKILL.md) | “Build one recognizable visual language across our app UI, docs, and release cards.” |
| [`$illustrate`](skills/illustrate/SKILL.md) | “Illustrate how copy-on-write storage snapshots share unchanged blocks during a write.” |
| [`$storyboard`](skills/storyboard/SKILL.md) | “Storyboard a four-frame demo proving zero-downtime migration under live traffic.” |
| [`$infographic`](skills/infographic/SKILL.md) | “Summarize our quarterly activation counts and rates in one standalone graphic.” |
| [`$voice`](skills/voice/SKILL.md) | “Use our best CLI errors and docs to establish a clear, blame-free product voice.” |
| [`$story`](skills/story/SKILL.md) | “Turn how preview environments caught a checkout bug into a crisp customer story.” |
| [`$creative-constraints`](skills/creative-constraints/SKILL.md) | “Redesign the analytics view with zero modals and answers readable in five seconds.” |

### Comprehension and quality review

| Skill | Try asking |
| --- | --- |
| [`$reader-test`](skills/reader-test/SKILL.md) | “Can a fresh developer using SDK v2 tell from this notice whether they must upgrade?” |
| [`$visual-audit`](skills/visual-audit/SKILL.md) | “Audit the exported dashboard for mismatched axes, low contrast, and keyboard traps.” |
| [`$creative-critique`](skills/creative-critique/SKILL.md) | “Where does our launch page slip into generic SaaS claims, and what revision fixes it?” |

## Engineering specialists

| Skill | When to use it |
| --- | --- |
| [`$rediscover`](skills/rediscover/SKILL.md) | Revisit what users need and test a fundamentally different software solution. |
| [`$subtract`](skills/subtract/SKILL.md) | Test whether an entire layer or dependency can disappear while its guarantees hold. |
| [`$constrain`](skills/constrain/SKILL.md) | Redesign an interface or type so callers cannot express an invalid state. |
| [`$clean-room`](skills/clean-room/SKILL.md) | Independently build a compatible replacement from observable behavior and specs. |
| [`$tournament`](skills/tournament/SKILL.md) | Compare independent implementations against the same workload and guarantees. |
| [`$speed-limit`](skills/speed-limit/SKILL.md) | Find how fast a workload can run on target hardware and pursue clean-sheet speedups. |
| [`$oracle`](skills/oracle/SKILL.md) | Build an independent, executable reference that settles which results are correct. |
| [`$contract`](skills/contract/SKILL.md) | Verify a consumer against real producer behavior across supported versions. |
| [`$simulate`](skills/simulate/SKILL.md) | Vary concurrency, retries, and failure order in isolation, then replay violations. |
| [`$counterexample`](skills/counterexample/SKILL.md) | Find a small, replayable input or sequence that disproves a correctness claim. |
| [`$isolate`](skills/isolate/SKILL.md) | Reduce an observed failure or regression to the smallest controlled reproducer. |
| [`$mutate`](skills/mutate/SKILL.md) | Inject a plausible fault in isolation and prove developers' normal checks catch it. |
| [`$impact`](skills/impact/SKILL.md) | Find the fastest checks that reliably catch regressions in a specific change. |
| [`$shift-left`](skills/shift-left/SKILL.md) | Turn a review or postmortem correction into an earlier automated catch. |
| [`$cutover`](skills/cutover/SKILL.md) | Plan and rehearse migrating implementations, mid-flight recovery, and retirement. |
| [`$eval`](skills/eval/SKILL.md) | Compare how fresh agents perform repeatable tasks with and without a change. |

## Investigation specialists

| Skill | Try asking |
| --- | --- |
| [`$deep-research`](skills/deep-research/SKILL.md) | “Does self-serve SSO actually lift enterprise conversion across our cohorts?” |
| [`$fact-check`](skills/fact-check/SKILL.md) | “Check whether our README claim that every API request finishes under 200 ms still holds.” |
| [`$trace-source`](skills/trace-source/SKILL.md) | “Trace where `MAX_BATCH = 50` came from in git history and whether the limit still applies.” |
| [`$triangulate`](skills/triangulate/SKILL.md) | “Did Safari checkout errors really drop to zero, or did the client telemetry bundle break?” |
| [`$reconcile`](skills/reconcile/SKILL.md) | “Why do Stripe and our internal billing table disagree on this month's MRR?” |
| [`$hypothesize`](skills/hypothesize/SKILL.md) | “What competing causes could explain checkout p95 latency doubling at 14:00 UTC?” |
| [`$experiment`](skills/experiment/SKILL.md) | “Design a fair comparison of inline form validation versus summary error banners.” |
| [`$survey`](skills/survey/SKILL.md) | “Map local-first web sync approaches by conflict handling, auth, and migration tradeoffs.” |
| [`$timeline`](skills/timeline/SKILL.md) | “Reconstruct the deploy, worker lag, and alert order for last night's incident.” |
| [`$unknowns`](skills/unknowns/SKILL.md) | “What unverified limits could blow up our plan to move search onto an edge worker?” |

## Operations specialists

| Skill | Try asking |
| --- | --- |
| [`$accomplish`](skills/accomplish/SKILL.md) | “Carry this authorized vendor onboarding request through to verified completion.” |
| [`$action-plan`](skills/action-plan/SKILL.md) | “Sequence the mobile billing release so app-store review and backend migrations align by Friday.” |
| [`$coordinate`](skills/coordinate/SKILL.md) | “Align backend migration, feature-flag flip, and docs across time zones with zero handoff gap.” |
| [`$prepare`](skills/prepare/SKILL.md) | “Audit env vars, permissions, and security packet links before production launch.” |
| [`$source`](skills/source/SKILL.md) | “Shortlist transactional email providers under $100/month with fast login-link delivery.” |
| [`$negotiate`](skills/negotiate/SKILL.md) | “Prepare our renewal counteroffer to trade an annual commit for lower overage rates.” |
| [`$unblock`](skills/unblock/SKILL.md) | “Why is the release PR stuck on required checks when every test passes?” |
| [`$follow-up`](skills/follow-up/SKILL.md) | “Check whether the SSO vendor already posted metadata in the portal before we nudge them.” |
| [`$contingency`](skills/contingency/SKILL.md) | “At what exact point during the billing cutover does our feature-flag rollback stop working?” |
| [`$confirm`](skills/confirm/SKILL.md) | “The deploy CLI timed out—verify whether the new SHA is live without triggering a second rollout.” |
| [`$retrospective`](skills/retrospective/SKILL.md) | “Run a blameless postmortem on the staging env-var drift and name checks to shift left.” |

## Learning specialists

| Skill | Try asking |
| --- | --- |
| [`$diagnose`](skills/diagnose/SKILL.md) | “What mental-model gap explains why I keep expecting `Promise.all` to run sequentially?” |
| [`$curriculum`](skills/curriculum/SKILL.md) | “Give me a two-week onboarding path to safely own backend API changes in this repo.” |
| [`$socratic-tutor`](skills/socratic-tutor/SKILL.md) | “Help me figure out when a retry is safe. Ask one question at a time and hint only if I stall.” |
| [`$distill`](skills/distill/SKILL.md) | “Build an interactive article that lets me predict when exponential smoothing lags.” |
| [`$analogy`](skills/analogy/SKILL.md) | “Explain database MVCC snapshots using git branches and show exactly where the analogy breaks.” |
| [`$worked-example`](skills/worked-example/SKILL.md) | “Walk me through calculating tail-latency fan-out across ten parallel service calls.” |
| [`$practice`](skills/practice/SKILL.md) | “Drill me on turning vague customer complaints about speed into concrete follow-up questions.” |
| [`$quiz`](skills/quiz/SKILL.md) | “Test what I know unaided about HTTP `Cache-Control` and CDN `Age` headers.” |
| [`$teach-back`](skills/teach-back/SKILL.md) | “Listen to my explanation of bucket replication versus backups and challenge it as an on-call peer.” |
| [`$transfer`](skills/transfer/SKILL.md) | “Test whether I can spot retry-storm patterns in a webhook consumer—and when jitter stops helping.” |
| [`$retention`](skills/retention/SKILL.md) | “Help me retain Postgres migration lock hazards so I spot them live in PR diffs.” |

## Standalone skills

These cover specific tools and formats. `$learn` also points to `$distill`
and `$socratic-tutor` for dedicated teaching tasks.

| Skill | Try asking |
| --- | --- |
| [`$blood`](skills/blood/SKILL.md) | “Write and test a Blood package using typed effects and `blood test`.” |
| [`$bloodshot`](skills/bloodshot/SKILL.md) | “Direct, render, and QA a 3D path-traced film with synced audio in Bloodshot.” |
| [`$distill`](skills/distill/SKILL.md) | “Write an interactive article that lets me predict when smoothing will lag.” [Try the example](skills/distill/examples/exponential-moving-averages.html). |
| [`$freehand`](skills/freehand/SKILL.md) | “Rewrite this prompt or skill so the agent can find a stronger approach.” |
| [`$github`](skills/github/SKILL.md) | “Draft a PR that lets a reviewer judge whether the retry fix works.” |
| [`$socratic-tutor`](skills/socratic-tutor/SKILL.md) | “Guide me through this proof or concurrency invariant one question at a time.” |
| [`$statechart`](skills/statechart/SKILL.md) | “Model this workflow in TLA+ and check whether a retry can revive a cancelled job.” |

## Catalog maintenance

Run `just skills` to list packages and `just check` to verify the checkout.
[Toolkit trials](experiments/toolkits.md) describe lightweight routing and
response checks across the six toolkits. The [simulated workshop desk](experiments/venue/README.md)
remains as a general-purpose authorization spillover test.

The [December 2026 archive](archive/2026-12-20/README.md) holds the eight
retired packages, their tools, and recovery instructions.

The [trial scores](experiments/public-skills.json) and [probes](experiments/public_probes/)
cover the [original catalog](https://github.com/wcygan/agent-skills/tree/d0ea9ff05491b51692dcd9d4f4c6ebb5daaa8f6f/skills).
Run `python3 experiments/score_public.py` to reproduce those historical decisions.

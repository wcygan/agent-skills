# Agent Skills

A Product, Design, and Engineering toolkit for agent-supported software teams
building high-quality, easy-to-use, and easy-to-maintain applications—with
general-purpose utility as a natural byproduct.

Describe the outcome you want. A short request is enough. The agent chooses
the skills that fit. Name one if you want it to lead. To use several, write a
sentence such as “Use `$investigate`, then finish with `$write`.” Some clients
load only one skill from a bare list of names.

There are 34 skills, each with a different job. Many hold optional guides that
the agent opens when a task calls for more depth.

Work stays in the conversation by default. Existing approval boundaries apply
to every helper, and only one agent performs an external action. If a deploy
times out, the agent checks what is live before trying again. Asking whether a
release is ready stops at a recommendation.

Agents choose better when they can see every description. These settings help
two clients show them all alongside your other skills. Restart them afterward.

| Client | Setting |
| --- | --- |
| Codex | `omit_skill_descriptions = false` under `[features]` in `~/.codex/config.toml` |
| Codex | `max_context_tokens = 10000` under `[skills]` in the same file |
| Claude Code | `"skillListingBudgetFraction": 0.08` in `~/.claude/settings.json` |

Pi and Antigravity show descriptions by default. After installing, run
`just harnesses` to check what each client loaded.

## Product and decisions

| Skill | Try asking |
| --- | --- |
| [`$product`](skills/product/SKILL.md) | “One day until beta and three partners are blocked on SSO. What ships now and what waits?” |
| [`$decide`](skills/decide/SKILL.md) | “Should we keep Postgres queues or move to a managed broker this quarter? Record why.” |
| [`$write`](skills/write/SKILL.md) | “Draft a reply to this customer asking for a v1 API extension without promising an SLA.” |

## Design

Vary the backfill duration in the
[interactive rollout schedule](skills/design/examples/rollout-schedule.html)
to see when v2.4 misses the deploy freeze. Use the
[checkout failover map](skills/design/examples/service-map.svg) to decide
whether failover is safe while the webhook worker is degraded.

| Skill | Try asking |
| --- | --- |
| [`$design`](skills/design/SKILL.md) | “Give our observability product a few distinct looks, tested on the real data table.” |
| [`$web-design`](skills/web-design/SKILL.md) | “Build a responsive billing screen that handles empty, loading, and error states.” |
| [`$design-system`](skills/design-system/SKILL.md) | “Turn these recurring table and status patterns into shared tokens and components.” |
| [`$design-critique`](skills/design-critique/SKILL.md) | “What hurts usability most on this deploy modal? Show me a stronger version.” |
| [`$visual-audit`](skills/visual-audit/SKILL.md) | “Audit the exported dashboard for mismatched axes, low contrast, and keyboard traps.” |
| [`$present`](skills/present/SKILL.md) | “Draw our release pipeline with parallel checks, migration locks, and rollback.” |
| [`$html-brief`](skills/html-brief/SKILL.md) | “Turn this comparison into a clean, printable standalone HTML brief.” [Try the example](skills/html-brief/examples/comparison-brief.html). |
| [`$whitepaper`](skills/whitepaper/SKILL.md) | “Typeset this architecture whitepaper in Typst with booktabs tables and matching vector figures.” [See the example](skills/whitepaper/examples/quorum-whitepaper.typ). |
| [`$data-visualization`](skills/data-visualization/SKILL.md) | “Chart checkout volume beside conversion rate and p95 latency without hiding variance.” |
| [`$interactive`](skills/interactive/SKILL.md) | “Let engineers vary token-bucket burst size and see when 429 retries pile up.” |

## Engineering

| Skill | Try asking |
| --- | --- |
| [`$engineer`](skills/engineer/SKILL.md) | “Fix duplicate charges when concurrent webhook retries hit checkout.” |
| [`$rediscover`](skills/rediscover/SKILL.md) | “Do we need this sync layer at all? What would we build if we started today?” |
| [`$speed-limit`](skills/speed-limit/SKILL.md) | “How fast could this import run on our hardware? Get us close.” |
| [`$counterexample`](skills/counterexample/SKILL.md) | “Prove or break the claim that this parser ignores how its input is chunked.” |
| [`$contract`](skills/contract/SKILL.md) | “Check that mobile SDK v2 works with the new orders API while both are live.” |
| [`$statechart`](skills/statechart/SKILL.md) | “Model this workflow in TLA+ and check whether a retry can revive a cancelled job.” |
| [`$clean-room`](skills/clean-room/SKILL.md) | “Build a compatible replacement from the public spec without reading their code.” |
| [`$github`](skills/github/SKILL.md) | “Draft a PR that lets a reviewer judge whether the retry fix works.” |

## Evidence

| Skill | Try asking |
| --- | --- |
| [`$investigate`](skills/investigate/SKILL.md) | “Why do Stripe and our billing table disagree on this month's MRR?” |
| [`$fact-check`](skills/fact-check/SKILL.md) | “Does our README claim that every request finishes under 200 ms still hold?” |
| [`$deep-research`](skills/deep-research/SKILL.md) | “Map local-first sync approaches by conflict handling, auth, and migration cost.” |
| [`$experiment`](skills/experiment/SKILL.md) | “Design a fair comparison of inline validation and a summary error banner.” |

## Getting things done

| Skill | Try asking |
| --- | --- |
| [`$accomplish`](skills/accomplish/SKILL.md) | “The deploy timed out. Find out whether the new version is live before anyone retries.” |
| [`$prepare`](skills/prepare/SKILL.md) | “We launch in three weeks. What could sink it, and when does rollback stop working?” |

## Learning

| Skill | Try asking |
| --- | --- |
| [`$learn`](skills/learn/SKILL.md) | “Help me figure out when a retry is safe. Ask one question at a time.” |
| [`$distill`](skills/distill/SKILL.md) | “Write an interactive article that lets me predict when smoothing will lag.” [Try the example](skills/distill/examples/exponential-moving-averages.html). |

## Tools and languages

| Skill | Try asking |
| --- | --- |
| [`$freehand`](skills/freehand/SKILL.md) | “Rewrite this prompt or skill so the agent can find a stronger approach.” |
| [`$blood`](skills/blood/SKILL.md) | “Write and test a Blood package using typed effects and `blood test`.” |
| [`$bloodshot`](skills/bloodshot/SKILL.md) | “Direct, render, and check a path-traced film with synced audio in Bloodshot.” |
| [`$t3-code`](skills/t3-code/SKILL.md) | “Configure T3 Code worktree actions in `t3.json` or check why a background service won’t connect.” |
| [`$swarm`](skills/swarm/SKILL.md) | “Use parallel DeepSeek workers in T3 Code to add CSV and JSON exports, then review and test the combined change.” |

## Catalog maintenance

Run `just skills` to list packages and `just check` to verify the checkout.
[Routing trials](experiments/toolkits.md) check whether agents find the right
skill from an ordinary request. The [simulated workshop desk](experiments/venue/README.md)
remains as a general-purpose authorization spillover test.

[Why the catalog is small](.agents/skills/catalog-maintenance/references/evidence.md)
collects the research behind it. The [consolidation trial](experiments/consolidation/README.md)
compares it with the larger catalog it replaced. Looking for an old skill?
The [29 December archive](archive/2026-12-29/README.md) says where each went.

The [20 December archive](archive/2026-12-20/README.md) holds the eight
retired packages, their tools, and recovery instructions.

The [trial scores](experiments/public-skills.json) and [probes](experiments/public_probes/)
cover the [original catalog](https://github.com/wcygan/agent-skills/tree/d0ea9ff05491b51692dcd9d4f4c6ebb5daaa8f6f/skills).
Run `python3 experiments/score_public.py` to reproduce those historical decisions.

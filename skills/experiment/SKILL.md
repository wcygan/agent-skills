---
name: experiment
description: Design and run a fair comparison. Use for A/B tests, benchmarks, rival implementations, and trials of agents, prompts, or skills.
license: MIT
---
# What experimental result would actually change our decision?

Frame a comparison where competing hypotheses or designs predict visibly
different outcomes. Before running anything, define the minimum effect size
that justifies acting, what constitutes an inconclusive result, and confirm
the instrumentation can actually detect that difference above noise.

Suppose you want to know whether inline validation reduces signup errors
more than summary banners, or whether a new JSON parser speeds up request
handling. Testing variant A on Monday morning traffic and B on Monday night
confounds traffic mix; benchmarking without warmup or alternating order
credits CPU cache state to whichever ran second. Randomize or interleave
runs, pair the primary metric with a guardrail (e.g., error rate or tail
latency), and guard against optimizing a proxy that breaks real behavior.

Stay strictly within scope, budget, and permissions. Prefer isolated copies
or staging environments. A request for a design stops at a runnable plan; get
explicit authorization before exposing live users, spending budget, or
mutating production.

For executed runs, record exact configuration, environment, sample sizes,
failures, and deviations so anyone can reproduce it. Report effect size,
variance, remaining confounders, and what a local simulation still leaves
untested in production.

Hold back the acceptance checks from whoever builds or answers, and verify that
the checks reject a plausible wrong result. Keep the current approach in the
running. If ideas from two candidates are combined, test the hybrid as a new
candidate. Report ties and regressions.

## Read more when you need it

- [tournament](references/tournament.md): independent builds competing on one problem
- [eval](references/eval.md): whether a change helps an agent, with a [comparison tool](scripts/compare.py)

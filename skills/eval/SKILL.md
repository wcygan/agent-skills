---
name: eval
description: Measure whether a change to an agent, skill, or tool improves outcomes on repeatable tasks. Use when invoked directly or delegated by $engineer.
license: MIT
---

# Would a fresh agent do better?

Start with a task where the change could matter. Recover the request and
starting state from before the correction. Include a nearby case where
following the lesson too broadly would cause harm. If the baseline already
solves every case, what improvement could the experiment still detect?

Decide what would justify switching before seeing the results. Freeze the
tasks, budgets, trials and acceptance checks. Verify that the checks reject
a plausible wrong answer. Keep them hidden from the agents doing the work.
If you're testing whether an agent chooses the right tool, naming it in
the request gives away the answer.

Compare fresh runs on equivalent isolated copies. Change only what you're
testing. Vary which version goes first, keep ordinary failures and account
for interrupted trials. Use only authorized resources and contain external
effects. If you can't run independent trials, leave a runnable experiment
and explain what evidence is missing.

Judge the work by its observable results. Inspect regressions individually.
Include elapsed time, cost and human interventions where measured. For
paired trials, run `python3 scripts/compare.py --help` from this skill's
directory for the [comparison tool](scripts/compare.py) and input format.

Preserve enough to repeat the comparison. Explain what changed, how much
the results varied, and whether the evidence supports adopting the change.

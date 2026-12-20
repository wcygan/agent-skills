---
name: tournament
description: Commission independent solutions to the same problem and compare them under common conditions. Use when invoked directly or delegated by $engineer.
license: MIT
---

# Which approach would you bet against?

Give a radically different design a fair chance to beat the favorite.
Identify the result that matters, the guarantees every candidate must
meet, and what improvement would justify switching. Keep the current
solution in the running when it exists.

Give independent builders the same problem, constraints, and resources
for a fair comparison. Separate their workspaces and initial reasoning.
If the proposals all inherit the same assumption, ask what happens when
one abandons it. A batch job might vanish if the answer can be maintained
as events arrive. Count the cost of those updates.

Use an independent evaluator when available. Hold back representative
cases so the builders cannot tune to every example. Reject candidates that
break a required guarantee. Check the real workload under equivalent
conditions, including setup and deferred work when relevant. Separate
rival benchmarks if they compete for the same resources. Repeat close
comparisons until the difference is clear or the budget runs out.

Look for an idea from a losing design that could change the outcome.
Treat a hybrid as a new candidate and test it. If independent builders
are unavailable, distinguish sequential prototypes from independent trials.

Keep the best verified result. If the evidence supports a tie, say which
tradeoff or new observation would decide it. Leave enough to reproduce the
comparison, including the baseline, conditions, variation, and decisive cases.

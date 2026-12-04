# Performance measurement

What difference would change the decision? A rough estimate, a tail latency
target, and a claim about a small speedup need different evidence. Match the
workload, metric, precision, and stopping rule to the claim. Label exploratory
findings so a later comparison can test them independently.

## What did the timer measure?

Check where the work actually happens. Queued work may finish after the
timer stops. Retries, dropped requests, and incorrect results can make a
candidate look fast. A saturated load generator may hide a real improvement.
Profiling separately can help when instrumentation changes the timing.

For a rerun, preserve the conditions that could move the result. These often
include revision, build mode, hardware, data size, concurrency, cache state,
warmup, and what constitutes an independent observation.

## Could something else explain the gap?

Use comparable inputs and conditions. Randomizing or alternating order can
reduce drift. Pairing runs on the same inputs can expose differences hidden by
workload variation. Separate cold and warm results when both matter. If a
measurement changes, rerun the affected comparisons on a common basis.

Choose repetitions and a summary that can resolve the decision within budget.
A single run may establish feasibility. A small speedup needs evidence about
noise. A median can hide slow requests that dominate the user experience.

Give units, sample counts, variability, and relevant errors. If the evidence
still allows both a useful gain and a meaningful loss, the comparison remains
inconclusive. Connect a measured bottleneck or microbenchmark to the actual
user path before claiming an end-to-end improvement.

Adapted from Lauren Tan's Pstack [benchmark-checklist](https://github.com/cursor/plugins/tree/1e5c90a4b6f249917bd21fe361b3a2a7deb741b8/pstack/skills/benchmark-checklist) and [hillclimb playbook](https://github.com/cursor/plugins/blob/1e5c90a4b6f249917bd21fe361b3a2a7deb741b8/pstack/skills/poteto-mode/playbooks/hillclimb.md). [MIT license](LICENSE.txt).

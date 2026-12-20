---
name: speed-limit
description: Find how fast a workload can run on target hardware from first principles. Use when invoked directly or delegated by $engineer.
license: MIT
---

# How fast could this be?

If the implementation disappeared and only the required behavior remained,
what would you build for this machine?

Define the result that counts, the workload, the metric, and the resources
available. Separate real constraints from decisions inherited from the
current design. Use the existing system as a baseline and a source of
correctness cases, including rare ones.

Work toward the limit from both directions.

**From the problem.** What information must a correct solution acquire,
what must it produce, and what must happen in sequence? Derive the tightest
bound you can defend. Show the assumptions and units. Try to break the
argument with a different algorithm or representation. A measured hardware
rate gives an estimate. A limit on one design may say little about another.

**From the machine.** Build the fastest correct path you can within scope.
Give a clean-sheet design a serious chance. Eliminate work before making it
cheaper. Share the behavior and tests across platforms. Let each target have
its own algorithm, data layout, or entire implementation when that wins.
Code duplication alone is no reason to reject a faster design.

Use the gap to choose the next experiment. After a breakthrough, ask what
now dominates and which parts of the system can disappear. If a design
stalls, challenge its premises. Keep pursuing credible gains within budget,
even after a large speedup.

Compare repeated end-to-end runs on each available target under equivalent
conditions. Verify the result independently. Account for work moved into
setup, updates, or another process. Label shortcuts that change the contract
as separate experiments.

Show the baseline, the fastest verified result, and the strongest defensible
limit side by side. Explain how to reproduce the result, what still costs
time, and what stopped the search. Say when the true limit remains unknown.

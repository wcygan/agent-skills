---
name: impact
description: Find the fastest checks for a change and verify which regressions they catch. Use when invoked directly or delegated by $engineer.
license: MIT
---

# How soon could we learn this change is wrong?

Start with the exact change a developer wants to validate. Trace what
consumes it, including dependencies that only show up during a build or
at runtime. Which check would first reveal each consequential failure?
An inexpensive check with a clear diagnosis can be worth running first
even when the full suite is mandatory.

Consider a shared template moved between packages. Looking up its new
path can find every new consumer and still miss the package that now
ships without it. Try the move with one old reference left behind.
Check whether the selected command actually exercises that consumer.
Can the command report success when it found no tests?

Compare the proposed selection with broader validation on representative
changes and known regressions. Investigate failures the focused checks
miss. If both runs accept a known regression, fix the coverage gap
before trusting their agreement. Include the cost of choosing and
preparing the checks when measuring time to useful feedback.

Keep required checks intact. Fall back to broader validation when the
comparison is incomplete or the selection logic itself changes. Leave
a repeatable way to run the focused checks, explain why they apply,
and identify what still needs wider coverage.

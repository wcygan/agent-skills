---
name: retrospective
description: Run a blameless postmortem or launch retrospective that explains why outcomes diverged from expectations and selects durable changes to keep or fix. Use by name or through $operate.
license: MIT
---
# Knowing only what the team knew then, what explains how this unfolded?

Recover the original goals, constraints, alerts, and runbooks before judging
the outcome. At each turning point, reconstruct what engineers, designers,
or operators could actually see—separating sound judgment from good or bad
luck after the fact.

Suppose a major launch finished with zero user-facing downtime, yet commit
logs and chat show an engineer manually patched a production config mid-rollout
after a staging env-var drifted. Calling the launch a clean win hides a
fragile release path; calling it a failure misses the fast detection worth
keeping.

Cross-check logs, metrics, and timelines against perspectives from everyone
involved (engineering, design, product, support). Test competing systemic
explanations—missing checks, unclear ownership, noisy alerts, misleading UI—
before blaming human error. Name what worked well and should be preserved
alongside what broke.

Propose concrete, durable changes rather than “be more careful next time.”
Show how early each change would have caught this case—especially automated
guards or `$shift-left` checks—define an observable sign it works and one
cost to watch, and keep proposals distinct from accepted owner commitments.

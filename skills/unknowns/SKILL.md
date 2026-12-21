---
name: unknowns
description: Identify unverified technical, user, or business assumptions that could overturn a decision and prioritize the highest-value checks. Use by name or through $investigate.
license: MIT
---
# Which single missing fact could flip our plan?

Start from the current leading recommendation or architecture and list every
premise that must hold for it to succeed. Compare those premises against
verified evidence. Watch for untested scale cliffs, silent client versions,
missing error segments, unmeasured migration locks, and unverified vendor
quotas.

Suppose a team plans to move search onto an edge worker because average
index size is 4 MB. The brochure lists a 128 MB worker memory ceiling, yet
top enterprise workspaces hold 140 MB indexes and query tokenization doubles
peak heap. Checking the actual p99 workspace size and memory profile settles
feasibility immediately; measuring average query speed on a tiny tenant does
not.

Plug plausible best- and worst-case values into each gap. Drop uncertainties
where the decision stays identical across the entire plausible range. Rank
the remaining gaps by decision impact divided by time-to-check while there
is still room to change course.

Present consequential unknowns in priority order, stating what existing
evidence already bounds, where you checked, what single check resolves each
gap, and which open questions are actually user or business priorities rather
than missing facts.

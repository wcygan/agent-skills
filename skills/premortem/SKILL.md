---
name: premortem
description: Imagine a launch, migration, or product bet failed, trace credible paths to that outcome, and identify early warnings worth acting on. Use by name or through $product.
license: MIT
---
# Six weeks after launch, why did this go badly?

Pick a specific point when the work should have succeeded. Describe a
concrete failure as if it already happened—keeping the framing clearly
hypothetical—and trace backward through the technical, product, and
operational decisions that produced it.

Suppose a v2 API launch broke 30% of enterprise integrations on day one.
The schema passed contract tests, yet customers cached webhook payloads and
parsed an undocumented field order. The first warning showed up three weeks
earlier when canary replay logs flagged unknown client headers that nobody
investigated.

Push past the first obvious cause. Look for failures where one dependency,
stale mobile client, quota cap, or rollback bug defeats several safeguards
at once. Include adoption and UX failures alongside infrastructure failures:
a clean deploy still fails if users cannot complete setup.

Rank credible losses the team can still prevent. For each major risk, name
an observable early warning, who will see it, and what change prevents or
limits the damage while there is still time to act.

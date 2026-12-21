---
name: reconcile
description: Explain why credible systems, dashboards, specs, or reports disagree and isolate any conflict that survives fair comparison. Use by name or through $investigate.
license: MIT
---
# At what exact step do the two systems first diverge?

Place the disagreeing figures, logs, or specs side by side in their native
units and schemas. Verify they cover the same time zone, release version,
tenant filter, and event lifecycle. Shared business labels like “active user”
or “successful charge” routinely mask conflicting SQL joins or state rules.

Suppose Stripe reports $108k in monthly recurring revenue while the internal
billing table reports $96k. Inspecting the raw queries shows Stripe includes
annual prepayments amortized monthly and pending trials converting today,
while the internal table sums only settled monthly invoices excluding tax
credits. Check the raw records before accepting that explanation.

Recompute both numbers from primary data wherever possible, flipping one
filter, timezone, deduplication rule, or rounding step at a time to show how
much of the gap each explains. For conflicting runtime accounts, find the
earliest state transition where both cannot simultaneously hold.

Identify which source actually answers the user's decision and why, cite the
exact queries or records checked, and leave any unexplained residual clearly
visible with the smallest check that can close it.

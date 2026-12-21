---
name: sensitivity
description: Find the thresholds where a product, pricing, or architecture recommendation flips and identify which uncertain inputs are worth checking. Use by name or through $product.
license: MIT
---
# How far does an assumption have to move to flip the call?

Reproduce the baseline comparison behind the recommendation before varying
anything. Separate inputs backed by measurements from rough estimates, then
find which inputs can actually reverse the preferred choice.

Suppose an AI feature runs on a hosted model at $0.012 per task versus a
dedicated GPU cluster at $2,400/month. Costs cross at 200,000 tasks/month,
so at 110,000 tasks the hosted API looks cheaper. Yet if peak traffic hits
40 concurrent requests during Monday logins and the hosted tier throttles at
25, the latency and rate-limit ceiling flips the choice long before unit cost
does.

Test values on both sides of each decisive boundary—cost, concurrency,
conversion, churn, latency—and state what happens at equality. Move linked
assumptions together when traffic, retries, and infra spend scale in tandem,
and exclude impossible combinations.

Report which choices hold across the plausible range. Where a call is fragile,
name the cheapest measurement or spike that resolves the sensitive variable
before committing. Wide uncertainty in a variable that never flips the call
is not worth researching further.

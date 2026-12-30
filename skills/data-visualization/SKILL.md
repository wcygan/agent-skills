---
name: data-visualization
description: Build an accurate chart or standalone data graphic. Use when readers need to compare quantities, trends, or distributions.
license: MIT
---
# Which comparison could actually change the product or engineering decision?

Verify what each metric counts, who or what enters the denominator, and over
what exact window. Check for definition shifts, sampling changes, or missing
buckets—an unlogged interval plotted as zero looks like an outage or a
conversion crash.

Suppose a checkout flow handles 2,000 sessions in May with 400 completions
(20%) and 4,000 sessions in June after a top-of-funnel campaign with 520
completions (13%). Total purchases climbed while conversion rate fell.
Growth teams and infra teams need different comparisons; if both matter,
show counts and rates together with explicit sample sizes. For latency or
benchmarks, show percentiles (p50/p95/p99) or variance rather than hiding
tail pain behind an average.

Anchor the chart around the decisive comparison. Use common aligned scales,
start bar axes at zero, label key series directly instead of forcing legend
hunting, and keep error bars or confidence intervals visible whenever noise
could flip the winner.

Recompute one headline figure directly from the raw data, inspect the chart
at delivery size, and verify that the visual impression matches the numbers
and states any window or segment exclusions plainly.

If the graphic will be shared without its surrounding text, put the claim,
units, dates, sample sizes, scope limits, and source on the image itself. Show
rates with their numerators and denominators. A row of growing icons can hide a
falling rate. Inspect the exported image alone, at mobile and desktop sizes and
without color, and provide a text equivalent.

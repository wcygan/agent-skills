---
name: deep-research
description: Investigate a complex product, architectural, user, or market question across primary sources and build a defensible answer. Use by name or through $investigate.
license: MIT
---
# Which finding would actually change our call?

Split the question along the fault lines where different evidence would
lead to different product or engineering decisions. Follow the uncertainty
that matters most, and let surprising primary evidence redirect what you
inspect next rather than sticking to an initial outline.

Suppose a team asks whether adding self-serve SSO increases enterprise
conversion. Higher signups after launch could just be existing team admins
switching login methods. Compare paid workspace upgrades against cohorts
without SSO, inspect support and auth logs, and check whether pricing or
onboarding changed during the same window.

Go past blog summaries and vendor marketing to primary artifacts: source
code, RFCs, benchmarks, raw telemetry, issue trackers, changelogs, and real
user records. Inspect how metrics were defined, actively seek the strongest
evidence against your emerging conclusion, and flag gaps that limit how well
findings transfer. Get permission before contacting anyone externally.

Lead with the strongest answer the evidence supports, cite each primary
source right beside its claim, separate inference from observation, and stop
once further searching is unlikely to move the decision.

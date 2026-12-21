---
name: hypothesize
description: Develop competing explanations for a product anomaly, outage, or metric shift and identify observations that distinguish them. Use by name or through $investigate.
license: MIT
---
# What else would we observe if this explanation were true?

State the observed pattern neutrally without smuggling a cause into the
description. Check it against a sensible baseline (same day of week, prior
release, unaffected region) and verify that a logging, schema, or dashboard
change did not fabricate the shift.

Suppose checkout p95 latency doubled at 14:00 UTC. One explanation is a
slow query introduced by the 13:45 deploy; another is lock contention from a
scheduled backfill; a third is an upstream payment-gateway slowdown. The
deploy hypothesis predicts higher DB CPU inside the new endpoint; the
gateway hypothesis predicts fast DB queries paired with long outbound HTTP
spans. One distributed trace immediately separates them.

Generate genuinely distinct explanations—including multi-factor causes—that
make opposing predictions. For each leading hypothesis, name a concrete
observation that would falsify or weaken it, and prioritize checks where the
top candidates directly disagree.

Weigh each explanation against the actual logs, metrics, or code you inspect.
Keep predictions strictly separate from verified observations, and where the
current record cannot separate survivors, propose the single most decisive
check and how each outcome changes the picture.

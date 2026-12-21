---
name: steelman
description: Build the strongest defensible case for a competing product, design, or technical position and locate where fair disagreement turns. Use by name or through $product.
license: MIT
---
# Would a thoughtful advocate recognize this argument as their best case?

Gather the strongest evidence for the position and the user or engineering
value it protects. Use proponents' own words when available, and distinguish
what they actually argued from a stronger version you construct. Never invent
bad motives to explain a disagreement.

Take a proposal to keep a single monolith instead of extracting a billing
service. The real case is not fear of change: shared database transactions
keep invoice creation and entitlement updates atomic without distributed
sagas, dual deployments, or eventual-consistency bugs that support must
untangle by hand.

Present the case cleanly on its own terms before evaluating it. Keep caveats
intact, face the hardest objection directly, and avoid filling missing data
with confident assertions. A position can expose a real risk even when its
supporting metrics are incomplete.

Tie the argument back to the decision. Separate disputed facts (deploy
contention, incident blast radius) from value tradeoffs (team autonomy vs.
operational simplicity), and name what evidence could settle the factual
part.

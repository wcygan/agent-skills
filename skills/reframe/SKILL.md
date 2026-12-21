---
name: reframe
description: Expose the assumption built into a product or technical question and show how a different framing changes what gets built. Use by name or through $product.
license: MIT
---
# Are we solving the root problem or the requested workaround?

Look for a diagnosis baked into the ask. What did users or engineers observe
directly? What would still hurt even if the requested feature shipped cleanly
and hit every technical target?

“Should we add CSV export to the orders table?” assumes export is the goal.
If support agents only export orders to bulk-refund failed renewals in a
spreadsheet, another question matters: what stops them from filtering and
refunding failed renewals right in the app?

Find an observation that separates the two framings—session logs, support
tickets, or timing where users spend effort. Removing CSV export entirely
could still break finance audits, so check which workflows depend on the
original ask before discarding it.

Offer the sharper question in plain terms the team recognizes. Explain what
it opens up, what the original ask still protects, and which evidence favors
each path. Preserve stated constraints and answer the original question as
far as current facts allow.

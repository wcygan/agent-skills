---
name: timeline
description: Reconstruct the order of deploys, incidents, user actions, or product changes with primary sources and explicit chronology gaps. Use by name or through $investigate.
license: MIT
---
# Which events can we provably place in causal order?

Focus on the sequence that decides the question. Separate when an event
actually occurred from when a log shipped, a metric bucket closed, a webhook
retried, or an alert fired. Keep raw timestamps, time zones, and precision
visible when normalizing everything onto one reference clock (such as UTC).

Suppose an error log appears three minutes after a deploy finished, yet the
worker batched logs locally during a transient network blip. Compare the
application event timestamp, ingestion timestamp, container start time, and
load-balancer access logs—and check for host clock skew before trusting a
sub-second gap.

Anchor every consequential event to a primary record you inspected. When
clocks disagree, lean on causal invariants: a database commit cannot precede
the request ID that created it, and a webhook acknowledgement follows the
delivery attempt. Mark uncertain intervals, missing log windows, and valid
alternative orderings explicitly.

Deliver a retraceable chronology with a source beside every key event.
Explain which conclusions hold regardless of uncertain ordering—and remember
that occurring right before a failure does not by itself prove causation.

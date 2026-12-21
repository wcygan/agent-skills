---
name: confirm
description: Verify whether a deploy, migration, webhook, API write, or external action actually took effect and resolve uncertain results without causing duplicates. Use by name or through $operate.
license: MIT
---
# What authoritative record settles whether the action actually took effect?

Identify the exact desired state and the system that owns it. A `200 OK`,
CLI exit message, or submission receipt often proves only that a request
entered a queue. Match the authoritative record against the exact target
environment, commit SHA, resource ID, amount, and status.

Suppose a deploy script or billing API call times out right after sending a
mutation. Inspect the live deployment target or ledger before retrying: the
new container may already be rolling out, or a prior successful deploy from
an earlier branch may sit in the logs and fool a careless grep. Check the
exact commit SHA, timestamp, environment, and count of matching records.

Keep verification strictly separate from mutation. Permission to check
whether a deploy, transfer, or booking landed grants no permission to retry,
cancel, or edit it. When eventual consistency or queue lag leaves status
uncertain, do not fire a second write—a delayed commit looks identical to a
dropped one.

Report clearly what the authoritative evidence proves, what stays pending,
failed, or unknown, and include a checkable reference without leaking
secrets. When records conflict, give the safest read-only step to resolve it.

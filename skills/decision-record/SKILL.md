---
name: decision-record
description: Capture a product or architectural decision (ADR), the evidence available at the time, and the conditions that warrant revisiting it. Use by name or through $product.
license: MIT
---
# What will a future maintainer need to know before reversing this?

Write a crisp record in the conversation unless the user asks to save an ADR
in the repository. State clearly what was decided, who owns it, and when—and
keep a proposed option visibly marked as proposed until someone with
authority approves it. Surface any unresolved dissent that affects future
work.

Suppose a team adopts Postgres advisory locks instead of Redis for job
deduplication because peak volume is 40 jobs/second and the app already runs
on a single primary database. Writing “Postgres is simpler” leaves next
year's engineer guessing. A useful ADR records the measured throughput, the
rejected Redis option's added ops overhead, the lock-contention caveat, and
the exact trigger—such as read-replica scaling or >500 jobs/second—that
warrants revisiting the choice.

Preserve the strongest rejected alternative, why it lost, and the tradeoffs
the team knowingly accepted. Link directly to benchmarks, issues, or code,
separating observed measurements from estimates. When a decision is later
superseded, record the change without erasing the original reasoning.

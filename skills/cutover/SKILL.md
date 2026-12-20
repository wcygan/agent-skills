---
name: cutover
description: Plan and rehearse a transition between implementations, including recovery and retirement. Use when invoked directly or delegated by $engineer.
license: MIT
---

# Cut over

Could you interrupt the switch at its worst moment and still account for
every promise made to a user?

Define success from the user's side. Look for a way to make the transition
invisible to users and short enough to avoid maintaining two systems.
Identify who owns each read, write, and external effect during the switch.
Account for old clients, work in flight, and retries where they matter.

Rehearse the riskiest transition in isolation. If the new system accepts a
write just before a rollback, show how the old system can serve that write.
When comparing both paths, prevent duplicate real effects such as sending
the same message twice.

Use observable signals to decide when to advance, pause, or recover. Identify
the last point where switching back still works and test what recovery
requires beyond it. If recovery relies on a backup, try restoring it.

Explain what the rehearsal demonstrated, what remains untested, and what
evidence would justify retiring the old path. A rehearsal grants no authority
to switch live traffic, migrate production data, or retire resources. Check
for explicit authorization before taking those actions.

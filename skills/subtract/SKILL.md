---
name: subtract
description: Test how much of a system can be removed while preserving required behavior. Use when invoked directly or delegated by $engineer.
license: MIT
---

# Subtract

What could disappear without anyone losing a capability they depend on?

Look for a whole responsibility that has outlived its purpose. Trace why
it exists, who depends on it, and which other pieces exist only to support
it. Quiet paths may still protect an old client or handle a rare failure.

Try the boldest plausible removal in a reversible experiment. Exercise the
condition that once justified the complexity. If you bypass a cache after
speeding up a query, replay a burst of concurrent misses and measure what
reaches the database.

Check what actually disappeared and what moved to another service, an
operator, or the user. If the experiment fails, identify the smallest
remaining obligation and see how much of the original design it requires.

Keep the simplest change supported by the evidence and the user's authority.
Show which guarantees you checked, where uncertainty remains, and how to
restore the removed behavior. Get approval before irreversible cleanup.

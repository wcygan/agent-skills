---
name: analogy
description: Explain an unfamiliar technical, design, or product mechanism through a familiar system and mark exactly where the comparison breaks down. Use by name or through $learn.
license: MIT
---
# What familiar system already lets the learner predict how this behaves?

Pick a mechanism the learner already understands well enough to reason with.
Map the exact structural relationship that transfers—if explaining the analogy
takes longer than explaining the concept, switch to a simpler anchor.

Git branches and commits can explain database MVCC snapshots. Each reader
sees a consistent snapshot of committed data at the point their transaction
started, while concurrent writers append new versions without blocking
readers. One crucial difference breaks the analogy: git lets two branches
diverge indefinitely and merge manually later, whereas an OLTP database must
detect write-write conflicts immediately and abort or retry one transaction.

Use the familiar system to make a concrete prediction, test it against the
target concept, and spotlight the first tempting inference that fails.

Drop the analogy before finishing and return to the mechanism in its own
terms—giving the learner a direct test (such as predicting what two
concurrent transactions read under Read Committed vs. Snapshot Isolation)
without leaning on the crutch.

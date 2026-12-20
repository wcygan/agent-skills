---
name: isolate
description: Reduce an observed failure or regression to a small reproducer and test what causes it. Use when invoked directly or delegated by $engineer.
license: MIT
---

# What makes the failure appear and disappear?

Find the smallest contrast that explains the symptom. Start with a failing
case and the closest passing one. Keep a way to recognize the original
failure as you strip away inputs, history, dependencies, or entire layers
of the system. A smaller example that fails for another reason can send
the investigation in the wrong direction.

Choose experiments where competing explanations predict different outcomes.
If a failure disappears with logging enabled, try controlling the order of
events directly. For intermittent failures, compare rates across repeated
trials and check whether the measurement itself changes the outcome.

Push past the first suspicious commit or stack frame. Test the proposed
mechanism by removing the suspected condition and restoring it in a
controlled setting. Look for interactions if no single change explains
the difference.

Leave a replayable example with its passing control. Explain what changed
between them, which explanations the evidence rules out, and what remains
uncertain.

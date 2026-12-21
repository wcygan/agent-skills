---
name: simulate
description: Explore sequences of failures, retries, and concurrent actions under controlled conditions and replay any failures. Use when invoked directly or delegated by $engineer.
license: MIT
---

# What happens when the same events arrive in a different order?

Choose a promise users depend on and a way to observe it from outside the
system. Build a repeatable experiment in isolation. Keep real data and
external effects out of reach while exercising as much of the actual
implementation as possible.

Generate sequences by controlling the events that decide the outcome.
For example, hold the reply to an autosave, make another edit, then
deliver the old reply. If the editor now says “Saved,” reopen the document
on a second client. Which edit survived?

Vary the order around critical boundaries. Check what users can observe
along the way and whether work resumes once faults stop. Count how often
the interesting conditions actually occurred. A thousand runs may all
have taken the same path.

Reduce a failing sequence to the fewest events that still reproduce the
violation. Save the starting state and event order needed to replay it.
Try the replay against the real implementation and distinguish observed
failures from predictions. Report the bounds explored and what the
simulation left out.

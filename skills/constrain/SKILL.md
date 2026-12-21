---
name: constrain
description: Redesign an interface or representation so callers cannot express a particular mistake. Use when invoked directly or delegated by $engineer.
license: MIT
---

# Which decision could the caller stop making?

Name the invalid combination and the closest legitimate case. Find where
the system first lets them look alike. What fact does the system already
know that it asks someone else to supply or remember?

If a sender takes both text and a byte count, a caller can count characters
by mistake. Encode once and derive the count from the bytes being sent.
A streaming sender may need to declare the length before reading any
data. Give that case its own path and check the declared length against
what actually flows through it.

Prefer the smallest design that removes the opportunity for error. Trace
existing callers, stored data and entry points that could bypass it.
Watch for an old call that still succeeds but silently changes meaning.
Preserve its meaning or make the migration explicit. Validate external
values at the earliest point that has enough information.

Try the original misuse through the public interface. Show where it
becomes impossible or gets rejected, exercise the legitimate exception,
and explain any remaining obligations for callers.

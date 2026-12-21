---
name: mutate
description: Introduce plausible faults in isolation to find and close gaps in the checks developers rely on. Use when invoked directly or delegated by $engineer.
license: MIT
---

# What could break while every check stays green?

Pick a promise worth protecting and a mistake a competent maintainer
might make. Reversing part of a recent fix can give you a realistic fault.
Confirm the normal check passes on the original. Keep deliberate faults
in a disposable copy with external effects contained.

For example, an exporter promises to preserve existing files. Replace
exclusive creation with an ordinary write. Every test that exports to
an empty directory might still pass. Try exporting over distinctive
contents and check that the bytes survive even if the command reports
an error.

Establish that the fault actually changes observable behavior. Trace a
miss through the check developers run. Did it select the right test?
Did the test reach the fault? Could its assertions tell the difference?
A broken build or an unrelated failure can hide a weak test.

Close the gap at its source within scope. Show the normal command now
rejects the faulty version for the intended reason and accepts the
original. Leave the useful check and a way to replay the comparison.
Identify any meaningful faults that still pass.

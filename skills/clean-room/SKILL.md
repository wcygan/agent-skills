---
name: clean-room
description: Independently implement compatible software from observable behavior and approved specifications. Use when invoked directly or delegated by $engineer.
license: MIT
---

# Preserve behavior. Rediscover the implementation.

What would you build if you knew how the software should behave but had
never seen how it works inside?

Establish which behaviors must match and which sources each role may use.
Separate observation, implementation, and verification into independent
agent contexts. Keep the original source out of the process.

## Observe

Use approved documentation and experiments on the runnable reference to
write a specification another agent can implement independently. Record
where each requirement came from. Distinguish required behavior from
incidental observations and open questions.

## Implement

Give the implementer a fresh context with no inherited conversation and
an isolated workspace containing the specification and approved resources.
Keep design discussions and shared task boards outside that boundary.
Check what its tools can access. A new directory alone doesn't prevent
access to the original through a shared filesystem or repository history.

If isolation is unavailable or breaks, pause implementation and disclose
the gap. Continue independent work on the specification and tests. Get
approval before substituting a weaker process.

Let the implementer choose the design. When a requirement is ambiguous,
ask the observer for an experiment that distinguishes plausible answers.
For example, does repeating a command-line option append a value or replace
it? Return the observed behavior through the specification, keeping internal
details and design hints out of the handoff.

## Verify

Run both implementations under equivalent conditions. Include cases the
implementer hasn't seen and check the reference directly so mistakes in
the specification can surface. Reduce discrepancies to reproducible examples.
Decide whether to clarify the specification, fix the replacement, or document
an intentional difference. Preserve the cases as executable compatibility
tests and rerun them after changes.

Deliver the implementation, specification, and tests. Report the sources
used, isolation achieved, behavior checked, and unresolved differences.
If the reference couldn't be run, limit claims to the specification checks
that actually passed.

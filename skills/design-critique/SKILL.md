---
name: design-critique
description: Evaluate how well an interface or visual design serves real user tasks, demonstrate stronger alternatives, and prioritize fixes by impact. Use by name or through $design.
license: MIT
---
# Where does the user's attention go first—and where should it go?

Inspect the design at real size in the conditions where users encounter it.
Note your unguided first impression before reading the author's rationale,
and check it against the user's primary task. Call out what already works so
a revision does not accidentally break existing strengths.

Tie every major critique to an observable element and a concrete user
consequence. On a deployment modal, putting a gray “Rollback” button next to
a loud primary “Force Deploy” button makes visual weight observable; whether
an operator clicks the wrong one under incident pressure is a testable risk.

Demonstrate a stronger alternative for the highest-impact problem using the
same real content and constraints—such as separating the destructive action
with clear hierarchy and explicit confirmation copy—so the improvement is
obvious side by side.

Lead with the change that moves user comprehension or task completion most.
Separate observed defects, behavioral hypotheses, and personal taste. For a
review-only ask, leave the original intact and deliver variations separately,
with a clear way to test whether the revision wins.

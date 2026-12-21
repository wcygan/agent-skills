---
name: reader-test
description: Test what fresh users understand and can accomplish unaided with a finished interface, onboarding flow, document, or visual. Use by name or through $design.
license: MIT
---
# What will a first-time user actually do when you are not in the room?

Choose one consequential task or decision the user must complete. Before
testing, record the right answer or end state, what the artifact leaves open,
and which misunderstanding would cause the worst mistake. Sometimes the
safest right answer is “I cannot tell from this screen.”

Give fresh readers or testers only the artifact and realistic starting
context—never your design rationale, hints, or another tester's answers.
Guard against leading prompts: to test an API deprecation notice, ask
“Your app runs on SDK v2. What, if anything, do you need to do this month?”
Asking “How do you upgrade from SDK v2?” already gives away that an upgrade
is required.

Record each unaided first attempt before intervening, and ask what visual
cue or wording drove their choice. Both a lucky guess and a confident wrong
click deserve inspection. Separate unclear test prompts from real product
flaws.

Report who tested what, where comprehension split, and which cues misled
them. Clearly label simulated agent trials separately from real human tests.
After fixing defects, retest on fresh readers so memory never hides a flaw.

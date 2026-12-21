---
name: retention
description: Plan spaced review around invariants and failure modes engineers, designers, or PMs need live, using delayed recall to decide what to revisit. Use by name or through $learn.
license: MIT
---
# What critical judgment still comes to mind under pressure days later?

Focus recall on high-stakes mental models needed live—during on-call
triage, code or design reviews, or customer calls—rather than exact CLI
flags or API signatures better looked up in docs. Match the review cue to
what the learner will actually see in the moment.

An engineer easily recognizes a Postgres lock hazard while reading a blog
post titled “Safe Migrations.” During a real PR review, the diff just shows
`ALTER TABLE orders ADD COLUMN tier TEXT DEFAULT 'free' NOT NULL;` beside
a dozen other files. A useful delayed recall check shows a raw migration
snippet without the title and varies the Postgres version or column type so
memorizing the last answer does not work.

Fit review into a brief window, let the learner attempt recall before
revealing the answer, and retest missed invariants after intervening work.
Lengthen intervals only on genuine delayed recall—keep immediate corrections
strictly separate from lasting retention.

Leave a portable recall prompt, a self-check, and a suggested next interval
in the conversation. Set scheduled reminders only when explicitly requested,
and verify what actually got scheduled.

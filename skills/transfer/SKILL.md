---
name: transfer
description: Test whether a learner can recognize and apply a technical, design, or product principle in a new setting—and spot when it stops fitting. Use by name or through $learn.
license: MIT
---
# Will they recognize the same principle when the stack and vocabulary change?

Strip the original lesson down to the structural condition that made the
solution work. Build a fresh case in a different layer or domain where that
same invariant holds, paired with a deceptively similar case where one
crucial precondition breaks. Keep the name of the principle out of the prompt.

Suppose a learner knows why exponential backoff with jitter prevents client
retry storms against a database. Give them a webhook consumer polling an
upstream rate-limited API after an outage—can they spot the exact same
synchronized thundering-herd trap without anyone mentioning retries? Now
change one condition: the job is a single-threaded cron worker with one
caller. Jitter no longer solves a herd; the real issue is queue buildup and
idempotency.

Keep incidental syntax or unfamiliar framework jargon out of the way so you
test transfer rather than trivia. Let the learner select an approach before
hinting back to the earlier lesson.

Evaluate both the method choice and the answer: can they explain what the
two systems share structurally and exactly why the changed precondition
invalidated the original fix?

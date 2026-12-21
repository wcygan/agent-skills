---
name: interactive
description: Build a live prototype, sandbox, or interactive explainer where users manipulate inputs to see how a product or system responds. Use by name or through $design.
license: MIT
---
# What turning point should the user discover by trying it themselves?

Choose one meaningful input the user can vary to test a prediction. Design
the opening view so the question, starting parameters, and current outcome
are visible before the first click, with a clear baseline to compare against
as they explore.

Suppose a rate limiter uses a token bucket refilling at 10 requests/second
with a burst size of 20. Sending 20 requests at once succeeds; sending 21
triggers a 429 that forces client retry backoff. Letting an engineer vary
burst size and request spacing makes the exact cliff—and the retry pileup
right after it—impossible to miss.

Build the working interactive artifact. Keep fixed assumptions explicit,
distinguish model projections from measured telemetry, and keep charts,
readouts, and annotations synchronized on every input change.

Exercise the finished control with both pointer and keyboard. Verify values
just below, exactly at, and just above each threshold against an independent
calculation, then reset to defaults and check consistency. If the target
medium strips interactivity, explain the limit before substituting a static
fallback.

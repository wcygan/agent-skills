# Stretch targets

An ambitious target can prompt different ideas. Keep the user's requirement,
the exploratory goal, and the available budget distinct. State any target you
introduced as a hypothesis.

Suppose opening a project takes ten seconds. The requirement is two seconds
and the stretch target is 200 milliseconds. A verified 1.4-second result meets
the requirement. Whether to continue depends on the user's goal and remaining
budget. A 200-millisecond warm cache result leaves cold startup unresolved.

## Where could a large improvement come from?

Measuring the limiting resource suggests how much removing that cost could
buy. If the gap remains, consider which work could disappear, move off the
critical path, change representation, or be shared across requests. One
failed approach tells you little about the limit of a different design.

Small experiments or simulations can distinguish hypotheses cheaply. Reserve
enough budget to verify the promising result on the real path. Check costs
that may have moved elsewhere, including freshness, completeness, errors,
and resource use. Held-out cases help detect tuning to a benchmark.

Keep the best verified result and enough evidence to explain rejected ideas.
If the measurement was flawed, explain the correction and compare affected
candidates again on equal terms. Report which targets the result met, the
uncertainty, and any remaining limit that might justify further work.

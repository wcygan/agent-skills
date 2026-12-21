---
name: storyboard
description: Plan a product demo, onboarding flow, animation, or visual explanation as a sequence of states showing what changes and when it clicks. Use by name or through $design.
license: MIT
---
# What exact transition should the user notice next?

Pin down the single turning point that makes the feature or explanation click.
Work backward to what the user must have seen one beat earlier, and open on a
state they immediately recognize so they can anticipate what happens next.

Imagine demoing zero-downtime schema migration. Frame 1 shows live checkout
traffic ticking at 200 req/s beside the old schema. Frame 2 triggers the
dual-write migration without pausing traffic. Frame 3 pauses on the traffic
counter still at 200 req/s with zero 5xx errors before Frame 4 retires the
old column. Holding the counter fixed across frames proves the promise far
better than a voiceover claiming “zero downtime.”

Produce a board an engineer, designer, or video editor can build from: key
states in order, what stays anchored across transitions, what moves, where
the eye lands, and brief copy or timing cues. Keep simulated demo data
clearly distinct from live production captures.

Read the frames silently without narration. Wherever a viewer must guess
what happened between two screens, tighten the transition or place before
and after side by side.

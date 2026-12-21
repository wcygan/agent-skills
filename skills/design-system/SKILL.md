---
name: design-system
description: Build or extend design tokens, reusable UI components, and interaction states, then prove they work on a fresh screen. Use by name or through $design.
license: MIT
---
# Which UI decisions should every engineer and designer get for free?

Audit real screens solving the same UI job. Separate intentional semantic
differences from accidental drift caused by different authors or copy-pasted
styles. Inspect existing tokens, stylesheets, and components before adding
another variant that overlaps an existing one.

Give recurring decisions semantic names rather than raw appearances. Define
type roles, spacing scales, surfaces, and interactive states—default, hover,
focus-visible, active, disabled, loading, and error. Share a token only when
its uses should evolve together: a selected table row and a healthy status
badge may both be blue today until a selected row enters an error state and
needs to show both facts clearly at once.

Stress-test components against awkward data: a missing timestamp, a 60-character
user name, dark/light themes, keyboard focus rings, and narrow containers.

Deliver tokens and components in the project's real framework format with
brief usage guidance on when to pick each variant. Prove the system by
building a fresh view outside the original audit, fix any spacing guesses or
overrides that surfaced, and verify existing consumers did not regress.

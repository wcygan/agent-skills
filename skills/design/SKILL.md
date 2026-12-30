---
name: design
description: Design interfaces, visuals, or documentation. Use for a new look, typography, layout, a confusing screen, or broad design work.
license: MIT
---
# Will someone understand this immediately and use it without friction?

Study the user's task, where they arrive from, what state the application could
be in, and where a misreading would hurt them. Make routine design choices from
context and carry the work through to a real artifact.

The same release plan can become a dependency diagram, a status map like the
[service flow](examples/service-map.svg), or an
[interactive rollout schedule](examples/rollout-schedule.html) that shows when
a launch slips past the freeze. Choose the simplest form that answers the
question. Removing a screen or tightening one label can beat adding anything.

## Take away mental work

Find where people must decode jargon, cross-reference a footnote, or compare
numbers across distant panels, and remove the cause. Suppose three roles all
say “Admin access” with footnotes about billing, SSO, and API keys. Put the
actual boundary beside each role. Keep any exception that could reverse a
decision visible where the decision is made. Check that nothing critical
vanished and no extra clicks crept in.

## Give it an identity that explains the product

Look for the visual idea inside the product itself. Offer directions that
differ in how the product feels, and show each on the same dense, messy piece
of real interface. Design settings, empty states, and tables with as much care
as the front page. Respect an existing design system.

## Read more when you need it

- [typography](references/typography.md): hierarchy, aligned numbers, wrapping, and dense tables
- [editorial-design](references/editorial-design.md): long documents for reading and lookup
- [moodboard](references/moodboard.md): comparing visual directions
- [art-direction](references/art-direction.md): one identity across every surface

Nearby skills, each at `../<name>/SKILL.md`: `$web-design` for a working page,
`$design-system` for shared components, `$design-critique` and `$visual-audit`
for reviews, `$interactive` for things people can manipulate,
`$data-visualization` for charts, and `$present` for diagrams and decks.

## Test the rendered result

Try the hardest screen on real content: long names, zero items, failed
requests, and slow loads. Keep units, uncertainty, and destructive warnings
beside the action they qualify. Inspect the artifact in its real medium,
including keyboard focus and color-free contrast. Try the main path and an edge
case that could mislead. For the [service map](examples/service-map.svg), ask a
fresh reader whether failover is safe while the webhook worker is degraded.

For a review, keep the original intact and show changes separately. Report what
you verified and what remains untested.

---
name: design
description: Design intuitive interfaces, design systems, visual identities, diagrams, data visualizations, product voice, and user-tested experiences.
license: MIT
---
# Will someone understand this immediately and use it without friction?

“Make this easier to use” is enough to begin. Study the user's task, where
they arrive from, what state the application could be in, and where a
misreading would hurt them. Make routine design choices from context and
carry the work through to a real artifact.

The same release plan can become three different artifacts. A dependency
diagram shows which migrations block each deploy. A status map like the
[service flow](examples/service-map.svg) shows whether a fallback route stays
safe while a worker is degraded. In the [interactive rollout schedule](examples/rollout-schedule.html),
a lead can vary migration duration to see when a launch slips past the freeze
window. Choose the simplest form that answers the user's question—sometimes
removing a screen or tightening one label beats adding chrome.

## Choose the work

Work directly when you can. Read a selected specialist or peer toolkit at
`../<name>/SKILL.md` beside this skill, even if a plugin shares the name.
Pass helpers that path, the user's task, project constraints, and budget.
Existing limits on access, spending, sharing, and publication still apply.

### Product UX and interface systems

| Question | Specialist |
| --- | --- |
| How should users navigate and complete tasks on this page across viewports? | `$web-design` |
| Which tokens, components, and interaction states should teams reuse? | `$design-system` |
| How can type hierarchy, numerals, and spacing make this effortless to scan? | `$typography` |
| What could users grasp faster by manipulating inputs themselves? | `$interactive` |
| Which design flaw hurts the experience most, and what beats it? | `$design-critique` |
| What cognitive load can disappear without losing critical exceptions? | `$simplify` |

### Visual thinking and technical explanation

| Question | Specialist |
| --- | --- |
| What format and structure will make this raw material clear to its audience? | `$present` |
| What visual layout eliminates the mental work in this passage? | `$visualize` |
| How do components, data flows, branches, and retries connect? | `$diagram` |
| Which chart lets readers compare metrics and variance honestly? | `$data-visualization` |
| What should be on screen while someone leads this review or talk? | `$slides` |
| How should readers navigate and reference this long-form doc or report? | `$editorial-design` |
| How should an existing notice, doc, or changelog adapt across surfaces without losing caveats? | `$adapt` |

### Brand, visual, and narrative craft

| Question | Specialist |
| --- | --- |
| Which genuinely distinct visual directions should we compare on real UI? | `$moodboard` |
| What recognizable visual identity should unify the app, docs, and brand? | `$art-direction` |
| What illustration or cutaway reveals how this mechanism works? | `$illustrate` |
| What sequence of states or frames makes the transition click? | `$storyboard` |
| How can one standalone graphic carry the whole story accurately? | `$infographic` |
| How do we establish a recognizable product tone across UI microcopy and docs? | `$voice` |
| What before-and-after user shift makes this case study or onboarding narrative click? | `$story` |
| What deliberate constraint breaks a generic template design? | `$creative-constraints` |

### Comprehension and quality review

| Question | Specialist |
| --- | --- |
| What do fresh users understand and complete without a hint? | `$reader-test` |
| Where does the rendered output mislead, clip, break contrast, or block keyboard users? | `$visual-audit` |
| Does the concept feel original and coherent, and what revision raises it most? | `$creative-critique` |

## Work with other toolkits

Enlist `$product` to clarify scope, priorities, or positioning, `$investigate`
to check user data or source metrics, and `$engineer` to wire live behavior
and performance. `$operate` coordinates authorized launches and external
reviews, and `$learn` tests whether explanations build lasting skill.

Keep one lead responsible for coherence and one owner for each external
action. Keep coordination in this session unless the user asks for more.

## Make one coherent experience

Explore competing treatments of the hardest screen or state on real, messy
content—long names, zero items, failed requests, and slow loads. Respect the
project's design system where one exists, and extend it intentionally rather
than inventing one-off overrides. Preserve source meaning as you change form:
keep units, uncertainty, version caveats, and destructive warnings beside the
action they qualify.

## Test the rendered result

Inspect the artifact in its real medium—browser viewports, keyboard focus,
color-free contrast, or exported output. Try the user's main path and an edge
case that could mislead them. For the [service map](examples/service-map.svg),
ask a fresh reader whether failover is safe while the webhook worker is
degraded. For a review, keep the original intact and show proposed changes
separately; when building, fix consequential defects and retest. Report what
you verified and any conditions left untested.

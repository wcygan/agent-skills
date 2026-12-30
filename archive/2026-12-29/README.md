# Skills merged or retired, 29 December 2026

The catalog went from 107 skills to 30. [The bundle](catalog.tar.gz)
preserves all 77 that no longer have their own entry, as they stood at
[645a0e8](https://github.com/wcygan/agent-skills/tree/645a0e880df681264829578b1a5a949db6b60f96).
The [inventory](skill-inventory.json) records their descriptions and the
[manifest](manifest.json) records the bundle checksum. The
[evidence](../../.agents/skills/catalog-maintenance/references/evidence.md)
explains why.

## Where each skill went

A name in the second column had its main ideas written into the new skill's
body. A name in the third column is now a file in that skill's `references/`.

| Skill now | Merged into the body | Kept as a reference |
| --- | --- | --- |
| `accomplish` | operate, confirm, follow-up, unblock | source, negotiate |
| `counterexample` | — | oracle, simulate |
| `data-visualization` | infographic | — |
| `decide` | alternatives, sensitivity, reversibility, steelman, second-order, unknowns | decision-record, forecast |
| `deep-research` | survey | — |
| `design` | simplify-interface | typography, editorial-design, art-direction, moodboard |
| `design-critique` | creative-critique | reader-test |
| `engineer` | constrain | isolate, mutate, impact, shift-left, cutover |
| `experiment` | — | tournament, eval |
| `investigate` | — | trace-source, triangulate, reconcile, hypothesize, timeline, retrospective |
| `learn` | worked-example | diagnose, socratic-tutor, teach-back, practice, quiz, transfer, retention, curriculum |
| `prepare` | action-plan, coordinate | contingency, premortem |
| `present` | visualize, diagram, illustrate | slides, storyboard |
| `product` | concept, prioritize | brainstorm, name |
| `rediscover` | subtract, first-principles | — |
| `write` | edit, adapt, voice | persuade, pitch, rehearse, correspond |

Seven were removed without a replacement of their own: analogy, combine, create, creative-constraints, reframe, story, tradeoffs.
They had little or no recorded use and mostly restated what current models do.

## Bring one back

Extract into a fresh directory outside skill discovery.

```sh
destination="$(mktemp -d)"
tar -xzf archive/2026-12-29/catalog.tar.gz -C "$destination"
```

Copy the skill's directory into `skills/`, add it to the README, then run
`just catalog-snapshot` and `just check`. First try improving the skill that
absorbed it. If real work got worse without the separate skill, record the
case that showed it.

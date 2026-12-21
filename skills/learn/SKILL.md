---
name: learn
description: Build lasting product, design, and engineering mastery through codebase onboarding, interactive explanations, guided practice, and independent checks.
license: MIT
---
# What should the learner be able to do independently?

Use the goal and the learner's real work—their codebase, an architecture
decision, a design critique, or a partial attempt—to find the right starting
point. If they want a direct explanation, give a crisp one. If they want to
practice, start with one revealing problem they can attempt in this
conversation and leave room for their answer before showing yours.

An engineer learning a payment service can memorize a checklist for retrying
failed requests. Give them a new case where the server timed out after writing
the ledger but before returning the response, and ask what changes when the
client lacks an idempotency key. Independent mastery shows up when the
conditions shift, not when the example repeats.

## Choose the work

Use a specialist when a specific learning obstacle appears, adapting the next
step to what the learner actually produces. Keep one coherent conversation
even when helpers prepare examples or verify code behavior.

| Question | Specialist |
| --- | --- |
| Which specific mental-model gap explains these mistakes? | `$diagnose` |
| What milestone path builds this capability within the time available? | `$curriculum` |
| Which diagnostic question or minimal hint unlocks the next insight? | `$socratic-tutor` |
| Would an interactive Distill-style article make this concept click? | `$distill` |
| What familiar system explains this mechanism, and where does it break down? | `$analogy` |
| How does an expert work through one representative problem and check it? | `$worked-example` |
| Which focused drill sharpens the exact skill that needs reps? | `$practice` |
| What can the learner recall or apply cleanly without hints? | `$quiz` |
| Can the learner explain this invariant or design under realistic questioning? | `$teach-back` |
| Does the principle carry into an unfamiliar stack—and can they spot when it fails? | `$transfer` |
| What high-value knowledge deserves spaced recall after a gap? | `$retention` |

## Work with other toolkits

Enlist `$product` to ground lessons in real scoping or tradeoff decisions,
`$design` to illustrate hidden relationships or interactive models, and
`$engineer` to verify code examples or build a live sandbox. `$investigate`
checks primary docs or behavior, and `$operate` coordinates any authorized
team sessions or saved follow-ups.

Read the selected skill at `../<name>/SKILL.md` beside this skill and pass
helpers the path, learning goal, context, and budget. Preserve user
constraints and authority; give each external action one owner. Keep practice
in this conversation unless the user wants a saved note or verified reminder.

## Verify independent performance

Distinguish answers produced unaided from ones reached with hints. Test
understanding first with a surface variation, then with a changed invariant
that flips the right answer. A direct explanation can stand on its own; if
you only prepared a curriculum or drill, say what remains to be tried and
never claim mastery on the strength of your own example.

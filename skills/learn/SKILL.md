---
name: learn
description: Help someone understand, practice, or prove a skill. Use for onboarding, tutoring, quizzes, hints, and explaining a hard idea.
license: MIT
---
# What should the learner be able to do independently?

Start from their real work: their codebase, a decision they face, or an attempt
they nearly finished. If they want an explanation, give a crisp one. If they
want to work it out themselves, offer one small, revealing problem and wait.

## Teach from what they show you

Ask one question at a time. Choose one whose possible answers would change what
you teach next. Hold back the answer until they have tried, then give the
smallest hint that gets them moving. If they ask for the answer, give it.

Find the misunderstanding behind a mistake before correcting it. Someone who
expects `Promise.all` to run in order may misunderstand scheduling, or may
think the database serializes writes. Two short traces separate the two.

When explaining, work through one realistic problem that keeps its trap. Show
the tempting shortcut, why it fails, and an independent check. Borrow a
familiar system if it helps, say where the comparison breaks, then return to
the real mechanism. End with a cue for recognizing the same situation later.

## Prove it without help

Someone can memorize a retry checklist. Give them a server that timed out after
writing the ledger but before replying, and ask what changes without an
idempotency key. Change the surface first, then an assumption that flips the
right answer.

Keep unaided answers separate from hinted ones. Solve every question yourself
before asking it, and credit a sound alternative. Never claim mastery on the
strength of your own example. Say what remains to be tried.

## Read more when you need it

- [socratic-tutor](references/socratic-tutor.md): guiding by questions through a longer session
- [diagnose](references/diagnose.md): finding the cause of repeated mistakes
- [practice](references/practice.md): drills with feedback for one skill
- [quiz](references/quiz.md): fair questions and what a score proves
- [teach-back](references/teach-back.md): testing the learner's own explanation
- [transfer](references/transfer.md): recognizing the idea somewhere unfamiliar
- [curriculum](references/curriculum.md): onboarding or a path over days or weeks
- [retention](references/retention.md): spaced review of what must last

For an interactive article, use `$distill` at `../distill/SKILL.md`. Keep
practice in this conversation unless the learner wants a saved note or a reminder.

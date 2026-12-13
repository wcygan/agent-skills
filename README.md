# Agent Skills

| Skill | When to use it |
| --- | --- |
| [Visual Explainer](skills/visual-explainer/SKILL.md) | Make a complicated idea easy to see. Browse the [figure gallery](skills/visual-explainer/examples/index.html). |
| [Distill](skills/distill/SKILL.md) | Explain a complex idea as a Distill-style interactive web article. See the [worked example](skills/distill/examples/exponential-moving-averages.html). |
| [Deep Research](skills/deep-research/SKILL.md) | Investigate a complex question from multiple angles and write a cited report. |
| [Brief](skills/brief/SKILL.md) | Bring a reader up to speed on a decision, document, or change. |
| [Freehand](skills/freehand/SKILL.md) | Write prompts, skills, and project instructions that leave agents room to choose their approach. |
| [Socratic Tutor](skills/socratic-tutor/SKILL.md) | Practice reasoning through a topic one question at a time, with hints and feedback. |
| [Design Loop](skills/design-loop/SKILL.md) | Design or improve an interface around a user task. |
| [Relational Databases](skills/relational-databases/SKILL.md) | Work on SQL, schemas, performance, and operations with MySQL and PostgreSQL references. |
| [Verify Behavior](skills/verify-behavior/SKILL.md) | Check acceptance criteria against a real build and record evidence. |
| [Experiment](skills/wcygan-experiment/SKILL.md) | Test a claim or compare engineering alternatives. |
| [GitHub](skills/github/SKILL.md) | Open pull requests a reviewer can trust: evidence, attached images and video, stacks. |
| [Statechart](skills/statechart/SKILL.md) | Check a TLA+ model and explain its behavior with a diagram. |
| [Rex Workflow](skills/rex-workflow/SKILL.md) | Organize terminal sessions, layouts, agents, and remote work in Rex. |

Run `just skills` to list packages and `just check` to verify the checkout.

## Instruction experiment

The [trial scores](experiments/public-skills.json) and [probes](experiments/public_probes/)
cover the [original catalog](https://github.com/wcygan/agent-skills/tree/d0ea9ff05491b51692dcd9d4f4c6ebb5daaa8f6f/skills).
Run `python3 experiments/score_public.py` to reproduce the original decisions.
The packages above reflect later editorial choices. Verify Behavior and Experiment remain provisional pending further evaluation.

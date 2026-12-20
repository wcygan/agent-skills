# Agent Skills

> `$engineer` Make this indexer faster.

[Engineer](skills/engineer/SKILL.md) takes a short request through to a verified
result. It can fix a redundant read directly or coordinate a swarm to try
competing designs and check the winner. Tell it what you want and any limits
that matter. Leave the method open.

Calling `$engineer` lets it choose among the engineering skills for that task.
You can also invoke any of them directly. All eleven require explicit
invocation outside orchestration. Existing permissions still apply.

## Engineering specialists

| Skill | When to use it |
| --- | --- |
| [Rediscover](skills/rediscover/SKILL.md) | Revisit what people need and try a fundamentally different solution. |
| [Subtract](skills/subtract/SKILL.md) | Test whether an entire layer can disappear while its guarantees hold. |
| [Clean Room](skills/clean-room/SKILL.md) | Build a compatible replacement from observed behavior and approved specifications. |
| [Tournament](skills/tournament/SKILL.md) | Compare independent implementations against the same requirements. |
| [Speed Limit](skills/speed-limit/SKILL.md) | Find how fast a workload can run and test designs tailored to each platform. |
| [Oracle](skills/oracle/SKILL.md) | Build an independent reference for correct results. |
| [Counterexample](skills/counterexample/SKILL.md) | Find a reproducible input or sequence that disproves a claim. |
| [Isolate](skills/isolate/SKILL.md) | Reduce a failure to the smallest experiment that explains its cause. |
| [Shift Left](skills/shift-left/SKILL.md) | Turn a correction into a way to prevent or catch the same mistake earlier. |
| [Cutover](skills/cutover/SKILL.md) | Rehearse switching implementations and recovering from failure. |

## Skills selected by context

These five can also be invoked by name. A short request is enough.

| Skill | Try asking |
| --- | --- |
| [Distill](skills/distill/SKILL.md) | “Write an interactive article that lets me predict when smoothing will lag.” [Try the example](skills/distill/examples/exponential-moving-averages.html). |
| [Freehand](skills/freehand/SKILL.md) | “Rewrite this prompt so the agent can find a better approach.” |
| [GitHub](skills/github/SKILL.md) | “Draft a PR that lets a reviewer judge whether the retry fix works.” |
| [Socratic Tutor](skills/socratic-tutor/SKILL.md) | “Quiz me on when a retry is safe.” |
| [Statechart](skills/statechart/SKILL.md) | “Model this workflow in TLA+ and check whether a retry can revive a cancelled job.” |

## Catalog maintenance

Run `just skills` to list packages and `just check` to verify the checkout.
The [December 2026 archive](archive/2026-12-20/README.md) has the eight
retired skills, their tools, and recovery instructions.

The [trial scores](experiments/public-skills.json) and [probes](experiments/public_probes/)
cover the [original catalog](https://github.com/wcygan/agent-skills/tree/d0ea9ff05491b51692dcd9d4f4c6ebb5daaa8f6f/skills).
Run `python3 experiments/score_public.py` to reproduce those historical decisions.

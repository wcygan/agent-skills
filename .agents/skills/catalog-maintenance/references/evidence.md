# Why the catalog is small

Gathered on 29 December 2026. Figures come from the linked papers unless
marked otherwise. Most are preprints, and most test task benchmarks rather than
a personal catalog, so treat them as strong hints. Our own trial is in
[consolidation](../../../../experiments/consolidation/README.md).

## More skills make choosing harder

| Finding | Source |
| --- | --- |
| Adding 100 irrelevant skills cut recall of the needed ones from 73.6% to 53.3%. Runs that loaded no skill rose from 9.3% to 27.3%. Task success fell less, from 51.6% to 49.4%. At 1,000 skills recall was 27.4%. | [Lost in Implicit Routing](https://arxiv.org/abs/2610.18522) |
| Choosing a shortlist first restored recall to 73.0% at 100 skills. | Same |
| A similar skill cut use of the original by 19.9 points, against 5.9 for an unrelated one. Task completion did not drop. | [One Skill Too Many](https://arxiv.org/abs/2610.11647) |
| With 50 distractors, selection scored 0.84 when they were unrelated and 0.59 when they were similar (GPT-5.5). Opus 4.7 scored 0.87 and 0.71. | [SkillCoach](https://arxiv.org/abs/2607.01874) |
| Loading two skills for the same job cut rule-following from 93–99% to 61–62%. An unrelated skill changed nothing. One file merged by a strong model restored 96–99%, and most of that came from its single worked example. | [One Skill Takes Over](https://arxiv.org/abs/2610.25064) |

The damage shows up first in which skill gets used and only weakly in whether
the task succeeds. Capable models often recover without the skill. That is
also a reason to ask whether the skill was needed.

## Most general advice adds little

| Finding | Source |
| --- | --- |
| 92 of 98 public software skills made no detectable difference. The useful few supplied procedures the agent lacked. | [SWE-Skills-Bench](https://arxiv.org/abs/2603.15401) |
| Curated skills raised success from 33.9% to 50.5% overall, but by 11.6 points in software. 13 of 87 tasks got worse. Up to three focused modules beat larger bundles. Skills the model wrote for itself gave no benefit. | [SkillsBench](https://arxiv.org/abs/2602.12670) |
| 16 process skills got 56 of 64 answers right, against 51 with none and 51 with one paragraph of advice. The gap was inconclusive and cost $5.32 a run instead of $2.81. They did make 86% of numbers traceable, against 22% and 40%. | [Science Superpowers](https://arxiv.org/abs/2612.15554) |
| An audit of general thinking skills cut 39 to 28 and made them all manual. Its best result was 4 points, below its own bar of 5. The author calls it provisional. | [cc-thinking-skills](https://github.com/tjboudreaux/cc-thinking-skills/blob/main/analysis/AUDIT.md) |

## Merging works when the specifics survive

For research agents that store their own lessons, deleting unused ones improved
results by 4.1% on average and merging similar ones by 2.2%.
Merges can lose the condition that made a lesson useful
([2611.28244](https://arxiv.org/abs/2611.28244)). Our own logs support keeping
essentials in the body. Of 109 sessions that opened `$engineer`, only 46 went
on to open one of the specialists it pointed to.

Vendors give the same advice. [Agent Skills](https://agentskills.io) warns that
narrow skills force several to load and broad ones are hard to trigger.
Anthropic calls gotchas the highest-signal content and says restating what the
model already does adds no value. Codex's skill creator says to remove generic
advice.

## Clients limit how much they show

Claude Code gives skill listings 1% of the context by default and shortens the
least-used descriptions first. Codex gives 2%. Antigravity shares 20,000 tokens.
A smaller catalog is less likely to be cut, and leaves room for other skills.

## What this catalog showed

Between 20 and 29 December 2026, 29 of 108 installed skills had no real use
across Claude Code, Codex, and Antigravity. Ten days is a short window that
favors whatever work was under way.

## Does a skill earn its place?

Take about a dozen real past requests. Compare three arms with the same model
and tools: no skill, the skill's idea as one sentence in the prompt, and the
full skill. Judge without knowing which arm produced each answer. Keep the
skill if it clearly beats the sentence, or if it holds a tool or facts the
model can't get otherwise. Expect small trials to be inconclusive, and say so.

## Still unknown

Nobody we found has tested premortem or devil's-advocate skills on current
models, or measured a personal catalog before and after consolidation.

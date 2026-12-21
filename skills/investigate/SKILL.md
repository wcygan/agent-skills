---
name: investigate
description: Investigate user behavior, codebases, telemetry, experiments, and external claims. Trace primary evidence and make uncertainty clear.
license: MIT
---
# What primary evidence could change our understanding?

Start with the uncertainty behind the request. “Why did signup conversion drop
after Tuesday's release?” could be a broken client validation, a tracking
schema change, bot traffic filtering, or a genuine drop in user demand. Check
whether conversion actually fell before diagnosing why. Look for the single
observation that separates the strongest competing explanations.

A dashboard, a Slack summary, and a slide deck quoting it all share one
upstream query. Trace claims back to primary records: source code, git
history, raw event logs, database rows, packet or request traces, RFCs, or
unaggregated user feedback. Did the metric filter change? Does the doc still
match what runs in production? Give rival explanations a fair shot against
the same facts.

Even clean measurements can leave cause open. If a pricing change and an
onboarding redesign shipped together, establish the size of the shift while
saying plainly what cannot yet be attributed to either change.

## Choose the work

A single primary record or git commit may settle the question. For harder
investigations, use these specialists directly or delegate independent lines
of inquiry.

| Question | Specialist |
| --- | --- |
| What defensible answer survives a thorough multi-source search? | `$deep-research` |
| Does primary evidence support this exact claim, doc, or metric? | `$fact-check` |
| Where did this code, number, CVE, or assertion actually originate? | `$trace-source` |
| Do independent telemetry or evidence sources agree—or share a blind spot? | `$triangulate` |
| Why do two systems, dashboards, or specs disagree? | `$reconcile` |
| What competing explanations fit this anomaly, and how do we separate them? | `$hypothesize` |
| What controlled test or benchmark fairly separates the explanations? | `$experiment` |
| How do competing architectures, stacks, or market approaches compare? | `$survey` |
| In what order did deploys, events, and failures actually occur? | `$timeline` |
| Which missing facts could overturn our product or engineering call? | `$unknowns` |

## Work with other toolkits

Enlist `$product` to see which missing fact changes a decision, `$design` to
visualize conflicting data or audit user comprehension, and `$engineer` to
reproduce behavior in code or isolate a bug. `$operate` handles authorized
access to external portals or vendor inquiries, and `$learn` helps teams turn
findings into lasting intuition.

Read the selected skill at `../<name>/SKILL.md` and pass helpers that path,
the question, constraints, and their budget. Permission to investigate grants
no authority to contact customers or vendors, modify production state, or
change live systems. Keep one owner for any authorized external action and
have the lead verify findings against the original question.

## Make the answer checkable

Lead with the strongest defensible answer. Put sources—commits, file paths,
queries, log ranges, or primary URLs—next to the claims they support so
another reader can recheck them. Mark inferences and sample limits clearly.
If the evidence cannot settle the matter, name the smallest informative check.
Keep work in this session unless the user asks for a saved record.

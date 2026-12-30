---
name: investigate
description: Find out what the evidence supports. Use when numbers disagree, a metric moves, a source is unclear, or an incident needs explaining.
license: MIT
---
# What primary evidence could change our understanding?

Start with the uncertainty behind the request. “Why did signup conversion drop
after Tuesday's release?” could be broken validation, a tracking change, bot
filtering, or a real drop in demand. Check that conversion actually fell before
explaining why.

Go to primary records: source code, Git history, raw logs, database rows,
traces, RFCs, or direct user feedback. A dashboard, a Slack summary, and a slide
quoting it may all share one query. If the bundle that reports errors is itself
broken, every client-side signal agrees and every one is wrong. Look for
evidence that would survive that failure.

## Separate the explanations

Write down explanations that predict different observations, then check where
they disagree. A slow query shows up as database time inside the endpoint. A
slow payment gateway shows up as a long outbound call. One trace settles it.

When two sources disagree, line up their time zone, filters, definitions, and
lifecycle. Change one at a time and show how much of the gap each explains.
Leave any remainder visible. Say which source answers the decision at hand.

For a sequence of events, separate when something happened from when it was
logged, shipped, or alerted. Trust causal order over close timestamps. Coming
just before a failure does not prove causing it.

When explaining an incident, judge decisions by what people could see then.
Look for missing checks and unclear ownership before blaming a person. Propose
a durable change and show how early it would have caught this case.

Even clean measurements can leave the cause open. If two changes shipped
together, establish the size of the shift and say what can't be attributed.

## Read more when you need it

- [hypothesize](references/hypothesize.md): competing causes of an anomaly
- [reconcile](references/reconcile.md): two systems that disagree
- [triangulate](references/triangulate.md): whether sources are truly independent
- [trace-source](references/trace-source.md): where a number, quote, or line of code came from
- [timeline](references/timeline.md): ordering events across unreliable clocks
- [retrospective](references/retrospective.md): learning from an incident or launch

Nearby skills, each at `../<name>/SKILL.md`: `$fact-check` for one exact claim,
`$deep-research` for many sources, `$experiment` for a controlled comparison,
and `$engineer` for reproducing a bug.

Permission to investigate grants no authority to contact customers or vendors
or to change a live system.

## Make the answer checkable

Lead with the strongest defensible answer. Put commits, paths, queries, log
ranges, or links next to the claims they support. Mark inferences and sample
limits. If the evidence can't settle the matter, name the smallest check that
would.

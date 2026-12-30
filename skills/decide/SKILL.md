---
name: decide
description: Compare options and recommend one. Use for tradeoffs, opposing cases, one-way doors, forecasts, ADRs, and plans with untested assumptions.
license: MIT
---
# What makes one option clearly better for this team right now?

Pin down the decision, who bears the risk, and the cost of waiting. Rule out
anything that misses a hard requirement, then compare what survives on equal
terms. Keep the current setup in the running while it remains viable.

Suppose a managed queue costs $400/month while a worker on the existing
Postgres instance costs engineering time and adds lock contention. Under 200
jobs/second, Postgres means one fewer service to operate. If bursty webhooks
need isolated retry queues next quarter, the managed service buys back weeks.
Name the threshold where the call flips.

Say what each option gives up, who pays, and when, in units people can judge.
Count each benefit once, even when it appears under two names.

## Test the choice where it could break

Use whichever of these could change the answer.

- **A missing option.** What do all the options assume? Vary the mechanism
  while holding the real requirements fixed.
- **The opposing case.** Argue it so well that a thoughtful advocate would
  recognize it as their own. Use their evidence, keep its caveats, and finish
  the case before you judge it.
- **An untested premise.** List what must hold for the plan to work. Check the
  facts that could flip it, and ignore uncertainty that changes nothing.
- **A fragile number.** Find how far each estimate must move to reverse the
  call. Move linked inputs together. A rate limit may flip the choice long
  before unit cost does.
- **How people and systems adapt.** Aggressive retries raise the success rate
  until a brief slowdown multiplies the load. Name an early signal and a
  safeguard.
- **The one-way door.** Find the moment backing out stops being cheap. A field
  behind a flag is easy to remove. Once a customer parses it in a public
  webhook, it is a contract. Prefer the smallest step that teaches you enough
  before that moment.

## Make the call

Recommend one when asked. Explain what drives the choice, why the strongest
runner-up loses, and which observation would change your mind. If one option
wins across the plausible range, say so instead of asking for more data. When
an unstated value judgment would reverse the answer, show the dividing line or
ask the one question that settles it.

A request for a recommendation grants no authority to commit code, sign up,
spend money, or announce a change.

## Read more when you need it

- [decision-record](references/decision-record.md): writing an ADR that says what was approved and when to revisit it
- [forecast](references/forecast.md): estimating dates, adoption, capacity, or cost so the estimate can be checked

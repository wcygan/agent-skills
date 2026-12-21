---
name: decide
description: Compare options, weigh tradeoffs, and make a concrete product or technical recommendation given priorities, constraints, and uncertainty. Use by name or through $product.
license: MIT
---
# What makes one option clearly better for this team right now?

Pin down the actual decision, who bears the risk, and the cost of waiting.
Use the user's stated priorities, architecture limits, and commercial
constraints. When an unstated value judgment would reverse the answer, expose
the dividing line or ask the single question that settles it.

Suppose a managed queue costs $400/month while running a worker on an
existing Postgres instance costs engineering time and adds lock contention.
If peak throughput stays under 200 jobs/second for the next year, Postgres
keeps one fewer service to operate and monitor. If bursty webhooks need
isolated retry queues next quarter, the managed service buys back weeks of
maintenance. Name the exact threshold where the call flips.

Use the simplest comparison that settles the choice. Include keeping the
current setup whenever it remains viable. Distinguish evidence already
checked from assumptions still open. A request for a recommendation grants no
authority to commit code, sign up for services, spend money, or announce a
change.

Make a clear call when asked. Explain what drives it, why the strongest
runner-up loses, and which single observation would change your mind. If the
same choice wins across the plausible range of an open unknown, say so rather
than stalling for more data.

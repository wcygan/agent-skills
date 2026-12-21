---
name: triangulate
description: Test whether independent telemetry, code, or user evidence sources support the same conclusion and expose shared blind spots. Use by name or through $investigate.
license: MIT
---
# Could all of these signals be wrong for the same reason?

State the exact claim needing corroboration, then trace where each signal
gets its data. Three dashboards, a status page, and an alert summary often
read from one shared metrics pipeline or client SDK. Seek evidence that
would survive intact if that pipeline were misconfigured or broken.

Suppose analytics, session replays, and support reports all suggest checkout
errors dropped to zero after a release. Client analytics and session replay
both load through the same broken JS bundle; when the bundle crashes on
Safari, neither fires. Server-side edge logs, payment-gateway webhooks, and
database order counts expose the drop immediately—provided you check whether
retries, test accounts, or bots pollute them.

Align each independent line of evidence on the exact same version, time
window, and user population. Hunt for shared blind spots even across
seemingly separate tools, and resolve contradictions before merging numbers.

Show which sources genuinely corroborate each other, which share an upstream
dependency, what each proves alone, and how much confidence survives if the
strongest source is flawed.

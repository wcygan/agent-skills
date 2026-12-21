---
name: first-principles
description: Derive what a product, workflow, or system actually requires from hard constraints and test which limits can move. Use by name or through $product.
license: MIT
---
# What actually sets the limit?

Start from the user outcome and the smallest set of facts you can defend.
Separate hard bounds—network latency, storage IOPS, human attention, unit
economics, contractual SLAs—from architecture habits nobody has questioned.
Show exactly where each limit enters the calculation.

Suppose 1,200 webhooks arrive in a 10-second billing burst and each handler
makes three sequential 80 ms third-party API calls. That is 288 seconds of
serial wait in a 10-second window, requiring at least 29 concurrent workers
just to keep up at average load. If one retry storm doubles traffic, or the
provider caps concurrency at 20, adding worker pods cannot save the queue.
Batching or decoupling the third-party call moves the real limit.

Keep units explicit and trace key numbers to measurements or clearly marked
assumptions. Stress-test the apparent fix against a realistic burst or edge
case where a second bottleneck takes over. State what you proved, what looks
feasible, and which single assumption is most worth measuring next.

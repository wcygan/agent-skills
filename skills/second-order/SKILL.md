---
name: second-order
description: Trace how users, teams, or systems adapt after a product or technical change and how those responses alter the outcome. Use by name or through $product.
license: MIT
---
# What happens once users and systems adapt?

Start with the immediate intended effect, then ask who or what gains a new
incentive or feedback loop. Trace the response far enough to see whether it
compounds the win, erodes it, or shifts hidden failure onto another team or
user group.

Suppose a team adds aggressive client retries to raise API success rates from
99.2% to 99.9%. During normal traffic, error rates drop. During a brief
database slowdown, every timed-out client multiplies load by five, turning a
ten-second blip into a thirty-minute outage. Similarly, rewarding support
strictly on ticket-close speed invites premature closes and repeat contacts.

Make every causal step explicit. Distinguish observed behavior from
conjecture, compare against what happens without the change, and test a
plausible benign response before assuming the worst case.

Focus on adaptations that could change the design or decision. Identify an
early metric or signal that reveals the unwanted loop and a safeguard—such
as jittered backoff, budgets, or paired quality metrics—that preserves the
original benefit.

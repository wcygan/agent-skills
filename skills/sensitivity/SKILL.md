---
name: sensitivity
description: Find the thresholds where a recommendation changes and decide which uncertain inputs are worth checking. Use when invoked directly or delegated by $decide.
license: MIT
---

# How far away is a different answer?

Recover the comparison behind the recommendation. Reproduce it at the
current estimates before changing anything. Which inputs rest on weak
evidence, and which ones could actually change the choice?

Suppose a hall costs $600 flat and a smaller room costs $15 per guest.
The prices meet at 40 guests. With 27 confirmed and three undecided,
the smaller room looks like a clear winner. But if it holds only 28,
two more acceptances rule it out. The price comparison at 40 assumes
an option we can't use.

Find where cost, feasibility or the user's priorities change the
preferred option. Check cases on both sides of each important boundary
and say what happens at equality. Vary related assumptions together
when they could move together in practice. Rule out impossible
combinations.

Report which conclusions hold across plausible conditions. If the
choice is fragile, name the least costly observation that could settle
it before the decision is due. A wide range alone is a poor reason to
spend more time gathering data.

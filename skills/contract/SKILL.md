---
name: contract
description: Check whether a consumer works with real producer output across supported versions. Use when invoked directly or delegated by $engineer.
license: MIT
---

# What does the consumer expect the producer to do?

Follow a real exchange through to the decision the consumer makes. Identify
which versions must work together, including pairs that coexist briefly
during an upgrade. Distinguish documented guarantees from behavior observed
in a single release.

Compare what the consumer expects, what its tests assume and what the
producer actually sends. A fake paginated API might always fill each page.
If filtering can leave a page empty with a continuation token, can the
client still find an item on the next page? Check that it also stops when
the token disappears.

Turn the smallest consequential difference into a repeatable compatibility
check. Exercise the real consumer with representative producer output. Keep
fixtures free of private data and record how to refresh them. Check that
the test tolerates harmless variation and catches a plausible break.

Show which version pairs you exercised, where the two sides disagree, and
what remains an assumption. If only recorded exchanges were available,
identify the next observation that could reveal drift.

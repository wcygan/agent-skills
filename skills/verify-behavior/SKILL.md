---
name: verify-behavior
description: Check whether a change works on the actual artifact. Use for acceptance tests, smoke tests, release QA, and bug fix verification.
license: MIT
metadata:
  kind: procedure
  upstream-repository: https://github.com/cursor/plugins
  upstream-revision: 1e5c90a4b6f249917bd21fe361b3a2a7deb741b8
  upstream-path: pstack/skills/principle-prove-it-works; pstack/skills/figure-it-out; pstack/skills/create-verification-skill; pstack/skills/maintain-verification-skill
  upstream-author: Lauren Tan
  maintenance: local
---

# Verify behavior

What could look like success even if the change failed? Choose checks that
can tell the difference on the build under review. A successful exit can
hide a lost write. A retry can reveal a duplicate that a single run misses.

Exercise the path the claim depends on. Protect shared resources and clean
up disposable test data. If the build changes, revisit the affected evidence.

If a check is blocked, try another way to observe the same behavior and
finish independent checks. Ask before replacing a requested live check
with a simulation. Explain which claims remain unverified and why.

Identify the build and give enough evidence to reproduce each result,
including failures and the limits of any simulation.

[Pstack license and attribution](references/LICENSE.txt)

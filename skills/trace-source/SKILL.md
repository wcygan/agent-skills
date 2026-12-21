---
name: trace-source
description: Trace a constant, vendored snippet, metric definition, bug origin, quote, or assertion back to its primary source and show what drifted. Use by name or through $investigate.
license: MIT
---
# Where did this code, number, or claim originally come from?

Start with the exact artifact as encountered—preserving code comments, magic
numbers, error strings, SQL definitions, units, or quoted claims. Follow git
history (`git log -S`, `git blame`), PR links, upstream commits, RFCs, or
citations backward, switching to earlier symbol names or distinctive
fragments when renames or paraphrases break the trail.

Suppose a service carries a hardcoded `MAX_BATCH = 50` with a comment saying
“API hard limit.” Tracing git history shows the constant was copied from a
2023 prototype when an old proxy timed out at 60 items—while the upstream
API actually allows 500. Knowing the true origin reveals whether raising the
limit is safe or still constrained by something downstream.

Present a short, verifiable chain—commits, PRs, file lines, RFC sections, or
primary URLs—showing each material hop where a caveat disappeared, a unit
shifted, or a workaround outlived its cause. Keep verified provenance
distinct from probable matches.

If the trail stops at a deleted repo, closed ticket, or paywalled record,
report the earliest verified source and the exact remaining gap without
guessing who originated it.

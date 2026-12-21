---
name: fact-check
description: Check whether a claim in docs, PRs, benchmarks, vendor pages, or reports holds as worded against primary evidence and correct it where needed. Use by name or through $investigate.
license: MIT
---
# Does primary evidence—or the live code—support those exact words?

Quote the claim verbatim in its original context. Identify the exact words
that decide truth: universal quantifiers (“every,” “zero”), percentiles vs.
averages, version ranges, concurrency assumptions, or SLA guarantees. Check
compound claims one assertion at a time.

Consider “Every API request completes under 200 ms.” A dashboard showing a
45 ms median leaves two critical questions open: what happened to p99 and
timed-out requests, and did the metric exclude retries or 5xx responses? One
documented 1.8-second tail trace settles the universal claim; a sample of
fast cache hits never can. Likewise, check READMEs, comments, and vendor docs
against actual source code and runtime behavior.

Inspect primary records covering the full claimed population, version, and
time window. Look for later regressions, patches, or definition changes, and
recalculate derived figures straight from inputs whenever possible.

Give a plain verdict backed by exact file paths, commits, queries, or source
links. Distinguish a verified contradiction from missing evidence, and where
the wording overreaches, offer the strongest accurate statement supported by
the record.

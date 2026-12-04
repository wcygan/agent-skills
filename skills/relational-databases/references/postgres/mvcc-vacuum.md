---
title: MVCC and VACUUM
description: MVCC internals, VACUUM/autovacuum tuning, and bloat prevention
tags: postgres, mvcc, vacuum, autovacuum, xid, bloat, dead-tuples
---

# MVCC and VACUUM

## MVCC

Every `UPDATE` creates a new tuple and marks the old one dead; `DELETE` marks tuples dead. Dead tuples accumulate until `VACUUM` reclaims space. Each transaction gets a 32-bit XID (2^32 ≈ 4B values, but modular comparison means the effective danger zone is 2^31 ≈ 2B). VACUUM must freeze old XIDs to prevent wraparound.

## VACUUM vs VACUUM FULL

Ordinary `VACUUM` makes space reusable while allowing most normal traffic. `VACUUM FULL` rewrites the table under an exclusive lock. Tools such as `pg_squeeze` or `pg_repack` have different eligibility, lock, and space costs.

## Autovacuum Tuning

Triggers when dead tuples > `Min(autovacuum_vacuum_max_threshold, autovacuum_vacuum_threshold + autovacuum_vacuum_scale_factor * reltuples)`. `autovacuum_vacuum_max_threshold` defaults to 100M (PG 18+), capping the threshold for very large tables. Also triggers on inserts exceeding `autovacuum_vacuum_insert_threshold + autovacuum_vacuum_insert_scale_factor * reltuples * pct_not_frozen` (ensures insert-only tables get frozen; PG 13+). For large/hot tables, set per-table overrides:

- A smaller `autovacuum_vacuum_scale_factor` can trigger earlier work on large tables.
- Reducing `autovacuum_vacuum_cost_delay` or raising `autovacuum_vacuum_cost_limit` lets vacuum consume more I/O. Check foreground latency and whether vacuum keeps up.
- `autovacuum_freeze_max_age` — default 200M; triggers anti-wraparound vacuum.
- `vacuum_failsafe_age` — default 1.6B; last-resort mode (PG 14+) that disables throttling and skips index vacuuming when wraparound is imminent.

## Key Monitoring Queries

Dead tuples: `SELECT relname, n_dead_tup, last_autovacuum FROM pg_stat_user_tables ORDER BY n_dead_tup DESC;`

XID age: `SELECT datname, age(datfrozenxid) AS xid_age FROM pg_database ORDER BY xid_age DESC;`

Long transactions: `SELECT pid, state, now() - xact_start AS tx_age FROM pg_stat_activity WHERE xact_start IS NOT NULL ORDER BY xact_start;`

## Interpreting the symptoms

Long transactions can prevent reclamation even when vacuum runs frequently. Application scope and `idle_in_transaction_session_timeout` affect how long they persist. Per-table tuning can help when churn is concentrated. Global changes reach unrelated workloads.

Monitor `age(datfrozenxid)` against transaction consumption and the time available to intervene. Disabling routine autovacuum risks accumulating dead tuples and stale statistics. See [routine vacuuming](https://www.postgresql.org/docs/current/routine-vacuuming.html).

---
title: MVCC Transactions and Concurrency
description: Transaction isolation levels, XID wraparound prevention, serialization errors, and long-transaction impact
tags: postgres, mvcc, transactions, isolation, xid-wraparound, concurrency, serialization
---

# MVCC Transactions and Concurrency

## Transaction Isolation Levels

- **READ UNCOMMITTED** — treated as READ COMMITTED in PostgreSQL; no dirty reads ever.
- **READ COMMITTED** (default): new snapshot per statement; can see different data within same tx.
- **REPEATABLE READ**: snapshot at first query; can cause serialization errors on write conflicts.
- **SERIALIZABLE**: strongest; transactions appear serial; requires retry logic in app code.

Ordinary snapshot reads can run alongside row updates. Explicit locking reads, conflicting writes, and table locks can still block.

## XID Wraparound

Visibility comparisons use a moving window of 32-bit transaction IDs. Freezing, including via `VACUUM FREEZE`, protects old tuples as that window advances. A cluster approaching exhaustion may refuse new transactions. Monitor age and vacuum progress. Recovery depends on the server version and failure state. Consult the [vacuuming and wraparound notes](https://www.postgresql.org/docs/current/routine-vacuuming.html) for the relevant version.

## XID Age Monitoring

```sql
SELECT datname, age(datfrozenxid),
  ROUND(100.0 * age(datfrozenxid) / 2147483648, 2) AS pct
FROM pg_database ORDER BY age(datfrozenxid) DESC;
```

## Long Transaction Impact

A single long-running transaction blocks VACUUM from removing dead tuples across the **entire database**. Causes table bloat, increased disk, slower queries, cache pollution. `idle_in_transaction` connections are the #1 operational MVCC issue. Set `idle_in_transaction_session_timeout` (30s–5min). Dead tuples waste I/O on seq scans and cause useless heap lookups from indexes.

## Serialization Errors

A serialization failure invalidates the transaction. An application may surface the conflict or retry the whole transaction with fresh decisions when side effects are safe to repeat. Shorter transactions can reduce conflicts.

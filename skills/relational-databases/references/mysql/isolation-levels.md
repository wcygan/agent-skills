---
title: InnoDB Transaction Isolation Levels
description: Best practices for choosing and using isolation levels
tags: mysql, transactions, isolation, innodb, locking, concurrency
---

# InnoDB isolation levels

Choose the visibility and concurrency guarantees the transaction needs. The [InnoDB isolation guide](https://dev.mysql.com/doc/refman/8.4/en/innodb-transaction-isolation-levels.html) explains how snapshots and locks differ.

```sql
SELECT @@transaction_isolation;
SET SESSION TRANSACTION ISOLATION LEVEL READ COMMITTED;  -- per-session only
```

## Autocommit Interaction
- Default: `autocommit=1` (each statement is its own transaction).
- With `autocommit=0`, transactions span multiple statements until `COMMIT`/`ROLLBACK`.
- Isolation level applies per transaction. SERIALIZABLE behavior differs based on autocommit setting (see SERIALIZABLE section).

## Locking vs Non-Locking Reads
- **Non-locking reads**: plain `SELECT` statements use consistent reads (MVCC snapshots). They don't acquire locks and don't block writers.
- **Locking reads**: `SELECT ... FOR UPDATE` (exclusive) or `SELECT ... FOR SHARE` (shared) acquire locks and can block concurrent modifications.
- `UPDATE` and `DELETE` statements are implicitly locking reads.

## REPEATABLE READ (InnoDB default)
- Consistent reads: snapshot established at first read; all plain SELECTs within the transaction read from that same snapshot (MVCC). Plain SELECTs are non-locking and don't block writers.
- Locking reads/writes use **next-key locks** (row + gap) — prevents phantoms. Exception: a unique index with a unique search condition locks only the index record, not the gap.
- A stable snapshot can help reports. A separate check followed by an insert can still race. A unique constraint can enforce uniqueness across writers. An upsert such as `INSERT ... ON DUPLICATE KEY UPDATE` can handle a conflict when updates are intended.
- Mixing locking statements (`SELECT ... FOR UPDATE`, `UPDATE`, `DELETE`) with non-locking `SELECT` statements in one transaction can expose different states (current and snapshot).

## READ COMMITTED
- Fresh snapshot per SELECT; **record locks only** (gap locks disabled for searches/index scans, but still used for foreign-key and duplicate-key checks) — more concurrency, but phantoms possible.
- Reduced gap locking can help overlapping writes. `SHOW ENGINE INNODB STATUS` can reveal which locks actually conflicted. A session change limits the scope while testing. A global change can affect unrelated applications.

## SERIALIZABLE

Stronger isolation can increase contention. With autocommit disabled, InnoDB converts plain reads to shared locking reads at this level. Explicit locks in a weaker mode protect only the access paths covered. Check the full concurrent behavior before substituting them.

## READ UNCOMMITTED

Dirty reads can expose work that later rolls back. That makes this unsuitable for decisions that depend on committed values.

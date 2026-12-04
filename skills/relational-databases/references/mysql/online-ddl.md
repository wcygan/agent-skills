---
title: Online DDL and Schema Migrations
description: Lock-safe ALTER TABLE guidance
tags: mysql, ddl, schema-migration, alter-table, innodb
---

# Online DDL

Not all `ALTER TABLE` is equal — some block writes for the entire duration.

## Algorithm Spectrum

| Algorithm | What Happens | DML During? |
|---|---|---|
| `INSTANT` | Metadata-only change | Yes |
| `INPLACE` | Rebuilds in background | Usually yes |
| `COPY` | Full table copy to tmp table | **Blocked** |

When a fallback could disrupt traffic, specifying a supported algorithm lets the operation fail if the server cannot use it.
```sql
ALTER TABLE orders ADD COLUMN note VARCHAR(255) DEFAULT NULL, ALGORITHM=INSTANT;
-- Fails loudly if INSTANT isn't possible, rather than silently falling back to COPY.
```

## What Supports INSTANT (MySQL 8.0+)
- Adding a column (at any position as of 8.0.29; only at end before 8.0.29)
- Dropping a column (8.0.29+)
- Renaming a column (8.0.28+)

**Not INSTANT**: adding indexes (uses INPLACE), dropping indexes (uses INPLACE; typically metadata-only), changing column type, extending VARCHAR (uses INPLACE), adding columns when INSTANT isn't supported for the table/operation.

## Lock Levels
`LOCK=NONE` (concurrent DML), `LOCK=SHARED` (reads only), `LOCK=EXCLUSIVE` (full block), `LOCK=DEFAULT` (server chooses maximum concurrency; default).

If concurrent writes matter, check [which lock modes the operation supports](https://dev.mysql.com/doc/refman/8.4/en/alter-table.html). For compatible in-place changes, `LOCK=NONE` can reject a more restrictive fallback. `INSTANT` uses the default lock mode.

## Large or busy tables
Even `INPLACE` operations typically hold brief metadata locks at start/end. The commit phase requires an exclusive metadata lock and will wait for concurrent transactions to finish; long-running transactions can block DDL from completing.

On huge tables, consider external tools:
- **pt-online-schema-change**: creates shadow table, syncs via triggers.
- **gh-ost** uses the binlog. Check topology, privileges, and cutover behavior when comparing tools.

## Replication Considerations
- DDL replicates to replicas and executes there, potentially causing lag (especially COPY-like rebuilds).
- INSTANT operations minimize replication impact because they complete quickly.
- INPLACE operations can still cause lag and metadata lock waits on replicas during apply.

## PlanetScale Users
On PlanetScale Vitess, deploy requests can handle online changes. Check what the branch configuration supports.

## Production impact
Never run `ALTER TABLE` on production without checking the algorithm. A surprise `COPY` on a 100M-row table can lock writes for hours.

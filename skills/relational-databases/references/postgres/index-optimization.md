---
title: Index Optimization Queries
description: Index audit queries
tags: postgres, indexes, unused-indexes, duplicate-indexes, invalid-indexes, bloat, HOT, write-amplification, planner-tuning, optimization
---

# Index Optimization

## Identify Unused Indexes

Zero recorded scans can flag candidates for investigation. Check the statistics window, infrequent jobs, replica traffic, and constraints.

```sql
-- Inspect the statistics reset timestamp. A reset would erase evidence.
SELECT
   s.schemaname,
   s.relname AS table_name,
   s.indexrelname AS index_name,
   pg_size_pretty(pg_relation_size(s.indexrelid)) AS index_size
 FROM pg_catalog.pg_stat_user_indexes s
 JOIN pg_catalog.pg_index i ON s.indexrelid = i.indexrelid
 WHERE s.idx_scan = 0
   AND 0 <> ALL (i.indkey)       -- exclude expression indexes
   AND NOT i.indisunique          -- exclude UNIQUE indexes
   AND NOT EXISTS (               -- exclude constraint-backing indexes
     SELECT 1 FROM pg_catalog.pg_constraint c
     WHERE c.conindid = s.indexrelid
   )
 ORDER BY pg_relation_size(s.indexrelid) DESC;
```

## Identify Duplicate Indexes

Indexes with identical definitions (after normalizing names) on the same table are duplicates:

```sql
SELECT
  schemaname || '.' || tablename AS table,
  array_agg(indexname) AS duplicate_indexes,
  pg_size_pretty(sum(pg_relation_size((schemaname || '.' || indexname)::regclass))) AS total_size
FROM pg_indexes
WHERE schemaname NOT IN ('pg_catalog', 'information_schema')
GROUP BY schemaname, tablename,
  regexp_replace(indexdef, 'INDEX \S+ ON ', 'INDEX ON ')
HAVING count(*) > 1;
```

> **Warning:** Confirm with a human before dropping duplicate indexes. Some "duplicates" differ in practical use (operator classes, collations, predicates, sort order) and may be required for critical workloads.

## Identify Invalid Indexes

Failed `CREATE INDEX CONCURRENTLY` builds leave INVALID indexes maintained on every write but never used for reads.
`CREATE INDEX CONCURRENTLY IF NOT EXISTS` can skip an existing invalid index. Inspect its definition, dependencies, and build status before planning recovery.

```sql
SELECT indexrelname FROM pg_stat_user_indexes s
JOIN pg_index i ON s.indexrelid = i.indexrelid WHERE NOT i.indisvalid;
```

> **Warning:** Confirm with a human before dropping invalid indexes. Validate index health and workload impact first, then drop/rebuild during a controlled window.

## Index counts

Counts can point to tables worth examining. The cost depends on index width, overlap, updates, and which reads benefit.

```sql
SELECT relname AS table, count(*) as index_count
FROM pg_stat_user_indexes
GROUP BY relname
ORDER BY count(*) DESC;
```

## Index Bloat Detection

VACUUM removes dead tuples but does **not** reclaim empty index page space — only `REINDEX` or `pg_repack` compacts pages.
Detect with `pgstattuple`:

```sql
CREATE EXTENSION IF NOT EXISTS pgstattuple;
SELECT avg_leaf_density FROM pgstatindex('my_index');
```

Interpret leaf density against fillfactor, growth, and access patterns. If excess space is costly, options include `REINDEX CONCURRENTLY` (PG 12+) for an index or `pg_repack` for broader changes. Check eligibility, lock impact, and temporary space.

## HOT Update Monitoring

[HOT updates](https://www.postgresql.org/docs/current/storage-hot.html) can avoid new ordinary index entries when the new tuple fits on the same heap page and the changed columns are eligible.

```sql
SELECT relname, round(100.0 * n_tup_hot_upd / nullif(n_tup_upd, 0), 1) AS hot_pct
FROM pg_stat_user_tables WHERE n_tup_upd > 0 ORDER BY n_tup_upd DESC;
```

A lower table `fillfactor` leaves room for updates at the cost of less dense reads. Indexing frequently changed values can limit HOT. Weigh the read benefit, partial index options, and actual update rate. PostgreSQL 16+ treats summarizing indexes such as BRIN differently for HOT eligibility.

## Write Amplification

Extra indexes can amplify write work. The effect depends on which entries change. In a [Percona PG 17.4 over-indexing benchmark](https://www.percona.com/blog/benchmarking-postgresql-the-hidden-cost-of-over-indexing/), moving from 7 to 39 indexes showed a **58% throughput drop**.

`wal_compression` can shrink full-page images at a CPU cost. `max_wal_size` affects checkpoint frequency and recovery considerations.

## Planner Tuning

- `random_page_cost` models random reads relative to sequential reads. Storage and cache behavior affect the estimate.
- `effective_cache_size` estimates cache available to a query, including the OS cache.
- Correlated columns may benefit from `CREATE STATISTICS` with dependencies, distinct counts, or common value lists, followed by `ANALYZE`.
- Raising a column statistics target can improve estimates for skewed data at extra analysis cost. One example is `ALTER TABLE t ALTER COLUMN c SET STATISTICS 500` followed by `ANALYZE`.

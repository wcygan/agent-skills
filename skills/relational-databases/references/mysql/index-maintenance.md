---
title: Index Maintenance and Cleanup
description: Index maintenance
tags: mysql, indexes, maintenance, unused-indexes, performance
---

# Index Maintenance

## Find Unused Indexes

```sql
-- Requires performance_schema enabled (default in MySQL 5.7+)
-- "Unused" here means no reads/writes since last restart.
SELECT object_schema, object_name, index_name, COUNT_READ, COUNT_WRITE
FROM performance_schema.table_io_waits_summary_by_index_usage
WHERE object_schema = 'mydb'
  AND index_name IS NOT NULL AND index_name != 'PRIMARY'
  AND COUNT_READ = 0 AND COUNT_WRITE = 0
ORDER BY COUNT_WRITE DESC;
```

Sometimes you'll also see indexes with **writes but no reads** (overhead without query benefit). Review these carefully: some are required for constraints (UNIQUE/PK) even if not used in query plans.

```sql
SELECT object_schema, object_name, index_name, COUNT_READ, COUNT_WRITE
FROM performance_schema.table_io_waits_summary_by_index_usage
WHERE object_schema = 'mydb'
  AND index_name IS NOT NULL AND index_name != 'PRIMARY'
  AND COUNT_READ = 0 AND COUNT_WRITE > 0
ORDER BY COUNT_WRITE DESC;
```

Counters can reset on restart. A quiet interval can miss seasonal jobs or maintenance. Check the observation window and dependencies before proposing removal.

## Find Redundant Indexes

`(a, b)` can serve lookups by `a`, but `(a)` may enforce uniqueness, be smaller, or serve a different order. `(a,b)` and `(a,c)` support different searches. Treat apparent overlap as a reason to investigate.

```sql
-- The sys schema provides a view (MySQL 5.7.7+)
SELECT table_schema, table_name,
  redundant_index_name, redundant_index_columns,
  dominant_index_name, dominant_index_columns
FROM sys.schema_redundant_indexes
WHERE table_schema = 'mydb';
```

## Check Index Sizes

```sql
SELECT database_name, table_name, index_name,
  ROUND(stat_value * @@innodb_page_size / 1024 / 1024, 2) AS size_mb
FROM mysql.innodb_index_stats
WHERE stat_name = 'size' AND database_name = 'mydb'
ORDER BY stat_value DESC;
-- stat_value is in pages; multiply by innodb_page_size for bytes
```

## Index Write Overhead
Indexes trade read savings against space and maintenance on writes. The cost depends on which entries change.

- **INSERT**: each secondary index adds a write
- **UPDATE**: changing indexed columns updates all affected indexes
- **DELETE**: removes entries from all indexes

InnoDB can defer some secondary index updates via the change buffer, but excessive indexing still reduces write throughput.

## Update Statistics (ANALYZE TABLE)
The optimizer relies on index cardinality and distribution statistics. After large data changes, refresh statistics:

```sql
ANALYZE TABLE orders;
```

This updates statistics (does not rebuild the table).

## Rebuild / Reclaim Space (OPTIMIZE TABLE)
`OPTIMIZE TABLE` can reclaim space and rebuild indexes:

```sql
OPTIMIZE TABLE orders;
```

For InnoDB this effectively rebuilds the table and indexes and can be slow on large tables.

## Invisible Indexes (MySQL 8.0+)
Test removing an index without dropping it:

```sql
ALTER TABLE orders ALTER INDEX idx_status INVISIBLE;
ALTER TABLE orders ALTER INDEX idx_status VISIBLE;
```

Invisible indexes are still maintained on writes (overhead remains), but the optimizer won't consider them.

## Index Maintenance Tools

### Online DDL (Built-in)
Most add/drop index operations are online-ish but still take brief metadata locks:

```sql
ALTER TABLE orders ADD INDEX idx_status (status), ALGORITHM=INPLACE, LOCK=NONE;
```

### pt-online-schema-change / gh-ost
For very large tables or high-write workloads, online schema change tools can reduce blocking by using a shadow table and a controlled cutover (tradeoffs: operational complexity, privileges, triggers/binlog requirements).

## When to revisit
Changes in workload, write cost, or storage can justify comparing `performance_schema` activity with `EXPLAIN` plans for important queries. Index count alone says little about value.

---
title: Indexing Best Practices
description: Index design guide
tags: postgres, indexes, composite, partial, covering, gin, brin
---

# Indexing Best Practices

## Which access paths matter?

Filters, joins, ordering, and checks on referencing foreign keys can benefit from an index. Compare the work saved against maintenance and storage. PostgreSQL does not create an index on referencing columns automatically. `EXPLAIN` shows the chosen plan. `EXPLAIN ANALYZE` executes the statement.

## Composite Indexes

For this query a B-tree can narrow the equality prefix before scanning the range. Other queries, including those that omit the leading key, can change the best order. See [multicolumn indexes](https://www.postgresql.org/docs/current/indexes-multicolumn.html).

```sql
-- WHERE status = 'active' AND created_at > '2026-01-01'
CREATE INDEX order_status_created_idx ON orders (status, created_at);
```

For `(a, b)`, a condition on `a` can locate a contiguous range. With only `b`, the usefulness of the index depends on the plan, data distribution, and server version.

## Partial Indexes

A smaller index can focus on a subset that matters. The planner needs to establish that the query satisfies the index predicate.

```sql
CREATE INDEX order_active_idx ON orders (customer_id)
  WHERE status = 'active';
```

## Covering Indexes

Including projected values can save heap visits. Wider entries cost space and may slow writes. Check how often the plan actually fetches heap rows.

## Index Types

| Type | Use Case | Example |
| --- | --- | --- |
| B-tree (default) | Equality, range, sorting | `WHERE id = 1`, `ORDER BY date` |
| GIN | Arrays, JSONB, full-text | `WHERE tags @> ARRAY['x']` |
| GiST | Geometric, range types, full-text | PostGIS, `tsrange`, `tsvector` |
| BRIN | Large sequential/time-series | Append-only logs, events (requires physical row order correlation) |

```sql
CREATE INDEX metadata_idx ON orders USING GIN (metadata);       -- JSONB
CREATE INDEX event_created_idx ON event USING BRIN (created_at); -- time-series
```

## Guidelines

- A name such as `{table}_{column}_idx` can identify a simple index where it fits local conventions.
- Review for unused indexes periodically
- **Always confirm with a human before removing or dropping any indexes** — even unused ones may serve a purpose not reflected in recent stats
- A partial index can shrink the search space for a recurring subset.
- A covering index trades extra storage and writes for potential index-only reads.

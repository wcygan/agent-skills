---
title: SQL Query Patterns
description: Query shapes and their tradeoffs
tags: postgres, sql, query-optimization, n-plus-one, pagination
---

# SQL Query Patterns

## Query Structure

A narrower projection can reduce transfer and make an index-only scan possible.
```sql
-- All columns
SELECT * FROM users WHERE status = 'active';
-- Selected columns
SELECT id, name, email FROM users WHERE status = 'active';
```

A correlated subquery can repeat work. A join and aggregate can process more rows up front. Compare plans for the expected cardinalities.
```sql
-- Correlated count
SELECT id, (SELECT COUNT(*) FROM orders WHERE orders.user_id = users.id) FROM users;
-- Grouped count
SELECT u.id, COUNT(o.id) FROM users u LEFT JOIN orders o ON o.user_id = u.id GROUP BY u.id;
```

A limit bounds a preview. For a complete result, consider streaming or pagination with stable ordering.
```sql
SELECT id, message FROM log WHERE level = 'error' ORDER BY created_at DESC LIMIT 100;
```

A range on the indexed column can expose a useful access path. An expression index is another option. Check time zones and boundary semantics.
```sql
-- Predicate on an expression
SELECT * FROM users WHERE date_trunc('day', created_at) = '2023-01-01';
-- Range on the original column
SELECT * FROM users WHERE created_at >= '2023-01-01' AND created_at < '2023-01-02';
```

## N+1 Detection

Batching can reduce round trips. Account for result order, duplicate IDs, and missing rows.
```python
# One query per ID
for uid in user_ids:
    cursor.execute("SELECT name FROM users WHERE id = %s", (uid,))
# Batch using a PostgreSQL array
cursor.execute("SELECT id, name FROM users WHERE id = ANY(%s)", (list(user_ids),))
# Alternative with a driver that expands tuples
# cursor.execute("SELECT id, name FROM users WHERE id IN %s", (tuple(user_ids),))
```

**ORM lazy loading → eager loading:**
```python
# Lazy loading may issue one query per user
for user in User.query.all():
    print(user.posts)
# Joined loading can multiply result rows
users = User.query.options(joinedload(User.posts)).all()
```

## Query Rewrites

**UNION → UNION ALL** — skip deduplication when duplicates are impossible or acceptable.

`EXISTS` expresses a membership test and can stop at a match. Compare plans and NULL semantics when rewriting `IN`.
```sql
SELECT id, name FROM users u
WHERE EXISTS (SELECT 1 FROM orders o WHERE o.user_id = u.id AND o.total > 100);
```

An offset permits a jump to a page but can discard many rows. A cursor works
well for sequential access with a stable tie-breaker and matching index.

```sql
SELECT id, title FROM article ORDER BY created_at DESC, id DESC LIMIT 20 OFFSET 10000;

-- Continue after the last visible pair.

SELECT id, title FROM article
WHERE (created_at, id) < ('2025-06-15T12:00:00Z', 987654)
ORDER BY created_at DESC, id DESC LIMIT 20;
```

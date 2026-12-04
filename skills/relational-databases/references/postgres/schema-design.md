---
title: PostgreSQL Schema Design
description: Schema design guide
tags: postgres, schema, primary-keys, data-types, foreign-keys, naming
---

# Schema Design

## Primary Keys

An identity column is convenient when the database assigns keys. UUIDs support independent generation. Time-ordered UUIDs such as those produced by `uuidv7()` on supported versions can improve locality.

```sql
CREATE TABLE user_account (
  id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  email TEXT NOT NULL UNIQUE
);
```

Random UUID PKs (v4) can cause index fragmentation; UUIDs are also larger (16 vs 8 bytes for BIGINT) and can slow joins.

## Data Types

| Decision | What matters |
| --- | --- |
| `TEXT` or `VARCHAR` | Is there a meaningful length limit? |
| Relational columns or `JSONB` | Which values need constraints, joins, or flexible structure? |
| `TIMESTAMPTZ` or `TIMESTAMP` | Does the value identify an instant or a local wall time? |
| Integer width | How many identifiers might be consumed, including gaps? |
| Extension types | Does the deployment support them? |

A `CHECK` can be convenient when the set of allowed values changes. An enum can share one ordered domain across columns.

```sql
CREATE TABLE orders (
  id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  status TEXT NOT NULL CHECK (status IN ('pending', 'shipped', 'delivered'))
);
```

## Foreign Keys

- PostgreSQL does not automatically index referencing columns. Parent changes or frequent joins can justify an index. See [foreign keys](https://www.postgresql.org/docs/current/ddl-constraints.html).
- Cycles can complicate insert and deletion order.
- Choose deletion behavior from ownership. Cascading deletes can remove dependent data. `ON DELETE SET NULL` needs a nullable relationship.

```sql
CREATE TABLE orders (
  id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  customer_id BIGINT NOT NULL REFERENCES customer(id) ON DELETE CASCADE
);
CREATE INDEX order_customer_id_idx ON orders (customer_id);
```

## Example naming conventions

- Tables: singular snake_case (`user_account`, `order_item`)
- Columns: singular snake_case (`created_at`, `user_id`)
- Indexes: `{table}_{column}_idx`
- Constraints: `{table}_{column}_{type}` (e.g., `order_status_check`)

## Other tradeoffs

Use `NOT NULL` when absence would violate the model. A creation timestamp helps when the time matters. Normalization keeps shared facts consistent. Duplicating data can reduce read work at the cost of keeping copies in sync.

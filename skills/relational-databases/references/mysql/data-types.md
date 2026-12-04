---
title: MySQL Data Type Selection
description: Data type reference
tags: mysql, data-types, numeric, varchar, datetime, json
---

# Data Types

A compact type can fit more rows per page. Allow for growth, precision, and compatibility with related columns.

## Numeric Sizes
| Type | Bytes | Unsigned Max |
|---|---|---|
| `TINYINT` | 1 | 255 |
| `SMALLINT` | 2 | 65,535 |
| `MEDIUMINT` | 3 | 16.7M |
| `INT` | 4 | 4.3B |
| `BIGINT` | 8 | 18.4 quintillion |

Choose key width for expected identifier consumption, including gaps. For exact money amounts, match precision, scale, and rounding to the currency and calculations. `DECIMAL(19,4)` is one example.

## Strings
- `VARCHAR(N)` over `TEXT` when bounded — can be indexed directly.
- **`N` matters**: `VARCHAR(255)` vs `VARCHAR(50)` affects memory allocation for temp tables and sorts.

## TEXT/BLOB Indexing
- You generally can't index `TEXT`/`BLOB` fully; use prefix indexes: `INDEX(text_col(255))`.
- Prefix length limits depend on InnoDB row format:
  - DYNAMIC/COMPRESSED: 3072 bytes max (≈768 chars with utf8mb4)
  - REDUNDANT/COMPACT: 767 bytes max (≈191 chars with utf8mb4)
- For keyword search, consider `FULLTEXT` indexes instead of large prefix indexes.

## Date/Time
- `TIMESTAMP`: 4 bytes, auto-converts timezone, but **2038 limit**. Use `DATETIME` for dates beyond 2038.

```sql
created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
```

## JSON
JSON can suit variable attributes. A generated column can expose a frequently queried value for indexing.

```sql
ALTER TABLE products
  ADD COLUMN color VARCHAR(50) GENERATED ALWAYS AS (attributes->>'$.color') STORED,
  ADD INDEX idx_color (color);
```

For stable fields, scalar columns can simplify validation and queries.

## Generated Columns
Use generated columns for computed values, JSON extraction, or functional indexing:

```sql
-- VIRTUAL (default): computed on read, no storage
ALTER TABLE orders
  ADD COLUMN total_cents INT GENERATED ALWAYS AS (price_cents * quantity) VIRTUAL;

-- STORED: computed on write, can be indexed
ALTER TABLE products
  ADD COLUMN name_lower VARCHAR(255) GENERATED ALWAYS AS (LOWER(name)) STORED,
  ADD INDEX idx_name_lower (name_lower);
```

Virtual columns trade computation on read for row space. Stored columns materialize the result on write. InnoDB can also maintain secondary indexes on virtual generated columns.

## ENUM/SET
Lookup tables can simplify frequent changes to the allowed values. Changing `ENUM` or `SET` may require costly DDL.

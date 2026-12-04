---
title: PlanetScale PostgreSQL Extensions
description: Extension reference
tags: postgres, extensions
---

# PostgreSQL Extensions on PlanetScale

Availability changes by service and configuration. Check current support when a design depends on an extension.

## Enabling Extensions

Some extensions must first be **enabled in the PlanetScale Dashboard** (Clusters > Extensions) before they can be created in SQL. This often requires a database restart.

Once enabled in the dashboard, create the extension in SQL:

```sql
CREATE EXTENSION IF NOT EXISTS <extension_name>;
```

## Choosing extensions

The [PlanetScale extensions docs](https://planetscale.com/docs/postgres/extensions) and branch settings can establish availability. For example, `pg_stat_statements` can provide a query baseline where supported.

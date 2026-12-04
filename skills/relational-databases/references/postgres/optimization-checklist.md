---
title: Database Optimization Checklist
description: Optimize checklist
tags: postgres, optimization, indexes, partitioning, maintenance
---

# Optimization Checklist

Possible leads depend on the symptom. Compare against the actual workload.

- For expensive writes, inspect overlapping or rarely scanned indexes. Check constraints, the statistics window, and infrequent jobs.
- For retention costs, compare archival and partitioning against access patterns, recovery needs, and migration costs.
- For schema changes, check extension availability, foreign key dependencies, and the space and locality costs of identifiers.
- For connection pressure, compare pooling with the application’s session requirements.
- **Always confirm with a human before removing any indexes, dropping partitions, archiving tables, or performing other destructive actions**

---
name: relational-databases
description: Design schemas, diagnose SQL performance and contention, and plan database changes. Includes MySQL/InnoDB and PostgreSQL references.
license: MIT
metadata:
  upstream-repository: https://github.com/planetscale/database-skills
  upstream-revision: f6ed002d03084cb39c01d1d58904d47a36f5322a
  maintenance: local
---

# Relational databases

What must stay correct, and which workload matters? Choose evidence that
can distinguish plausible causes in the actual engine, version, and hosting
environment. Treat example settings and thresholds as hypotheses to check.

Weigh gains against write cost, storage, and operational risk. A quiet index
may still enforce a constraint or serve an infrequent job. For a production
change, identify how to detect a regression and recover.

EXPLAIN ANALYZE can execute the statement. Get approval before destructive
operations outside disposable data you created. That includes ones that may
not look destructive: ending another session, resetting statistics, detaching
a partition, or dropping a replication slot.

The [MySQL and InnoDB](references/mysql/index.md) and
[PostgreSQL](references/postgres/index.md) guides cover engine-specific
behavior, diagnostics, and options. Other engines may make different tradeoffs.

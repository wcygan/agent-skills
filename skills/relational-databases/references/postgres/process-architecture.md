---
title: Process Architecture
description: PostgreSQL multi-process model, connection management, and auxiliary processes
tags: postgres, processes, connections, pooling, memory, operations
---

# Process Architecture

PostgreSQL uses a **multi-process** model, not multi-threaded: one OS process per client connection. The postmaster is the parent; it spawns backend processes per connection. Each backend has some private memory (`work_mem`, temp buffers). 1000 connections = 1000 processes (~5–10MB base + query memory each). There is also a large buffer shared amongst all.

## Auxiliary Processes

WAL Writer, Background Writer, Checkpointer, Autovacuum Launcher/Workers, Archiver, WAL Summarizer (PG 17+). These run alongside backends and are not spawned per connection.

## Memory Risk

`work_mem` is per-operation, not per-query. Estimate: `work_mem × operations_per_query × parallel_workers × connections` can grow very large at high concurrency. Scale connections and parallelism before raising `work_mem`.

## Connection pooling

Each client backend uses a process and memory. PgBouncer can let clients share fewer backends where session semantics allow. Changing `max_connections` requires a restart. Include reserved slots such as `superuser_reserved_connections` in capacity estimates.

## Monitoring

```sql
SELECT state, count(*) FROM pg_stat_activity WHERE backend_type = 'client backend' GROUP BY state;
```

```sql
-- Show used and free connection slots
SELECT count(*) AS used, max(max_conn) - count(*) AS free
FROM pg_stat_activity, (SELECT setting::int AS max_conn FROM pg_settings WHERE name = 'max_connections') s
WHERE backend_type = 'client backend';
```

`pg_activity` offers an interactive view. Size alerts around headroom and time to react. Idle transactions can hold locks and prevent reclamation.

## Common Problems

| Symptom | What might help? |
| --- | --- |
| `too many clients already` | Look for leaked connections, overlapping pools, and idle sessions. |
| High memory or OOM | Compare concurrent operations, `work_mem`, pooling, and long-running queries. |
| Stuck process | Identify the session, owner, and wait. `SELECT pg_cancel_backend(pid);` targets a query. `SELECT pg_terminate_backend(pid);` ends the session. **Get human approval before terminating a backend** because this can abort work and disrupt the application. |

---
title: Memory Architecture and OOM Prevention
description: PostgreSQL shared/private memory layout, OS page cache interaction, and OOM avoidance strategies
tags: postgres, memory, shared_buffers, work_mem, oom, architecture, operations
---

# Memory Architecture and OOM Prevention

## Memory Areas

- **Shared memory**: `shared_buffers` — main data cache, all processes, requires restart to change.
- **Private per backend**: `work_mem` (sorts/hashes/joins, per-operation); `maintenance_work_mem` (VACUUM, CREATE INDEX, ALTER TABLE ADD FOREIGN KEY); `temp_buffers` (8MB default).
- `effective_cache_size` estimates the cache available to a query. Changing it affects planning without allocating memory.
- **Hash multiplier**: `hash_mem_multiplier` (default 2.0) means hash ops use up to 2× `work_mem`.

## Memory Multiplication Danger

Maximum potential: `work_mem × operations_per_query × (parallel_workers + 1) × connections` (leader participates by default via `parallel_leader_participation = on`; hash operations use up to `hash_mem_multiplier × work_mem`, default 2.0). Example: 128MB work_mem, 3 ops (2 sorts + 1 hash join), 2 parallel workers, 100 connections → 2 sorts at 128MB = 256MB, 1 hash join at 128MB × 2.0 = 256MB, per process = 512MB, × 3 processes (2 workers + leader) = 1536MB/query, × 100 connections = **~150GB** worst case. This case is rare.
Peak demand depends on how many operations overlap. Allow for other processes, bursts, and container limits.

## OS Page Cache (Double Buffering)

Data exists in both `shared_buffers` and OS page cache. A miss in shared_buffers can still hit OS cache (avoiding disk I/O). Extremely large shared_buffers can hurt performance: less OS cache, slower startup, heavier checkpoints. Optimal split depends on workload (OLTP vs OLAP).

## Options when memory is tight

- Pooling can reduce simultaneous backends when clients can share connections.
- A smaller default `work_mem` can limit concurrent demand. A session override can help a specific large sort.
- A lower `max_parallel_workers_per_gather` can trade single-query speed for headroom.
- A suitable `statement_timeout` can bound runaway work when the caller can handle cancellation.
- Monitor: `dmesg -T | grep "killed process"` and `temp_blks_written` in pg_stat_statements.

## Evidence for tuning

- Session changes can isolate an experiment. Global changes affect other workloads.
- Suspect OOM when memory spikes during high concurrency, dashboards, or large batch jobs.
- `temp_blks_written` can reveal spills. Compare their cost with the memory available under concurrency.
- Maintenance operations may have room for larger allocations. Account for concurrent workers and `autovacuum_work_mem` when sizing `maintenance_work_mem`.
- `shared_buffers` change requires full restart; `work_mem` is per-session changeable.

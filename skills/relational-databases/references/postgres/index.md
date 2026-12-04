# PostgreSQL references

| Task | Read as needed |
| --- | --- |
| Tables, constraints, and partitioning | [Schema design](schema-design.md), [partitioning](partitioning.md), [storage layout](storage-layout.md) |
| Slow queries and index audits | [Query patterns](query-patterns.md), [index design](indexing.md), [index optimization](index-optimization.md), [optimization checklist](optimization-checklist.md) |
| Autovacuum, long transactions, and wraparound | [MVCC and VACUUM](mvcc-vacuum.md), [transactions](mvcc-transactions.md) |
| Connections, memory, and operational symptoms | [Process architecture and pooling](process-architecture.md), [memory and OOM](memory-management-ops.md), [monitoring](monitoring.md) |
| Durability and recovery | [WAL and checkpoints](wal-operations.md), [replication and failover](replication.md), [backup and recovery](backup-recovery.md) |

## PlanetScale only

- Connection errors, pooled versus direct sessions, or pool limits → [Connections](ps-connections.md), [pooling](ps-connection-pooling.md), or [PgBouncer configuration](pgbouncer-configuration.md).
- Extension compatibility → [Extensions](ps-extensions.md).
- Slow-query reports, schema analysis, or branch operations → [Insights](ps-insights.md), [CLI API](ps-cli-api-insights.md), or [CLI commands](ps-cli-commands.md).

[Upstream license](LICENSE.txt).

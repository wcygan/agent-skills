---
title: Backup and Recovery
description: Logical/physical backups, PITR, WAL archiving, backup tools, and recovery strategies
tags: postgres, backup, recovery, pitr, pg_dump, pg_basebackup, wal-archiving, operations
---

# Backup and Recovery

A restore test shows whether the backup and recovery procedure meet the recovery objective.

## Logical Backups (pg_dump)
[pg_dump](https://www.postgresql.org/docs/current/app-pgdump.html) supports
plain SQL (`-Fp`), custom (`-Fc`), directory (`-Fd`), and tar (`-Ft`) formats.
Plain SQL works well for inspection. Archive formats support selective
restore with `pg_restore`. A directory dump can use parallel workers, for
example `-Fd -j 4`. Choose concurrency with the source load in mind.

Example restore options include `pg_restore -d dbname file.dump` and
`-t tablename` for a selection. Check dependencies and version compatibility.

## Physical backups (pg_basebackup)

Physical backups include the whole cluster and depend on compatible server
versions and platforms. For compressed tar output with progress, one option
is `-Ft -z -P`. Manual procedures using `pg_backup_start()` and
`pg_backup_stop()` also need the returned backup metadata and WAL.

## Point-in-time recovery

A usable base backup and a continuous WAL history can support recovery to a
timestamp, transaction, or named restore point within that history. With
`archive_mode` enabled and a suitable `wal_level`, `archive_command` must
signal success only once the file is safely archived. Premature success risks
losing required history. Persistent failure can fill the source disk.

Test permissions under the server account. `pg_stat_archiver` exposes signals
including `failed_count` and `last_archived_time`. See the
[continuous archiving guide](https://www.postgresql.org/docs/current/continuous-archiving.html)
for setup, retries, and recovery.

## Tool Comparison
| Tool | Use case |
|------|----------|
| pg_dump | Small DBs, migrations, selective restore |
| pg_basebackup | Basic PITR, built-in |
| pgBackRest | Production—parallel, incremental, S3/GCS/Azure, retention |
| Barman | Enterprise PITR, retention policies |
| WAL-G | Cloud-native, S3/GCS/Azure |

## RPO/RTO
How much data loss is acceptable (RPO), and how quickly must service return (RTO)? Compare those goals with the latest recoverable point and measured restore time. A replica may help availability while also replicating an accidental deletion.

## Operational considerations
- Verify integrity with `pg_verifybackup` (PG 13+)
- Test recovery / PITR regularly
- Backing up from a standby can reduce primary load when the backup method supports it.
- Match retention to recovery windows and policy. One example keeps seven daily, four weekly, and twelve monthly copies.
- Monitor archive growth and backup age
- A successful integrity check alone leaves actual recovery time and usability untested.

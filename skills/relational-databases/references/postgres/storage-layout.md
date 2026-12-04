---
title: Storage Layout and Tablespaces
description: PGDATA directory structure, TOAST, fillfactor, tablespaces, and disk management
tags: postgres, storage, pgdata, toast, fillfactor, tablespaces, disk, operations
---

# Storage Layout and Tablespaces

## PGDATA Structure

- **base/** — database files (one subdirectory per database, named by OID)
- **global/** — cluster-wide shared catalogs (pg_database, pg_authid, pg_tablespace)
- **pg_wal/** — WAL files
- **pg_xact/** — transaction commit status

"Cluster" in PostgreSQL = single instance with one PGDATA, not an HA cluster. Each table/index = one or more files, split into 1GB segments. Tables have companion **_fsm** (free space map) and **_vm** (visibility map); indexes have **_fsm** only (no _vm), except hash indexes.

## Visibility Map and Free Space Map

- **_vm** tracks all-visible pages — VACUUM skips these
- **_fsm** tracks free space per page — INSERT uses this to find pages with room
- Both are small files but critical for performance

## TOAST

TOAST can compress or move large values out of line. Storage strategies include PLAIN, EXTENDED, EXTERNAL, and MAIN. The tradeoff depends on compressibility and access. TOAST tables such as `pg_toast.pg_toast_<oid>` also need vacuuming. A narrower projection or separate table may save work when large fields are rarely read.

## Fillfactor

Lower fillfactor leaves page space for updates, which can help HOT eligibility. Denser pages can benefit scans. Compare the tradeoff on the actual workload. Example SQL for one table is `ALTER TABLE t SET (fillfactor = 70);`.

## Tablespaces

`pg_default` (base/), `pg_global` (global/) are built-in. Custom tablespaces: symbolic links in **pg_tblspc/** to other filesystem locations. Use for separating hot data (SSD) from archives (HDD). Moving tablespaces requires exclusive lock on affected tables.

## Disk Monitoring

- `pg_database_size('dbname')`, `pg_total_relation_size('tablename')`, `pg_relation_size('tablename')`
- Estimate headroom for maintenance and writes from growth rate, upcoming operations, and time to intervene.
- Check inode usage (`df -i`) — can run out even with free space
- `pg_wal/` suddenly large = check replication slots and archiving

---
title: Replication
description: Streaming replication, replication slots, synchronous commit levels, failover, and standby management
tags: postgres, replication, streaming, slots, synchronous, failover, standby, operations
---

# Replication

## Streaming Replication for followers

Physical replication streams WAL to compatible standbys, which can serve reads in hot standby mode. Check major version and platform compatibility. A lagging standby needs retained or archived WAL to catch up. If the required history is gone, a fresh base backup such as one from `pg_basebackup` may be necessary.

## Replication Slots

Postgres supports Physical slots (streaming) and logical slots (logical replication). Slots prevent WAL deletion even if standby is offline — can exhaust `pg_wal/` disk. Use `max_slot_wal_keep_size` to cap retained WAL per slot. Use `idle_replication_slot_timeout` (PG 18+) to auto-invalidate idle slots. `wal_keep_size` is a simpler alternative to slots for WAL retention. An inactive slot keeps retaining WAL until its consumer reconnects or the slot is dropped or invalidated. Before proposing a drop, find out what consumes the slot and whether that consumer is coming back, because dropping a slot that is still needed can force a standby rebuild or a logical re-sync.

Slot lag (MB behind): `SELECT slot_name, pg_wal_lsn_diff(pg_current_wal_lsn(), restart_lsn)/1024/1024 AS mb_behind FROM pg_replication_slots;`

Drop inactive slot: `SELECT pg_drop_replication_slot('slot_name');`

**Always confirm with a human before dropping replication slots.** Dropping an active or needed slot can cause downstream issues.

## Synchronous Commit Levels

| Level | Behavior | Use Case |
|-------|----------|----------|
| `off` | Can acknowledge before local WAL flush | A crash can lose recently acknowledged writes |
| `local` | Waits for local WAL fsync only | Local durability only; no standby wait |
| `remote_write` | Waits for standby OS buffer | Data loss on standby OS crash |
| `on` | Waits for standby WAL to disk when `synchronous_standby_names` is set; otherwise same as `local` | Default. Durability depends on standby configuration. |
| `remote_apply` | Waits for standby to apply WAL | Can support immediate reads on the acknowledging standby |

Configure with `synchronous_standby_names`. Use `ANY N` for quorum or `FIRST N` for priority-based sync.

## Quorum and Failure

`FIRST 2 (s1, s2, s3)` selects two eligible standbys by priority. `ANY 2 (s1, s2, s3)` accepts any two. With only one available, transactions requiring two acknowledgments can wait even after local commit. A client timeout can leave the outcome uncertain. Choose redundancy for the failures the service must tolerate.

## Failover

`pg_ctl promote` or `SELECT pg_promote()` (SQL function, PG 12+) converts standby to primary. One-way: promoted standby cannot rejoin as standby without rebuild. `pg_rewind` can resync old primary to new primary (requires `wal_log_hints=on` or data checksums) — faster than full rebuild. After promotion: update connection strings, rebuild old primary as standby, reconfigure other standbys.

## Monitoring

On the primary, query `pg_stat_replication` for each connected standby's `state` (`streaming` = healthy, `catchup` = behind), `sync_state` (`sync`/`async`), and LSN positions (`sent_lsn`, `write_lsn`, `flush_lsn`, `replay_lsn`) to compute lag. On standbys, `pg_stat_wal_receiver` shows the receiver process status and `flushed_lsn`; compare `pg_last_wal_receive_lsn()` vs `pg_last_wal_replay_lsn()` for local replay lag.

Replication lag (MB): `SELECT application_name, pg_wal_lsn_diff(pg_current_wal_lsn(), replay_lsn)/1024/1024 AS lag_mb FROM pg_stat_replication;`

`wal_compression` trades CPU for smaller full-page images. Check supported codecs and how much of the traffic comes from those images.

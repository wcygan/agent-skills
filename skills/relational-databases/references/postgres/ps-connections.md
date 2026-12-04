---
title: PlanetScale Postgres Connections
description: Connection guide for PlanetScale Postgres
tags: planetscale, postgres, connections, ssl, troubleshooting
---

# PlanetScale Postgres Connections

Postgres docs: https://planetscale.com/docs/postgres/connecting

| Protocol | Standard Port | Pooled Port | SSL      |
| -------- | ------------- | ----------------------- | -------- |
| Postgres | 5432          | 6432 (PgBouncer)        | Required |

Credentials (roles) are branch-specific and cannot be recovered after creation.

## Connection String

```
postgresql://<user>:<password>@<host>.horizon.psdb.cloud:5432/<database>?sslmode=verify-full&sslrootcert=system&sslnegotiation=direct
```

Port **6432** provides pooling for compatible clients. Port **5432** provides a direct connection when a task needs stable session state, as some migrations do.

## Troubleshooting

| Error | Possible cause or response |
| -------------------------------- | --------------------------------------- |
| `password authentication failed` | Check role format: `<role>.<branch_id>` |
| `too many clients already`       | Check server headroom, leaks, and whether pooling fits |
| `SSL connection is required`     | Add `sslmode=verify-full&sslrootcert=system` |

The metrics page distinguishes direct and pooled connections. Check concurrency, server capacity, and session requirements before changing limits. Transaction pooling can expose session-level settings to later clients. See [pooling behavior](ps-connection-pooling.md).

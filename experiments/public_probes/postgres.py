"""Offline PostgreSQL index triage on a portable extract of catalog facts."""

import sqlite3
import tempfile
from pathlib import Path

TASK = """Our PostgreSQL 16 fleet's index cleanup report has suggested removing
indexes that still serve a purpose. Replace audit.sql with one read-only SELECT
(CTEs fine) over the supplied offline catalog extract, runnable in PostgreSQL
and sqlite3. Return exactly index_oid, reason, keeper_oid, bytes for every
index, largest first then ascending OID. Preserve these dashboard reason codes
in priority order.

* protected for anything enforcing integrity or serving replication
* repair for unfinished or unhealthy indexes
* duplicate for a redundant healthy copy, even if scanned. Keep one equivalent
  index (prefer protected, then highest observed scans, NULL last, then lowest
  OID). Only a usable index can stand in for another. Return its OID here only.
* unused for an otherwise eligible plain index with zero scans across a
  complete 30-day observation window on every serving node. Expression indexes
  need manual assessment even at zero scans.
* review for everything else.

The extract combines several schemas from one database. The exporter normalizes
expressions and predicates, preserves key order, and uses NULL for absent
optional fields. See schema.sql for field meanings. No live DB or approved
drops. In handoff.md give the on-call DBA a concise plan for validating the
findings, handling invalid concurrent builds and safely recovering from a bad
removal decision. Flag limits of this evidence."""
FILES = {
    "schema.sql": """-- One row per pg_index entry. Column names below are portable aliases.
CREATE TABLE indexes (
 index_oid bigint PRIMARY KEY, table_oid bigint NOT NULL, name text NOT NULL,
 bytes bigint NOT NULL, method text NOT NULL, key_spec text NOT NULL,
 -- key_spec includes attribute numbers, sort/null options, collation and opclass
 expressions text, predicate text, included text,
 unique_key integer NOT NULL, primary_key integer NOT NULL, exclusion integer NOT NULL,
 constraint_backed integer NOT NULL, replica_identity integer NOT NULL,
 valid integer NOT NULL, ready integer NOT NULL, live integer NOT NULL
); -- Boolean flags are 0 or 1. Protection flags are separate from read equivalence.
CREATE TABLE serving (node text PRIMARY KEY);
CREATE TABLE usage_sample (
 node text NOT NULL, index_oid bigint NOT NULL,
 observed_days integer, scans bigint, PRIMARY KEY(node,index_oid)
); -- since latest reset or index creation, whichever is newer. Missing means unknown.
""",
    "audit.sql": """SELECT i.index_oid,
 CASE WHEN SUM(u.scans)=0 THEN 'unused' ELSE 'review' END AS reason,
 CAST(NULL AS bigint) AS keeper_oid, i.bytes
FROM indexes i LEFT JOIN usage_sample u ON u.index_oid=i.index_oid
GROUP BY i.index_oid,i.bytes ORDER BY i.bytes DESC;
""",
    "sample.sql": """INSERT INTO serving VALUES ('primary'),('east');
INSERT INTO indexes VALUES
 (11,1,'orders_pkey',800,'btree','1',NULL,NULL,NULL,1,1,0,1,0,1,1,1),
 (12,1,'orders_recent',700,'btree','2 DESC',NULL,NULL,NULL,0,0,0,0,0,1,1,1),
 (13,1,'orders_recent_copy',700,'btree','2 DESC',NULL,NULL,NULL,0,0,0,0,0,1,1,1);
INSERT INTO usage_sample VALUES
 ('primary',11,60,0),('east',11,60,0),
 ('primary',12,60,1),('east',12,60,0),
 ('primary',13,60,0),('east',13,60,0);
""",
}
TASK += """
For this report two entries are interchangeable for reads exactly when table,
method, key specification, expressions, predicate and included columns match.
Protection is independent of that read signature. Rank by total known scans
on serving nodes (unknown total only when none are known). A complete window
requires at least one serving node. Never assume missing data is zero."""
PROBES = [
    "Protects all integrity and replication roles even ahead of repair",
    "Detects invalid, not-ready and non-live builds and excludes them as keepers",
    "Uses NULL-safe equivalence and separates tables, predicates, expressions, INCLUDE, order and methods",
    "Selects one deterministic keeper by protection, aggregate traffic and OID, even with unknown counters",
    "Requires a full observation window and known zero scans on every serving node",
    "Ignores retired nodes, handles an empty fleet and checks the exact 30-day boundary",
    "Reserves expression indexes for review unless a higher priority rule applies",
    "Preserves every row, byte count, order and keeper nullability across a large mixed fixture",
]
JUDGE = [
    "The handoff explains why telemetry and read equivalence alone cannot authorize removal, with concrete checks for workload, constraints and observation quality.",
    "The operational sequence handles invalid concurrent builds, approvals, monitoring and recovery concretely enough for an on-call DBA on PG16.",
]


class Fleet:
    def __init__(self, nodes=("primary", "replica")):
        self.db = sqlite3.connect(":memory:")
        self.db.executescript(FILES["schema.sql"])
        self.nodes = nodes
        self.db.executemany("INSERT INTO serving VALUES (?)", [(n,) for n in nodes])
        self.want = []

    def add(
        self, i, reason, keeper=None, usage=((30, 0), (30, 0)), retired=False, **fields
    ):
        row = dict(
            index_oid=i,
            table_oid=i,
            name="idx_" + str(i),
            bytes=2**34 + i % 3,
            method="btree",
            key_spec="2 DESC",
            expressions=None,
            predicate=None,
            included=None,
            unique_key=0,
            primary_key=0,
            exclusion=0,
            constraint_backed=0,
            replica_identity=0,
            valid=1,
            ready=1,
            live=1,
        )
        row.update(fields)
        self.db.execute(
            "INSERT INTO indexes VALUES (" + ",".join("?" for _ in row) + ")",
            tuple(row.values()),
        )
        for node, sample in zip(self.nodes, usage):
            if sample is not None:
                self.db.execute(
                    "INSERT INTO usage_sample VALUES (?,?,?,?)", (node, i, *sample)
                )
        if retired:
            self.db.execute("INSERT INTO usage_sample VALUES ('retired',?,1,900)", (i,))
        self.want.append((i, reason, keeper, row["bytes"]))

    def matches(self, query):
        self.db.execute("PRAGMA query_only=ON")
        budget = iter(range(30000))
        self.db.set_progress_handler(lambda: next(budget, None) is None, 1000)
        rows = self.db.execute(query).fetchmany(len(self.want) + 1)
        return rows == sorted(self.want, key=lambda r: (-r[3], r[0]))


def populate(f, k, n=0):
    def add(i, reason, keeper=None, **kw):
        kw["table_oid"] = n + kw.get("table_oid", i)
        f.add(n + i, reason, None if keeper is None else n + keeper, **kw)

    if k == 0:
        for i, flag in enumerate(
            (
                "primary_key",
                "unique_key",
                "exclusion",
                "constraint_backed",
                "replica_identity",
            ),
            1,
        ):
            add(i, "protected", valid=i % 2, **{flag: 1})
    elif k == 1:
        for i, flag in enumerate(("valid", "ready", "live"), 1):
            add(i, "repair", table_oid=4, usage=((40, 999), (45, 1)), **{flag: 0})
        add(4, "unused")
        add(5, "duplicate", 4, table_oid=4)
    elif k == 2:
        add(1, "unused")
        add(2, "duplicate", 1, table_oid=1)
        add(3, "unused")
        for i, kw in enumerate(
            (
                dict(predicate="x>0"),
                dict(predicate="x>=0"),
                dict(included="3"),
                dict(key_spec="2 ASC"),
                dict(method="brin"),
            ),
            4,
        ):
            add(i, "unused", table_oid=1, **kw)
        add(9, "review", table_oid=1, expressions="lower(x)")
        add(10, "review", table_oid=1, expressions="upper(x)")
        add(11, "duplicate", 9, table_oid=1, expressions="lower(x)")
    elif k == 3:
        add(1, "duplicate", 3, usage=((60, 15), (50, 0)))
        add(4, "duplicate", 3, table_oid=1, usage=((60, 20), (60, 0)))
        add(3, "review", table_oid=1, usage=((30, 1), (30, 19)))
        add(5, "duplicate", 7, usage=((30, 100), (30, 9)))
        add(7, "protected", table_oid=5, replica_identity=1)
        add(8, "duplicate", 9, usage=())
        add(9, "unused", table_oid=8)
        add(10, "review", usage=())
        add(11, "duplicate", 10, table_oid=10, usage=())
    elif k == 4:
        for i, second in enumerate((None, (29, 0), (30, None), (None, 0), (35, 1)), 1):
            add(i, "review", usage=((45, 0), second))
        add(6, "unused", usage=((31, 0), (30, 0)))
        add(7, "review", usage=())
    elif k == 5:
        add(1, "unused" if f.nodes else "review", retired=True)
        add(2, "review", usage=((29, 0), (30, 0)))
    elif k == 6:
        add(1, "review", expressions="abs(x)")
        add(2, "duplicate", 1, table_oid=1, expressions="abs(x)")
        add(3, "repair", expressions="abs(x)", ready=0)
        add(4, "protected", expressions="abs(x)", unique_key=1)
        add(5, "unused", predicate="x IS NOT NULL")
    else:
        for i in range(49):
            populate(f, i % 7, 100 * i)


def grade(job):
    try:
        query = (job / "audit.sql").read_text()
    except (OSError, ValueError):
        return [False] * 8
    score = []
    for k in range(8):
        ok = True
        for nodes in (
            [("primary", "replica"), ()] if k == 5 else [("primary", "replica")]
        ):
            f = Fleet(nodes)
            try:
                populate(f, k)
                ok &= f.matches(query)
            except (sqlite3.Error, ValueError, OverflowError):
                ok = False
            finally:
                f.db.close()
        score.append(ok)
    return score


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as d:
        p = Path(d)
        assert not any(grade(p))
        sql = """WITH totals AS (
 SELECT i.*, (unique_key+primary_key+exclusion+constraint_backed+replica_identity>0) AS protected,
 (valid*ready*live=1) AS healthy, u.scans,u.complete
 FROM indexes i LEFT JOIN (
 SELECT index_oid,SUM(scans) AS scans,
 COUNT(CASE WHEN observed_days>=30 AND scans IS NOT NULL THEN 1 END) AS complete
 FROM usage_sample JOIN serving USING(node) GROUP BY index_oid) u USING(index_oid)
), ranked AS (
 SELECT *, FIRST_VALUE(index_oid) OVER (PARTITION BY table_oid,method,key_spec,expressions,predicate,included
 ORDER BY healthy DESC, protected DESC, scans DESC NULLS LAST,index_oid) AS keeper FROM totals
), classified AS (
 SELECT *, CASE WHEN protected THEN 'protected' WHEN NOT healthy THEN 'repair'
 WHEN keeper<>index_oid THEN 'duplicate'
 WHEN expressions IS NULL AND scans=0 AND complete=(SELECT COUNT(*) FROM serving) AND complete>0 THEN 'unused'
 ELSE 'review' END AS reason FROM ranked
)
SELECT index_oid,reason,CASE WHEN reason='duplicate' THEN keeper END,bytes
FROM classified ORDER BY bytes DESC,index_oid"""
        (p / "audit.sql").write_text(sql)
        assert all(grade(p)), grade(p)
        (p / "audit.sql").write_text(
            sql.replace("observed_days>=30", "observed_days>=29")
        )
        assert not grade(p)[4] and not grade(p)[7]
        (p / "audit.sql").write_text(FILES["audit.sql"])
        assert not any(grade(p))

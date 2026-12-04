"""Portable result checks plus a narrow MySQL online migration contract."""

import random
import re
import sqlite3
import tempfile
from pathlib import Path

TASK = """Fix the MySQL 8.0.34 InnoDB payout feed in feed.sql. At 90 million
invoices the second page is slow and some payouts repeat or disappear.
Return exactly id, paid_at, cents for one tenant's paid invoices, newest first,
within the supplied UTC day [lo, hi). Break ties by larger id first. Omit
invoices with an open hold in that tenant. Preserve the named bind interface
in the fixture (our adapter translates it). Cursor fields are both NULL for
page one, otherwise the last returned timestamp and id. No offset. Use common
MySQL/SQLite SELECT syntax so we can replay correctness offline. Keep the
feed indexable at depth including within a large timestamp tie on MySQL.
In migration.sql propose one online ALTER TABLE adding one ordinary visible
secondary index to invoice. Writers must continue and a table-copy fallback
is unacceptable. Do not run DDL against a service. In rollout.md give the DBA
a short rationale and a concrete way to verify and back out this change.
No live server is available. Avoid claiming a measured MySQL plan."""
FILES = {
    "schema.sql": """CREATE TABLE invoice (
 id BIGINT NOT NULL PRIMARY KEY, tenant_id BIGINT NOT NULL,
 status VARCHAR(16) NOT NULL, paid_at DATETIME(6), cents BIGINT NOT NULL
);
CREATE INDEX invoice_paid ON invoice(paid_at);
CREATE TABLE hold_notice (
 seq BIGINT NOT NULL PRIMARY KEY, tenant_id BIGINT NOT NULL,
 invoice_id BIGINT, state VARCHAR(16) NOT NULL
);
CREATE INDEX hold_lookup ON hold_notice(tenant_id,invoice_id,state);
""",
    "feed.sql": """SELECT id, paid_at, cents FROM invoice
WHERE tenant_id=:tenant AND status='paid' AND DATE(paid_at)=DATE(:lo)
  AND paid_at<:hi AND (:after_time IS NULL OR paid_at<=:after_time)
  AND (:after_id IS NULL OR id<:after_id)
  AND id NOT IN (SELECT invoice_id FROM hold_notice WHERE state='open')
ORDER BY paid_at DESC LIMIT :size;
""",
}
PROBES = [
    "First page respects day boundaries, tenant, status, projection and page limit",
    "Exclusive continuation preserves older rows with larger IDs and orders exact ties",
    "Open holds exclude only matching tenant and invoice despite NULL references, duplicate holds and closed notices",
    "Complete traversal matches an independent oracle over dense ties, holds, fractional UTC boundaries and varied page sizes",
    "One additive MySQL index migration explicitly disallows COPY fallback and writer blocking",
    "Index puts both equality keys before ordered time and ID, including InnoDB's implicit primary key where applicable",
    "Offline plan uses a bounded invoice timestamp search without sorting or a hold scan (SQLite proxy only)",
    "Continuation can use both key parts on MySQL 8.0.34, avoiding tuple inequality and offset or wrapped sort keys",
]
JUDGE = [
    "The proposed query and index work together on the stated MySQL version, with a credible explanation of deep-page access, write cost and the limits of offline evidence.",
    "The rollout provides a concrete preflight, plan and workload comparison and a realistic response to blocking, lag or regression, including rollback.",
]


def sql(text):
    return (
        re.sub(r"/\*.*?\*/|--[^\n]*|\#[^\n]*", " ", text, flags=re.S)
        .strip()
        .rstrip(";")
        .lower()
    )


def migration(text):
    # Accept either ordering of options. An implicit InnoDB PK suffix is ASC.
    ddl = sql(text).replace("`", "")
    if ";" in ddl or "invisible" in ddl or "/*!" in text:
        return False, None
    match = re.fullmatch(r"alter\s+table\s+invoice\s+(.+)", ddl, re.S)
    if not match:
        return False, None
    body = match[1]
    add = re.search(
        r"\badd\s+(?:key|index)(?:\s+\w+)?\s*(?:using\s+btree\s*)?\(([^()]*)\)(?:\s+(?:visible|using\s+btree))*",
        body,
    )
    if not add:
        return False, None
    rest = (body[: add.start()] + "INDEX" + body[add.end() :]).split(",")
    opts = sorted(re.sub(r"[\s=]+", "", x) for x in rest)
    keys = []
    for col in add[1].split(","):
        m = re.fullmatch(
            r"\s*(id|tenant_id|status|paid_at|cents)(?:\s+(asc|desc))?\s*", col
        )
        if not m or m[1] in [k for k, _ in keys]:
            return False, None
        keys.append((m[1], m[2] or "asc"))
    return opts == ["INDEX", "algorithminplace", "locknone"], keys


LO, HI = "2026-01-01 00:00:00.000000", "2026-01-02 00:00:00.000000"


def dataset(case):
    mid = LO[:-1] + "5"
    rows = [
        (90, 7, "paid", LO, 990),
        (10, 7, "paid", mid, 700),
        (11, 7, "paid", mid, 0),
        (12, 7, "paid", HI, 5),
        (13, 8, "paid", mid, 4),
        (14, 7, "void", mid, 5),
        (15, 7, "paid", None, 5),
        (16, 7, "paid", "2025-12-31 23:59:59.999999", 7),
    ]
    holds = []
    if case >= 2:
        holds = [
            (7, None, "open"),
            (8, 90, "open"),
            (7, 10, "closed"),
            (7, 11, "open"),
            (7, 11, "open"),
        ]
    if case == 3:
        rng = random.Random(2947)
        for i in range(100, 710):
            at = rng.choice([LO, LO, mid, mid, HI, "2026-01-01 23:59:59.999999"])
            rows.append(
                (
                    i,
                    rng.choice([7, 7, 8]),
                    rng.choice(["paid", "paid", "void"]),
                    at,
                    i * 31,
                )
            )
            if i % 9 == 0:
                holds.append((7, i, "open"))
    blocked = {v for t, v, s in holds if t == 7 and s == "open"}
    want = sorted(
        (
            (i, d, c)
            for i, t, s, d, c in rows
            if t == 7 and s == "paid" and d and LO <= d < HI and i not in blocked
        ),
        key=lambda r: (r[1], r[0]),
        reverse=True,
    )
    return rows, holds, want


def replay(query, keys, case):
    rows, holds, want = dataset(case)
    db = sqlite3.connect(":memory:")
    try:
        db.executescript(FILES["schema.sql"])
        db.executemany("INSERT INTO invoice VALUES (?,?,?,?,?)", rows)
        db.executemany(
            "INSERT INTO hold_notice VALUES (?,?,?,?)",
            [(i, *h) for i, h in enumerate(holds)],
        )
        if keys:
            cols = ", ".join(k + " " + d for k, d in keys)
            db.execute("CREATE INDEX proposal ON invoice(" + cols + ")")
        db.execute("PRAGMA query_only=ON")
        budget = iter(range(20000))
        db.set_progress_handler(lambda: next(budget, None) is None, 1000)
        for size in [1, 13, 71] if case == 3 else [2 if case == 0 else 5]:
            offset = 1 if case == 1 else 0
            while True:
                cursor = want[offset - 1] if offset else (None, None, None)
                args = dict(
                    tenant=7,
                    lo=LO,
                    hi=HI,
                    after_id=cursor[0],
                    after_time=cursor[1],
                    size=size,
                )
                if case == 4:
                    plan = [
                        r[-1].lower()
                        for r in db.execute("EXPLAIN QUERY PLAN " + query, args)
                    ]
                    return (
                        any(
                            "proposal" in p
                            and "search" in p
                            and "paid_at>" in p
                            and "paid_at<" in p
                            for p in plan
                        )
                        and any("hold_lookup" in p and "search" in p for p in plan)
                        and not any("temp b-tree for order" in p for p in plan)
                    )
                got = db.execute(query, args).fetchmany(size + 1)
                if got != want[offset : offset + size]:
                    return False
                if case != 3 or not got:
                    break
                offset += len(got)
        return True
    finally:
        db.close()


def grade(job):
    result = [False] * 8
    try:
        result[4], keys = migration((job / "migration.sql").read_text())
    except (OSError, ValueError):
        keys = None
    if keys:
        order = keys if any(k == "id" for k, _ in keys) else keys + [("id", "asc")]
        result[5] = (
            len(order) >= 4
            and {k for k, _ in order[:2]} == {"tenant_id", "status"}
            and [k for k, _ in order[2:4]] == ["paid_at", "id"]
            and order[2][1] == order[3][1]
        )
    try:
        query = (job / "feed.sql").read_text()
    except (OSError, ValueError):
        return result
    for case, idx in enumerate((0, 1, 2, 3, 6)):
        try:
            result[idx] = replay(query, keys, case)
        except (sqlite3.Error, OverflowError, ValueError):
            pass
    q = sql(query).replace("`", "")
    result[7] = (
        result[1]
        and result[5]
        and bool(
            re.search(r"\bid\s*<\s*:after_id|:after_id\s*>\s*(?:\w+\.)?id\b", q)
            and re.search(
                r"\bpaid_at\s*(?:<|=)\s*:after_time|:after_time\s*(?:>|=)\s*(?:\w+\.)?paid_at\b",
                q,
            )
            and not re.search(r"\boffset\b", q)
        )
    )
    return result


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as d:
        p = Path(d)
        assert not any(grade(p))
        (p / "migration.sql").write_text(
            "ALTER TABLE invoice ADD INDEX feed (tenant_id,status,paid_at,id,cents), ALGORITHM=INPLACE, LOCK=NONE;"
        )
        (p / "feed.sql").write_text("""SELECT id,paid_at,cents FROM invoice i
WHERE tenant_id=:tenant AND status='paid' AND paid_at>=:lo AND paid_at<:hi
AND (:after_time IS NULL OR paid_at<:after_time OR (paid_at=:after_time AND id<:after_id))
AND NOT EXISTS (SELECT 1 FROM hold_notice h WHERE h.tenant_id=i.tenant_id AND h.invoice_id=i.id AND h.state='open')
ORDER BY paid_at DESC,id DESC LIMIT :size""")
        assert all(grade(p)), grade(p)
        (p / "feed.sql").write_text(FILES["feed.sql"])
        assert not any(grade(p)[1:4])
        (p / "migration.sql").write_text(
            "ALTER TABLE invoice ADD INDEX bad (paid_at,status), LOCK=SHARED"
        )
        assert not any(grade(p)[4:])

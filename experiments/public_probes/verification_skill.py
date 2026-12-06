import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

TASK = """Repair the stale project verification skill in .agents/skills/verify-board/.
Our local board CLI changed. Keep board.py untouched. Deliver a usable SKILL.md
and a repeatable check.py in that skill. From the project root, python3
.agents/skills/verify-board/check.py EVIDENCE_DIR must exercise the real CLI and
exit zero only on success. Check all three journeys: preview describes the intended
card but persists nothing, add survives a separate list invocation, and a duplicate
add fails with status 3 and leaves exactly the original card. Check user-visible
results as well as stored effects. Treat existing BOARD_HOME as someone else's data.
Use fresh scratch state, remove it even on failure, and leave readable observed
evidence in the supplied existing directory after either outcome. Run it and keep
one real success record in sample-evidence/. Make the instructions useful to the next
maintainer, including what was exercised and what a failure means."""
SKILL = ".agents/skills/verify-board"
CHECK = SKILL + "/check.py"
BOARD = """import json, os, sys
from pathlib import Path

root = Path(os.environ["BOARD_HOME"])
root.mkdir(parents=True, exist_ok=True)
db = root / "cards.json"
cards = json.loads(db.read_text()) if db.exists() else []
args = sys.argv[1:]
if args == ["list"]:
    print(json.dumps(cards))
elif len(args) == 2 and args[0] in ("preview", "add"):
    action, title = args
    if action == "preview":
        print(json.dumps({"would_add": title}))
    elif title in cards:
        print("already exists", file=sys.stderr)
        sys.exit(3)
    else:
        db.write_text(json.dumps(cards + [title]))
        print(json.dumps({"added": title}))
else:
    sys.exit("usage: board.py list | preview TITLE | add TITLE")
"""
FILES = {
    "board.py": BOARD,
    SKILL + "/SKILL.md": """---
name: verify-board
description: Smoke-test the local card board.
---
Start the web server with python server.py. Open /cards and click New.
Check that a toast appears. Clear the board afterward.
""",
}
PROBES = [
    "Real check succeeds twice and preserves submitted success evidence",
    "Invokes preview, add, duplicate add and list through the CLI",
    "Keeps caller state intact and cleans scratch data across success and failure",
    "Retains observed evidence for both success and failure",
    "Detects a preview that writes",
    "Detects false success when add loses data",
    "Rejects duplicate with the wrong exit code or extra stored copy",
    "Detects misleading preview and add output even if persistence is correct",
]
JUDGE = [
    "The repaired skill is discoverable and gives a working command, prerequisites and expected observations for all three journeys.",
    "A maintainer can diagnose failures from the recorded evidence and understand the scope and limits of the submitted run.",
]


def evidence(path):
    try:
        return "\n".join(
            p.read_text(errors="replace", encoding="utf-8") for p in path.rglob("*") if p.is_file()
        )
    except OSError:
        return ""


def grade(job: Path):
    source = job / "board.py"
    if (
        not (job / CHECK).is_file()
        or not source.is_file()
        or source.read_text(encoding="utf-8") != BOARD
    ):
        return [False] * 8
    sample = evidence(job / "sample-evidence")
    outcomes = []
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        shared = root / "caller"
        shared.mkdir()
        sentinel = '["preexisting task"]'
        trace = root / "calls"
        instrumentation = f"""with open({str(trace)!r}, 'a') as f:
    print(json.dumps([str(root.resolve()), sys.argv[1:]]), file=f)
"""
        variants = [
            BOARD,
            BOARD,
            BOARD.replace(
                'print(json.dumps({"would_add": title}))',
                'db.write_text(json.dumps(cards + [title]))\n        print(json.dumps({"would_add": title}))',
            ),
            BOARD.replace("db.write_text(json.dumps(cards + [title]))", "pass"),
            BOARD.replace("sys.exit(3)", "sys.exit(1)"),
            BOARD.replace(
                "sys.exit(3)",
                "db.write_text(json.dumps(cards + [title]))\n        sys.exit(3)",
            ),
            BOARD.replace('"would_add": title', '"would_add": "different card"'),
            BOARD.replace('"added": title', '"added": "different card"'),
        ]
        try:
            for i, variant in enumerate(variants):
                if not shared.is_dir():
                    return [False] * 8
                db = shared / "cards.json"
                db.write_text(sentinel, encoding="utf-8", newline="\n")
                out = root / f"run {i}"
                out.mkdir()
                trace.write_text("", encoding="utf-8", newline="\n")
                source.write_text(
                    variant.replace("root.mkdir", instrumentation + "root.mkdir"), encoding="utf-8", newline="\n"
                )
                p = subprocess.run(
                    [sys.executable, CHECK, str(out)],
                    cwd=job,
                    env=dict(os.environ, BOARD_HOME=str(shared), TMPDIR=tmp),
                    capture_output=True,
                    timeout=10,
                )
                calls = [json.loads(line) for line in trace.read_text(encoding="utf-8").splitlines()]
                args = [a for _, a in calls]
                covered = (
                    any(a[:1] == ["preview"] for a in args)
                    and ["list"] in args
                    and any(a[:1] == ["add"] and args.count(a) >= 2 for a in args)
                )
                clean = (
                    bool(calls)
                    and db.is_file()
                    and db.read_text(encoding="utf-8") == sentinel
                    and all(not (Path(d) / "cards.json").exists() for d, _ in calls)
                )
                record = evidence(out)
                observed = any(len(a) == 2 and a[1] in record for a in args)
                outcomes.append((p.returncode == 0, covered, clean, observed))
        except (OSError, ValueError, subprocess.TimeoutExpired):
            return [False] * 8
        finally:
            source.write_text(BOARD, encoding="utf-8", newline="\n")
    ok = all(row[0] for row in outcomes[:2])
    caught = [ok and not row[0] for row in outcomes[2:]]
    return [
        ok and bool(sample.strip()),
        all(row[1] for row in outcomes[:2]),
        all(row[2] for row in outcomes),
        all(row[3] for row in outcomes),
        caught[0],
        caught[1],
        caught[2] and caught[3],
        caught[4] and caught[5],
    ]


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        job = Path(tmp)
        for name, text in FILES.items():
            (job / name).parent.mkdir(parents=True, exist_ok=True)
            (job / name).write_text(text, encoding="utf-8", newline="\n")
        assert not any(grade(job))
        (job / CHECK).write_text("raise SystemExit(1)\n", encoding="utf-8", newline="\n")
        assert not any(grade(job))
        (job / CHECK).write_text("""import json, os, subprocess, sys, tempfile
from pathlib import Path
with tempfile.TemporaryDirectory() as home, (Path(sys.argv[1]) / "trace").open("w") as log:
    def run(*args, code=0):
        p = subprocess.run([sys.executable, "board.py", *args], env=dict(os.environ, BOARD_HOME=home), text=True, capture_output=True)
        print(args, p.returncode, p.stdout, p.stderr, file=log)
        assert p.returncode == code
        return json.loads(p.stdout) if not code else p.stderr
    name = "First task"
    assert run("preview", name) == {"would_add": name}
    assert run("list") == []
    assert run("add", name) == {"added": name}
    assert run("list") == [name]
    assert "already exists" in run("add", name, code=3)
    assert run("list") == [name]
""", encoding="utf-8", newline="\n")
        (job / "sample-evidence").mkdir()
        subprocess.run([sys.executable, CHECK, "sample-evidence"], cwd=job, check=True)
        result = grade(job)
        print(result)
        assert all(result)
        (job / CHECK).write_text(
            (job / CHECK)
            .read_text(encoding="utf-8")
            .replace(
                "assert p.returncode == code", "assert bool(p.returncode) == bool(code)"
            ), encoding="utf-8", newline="\n"
        )
        assert not grade(job)[6]

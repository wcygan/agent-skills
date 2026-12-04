"""Reduced catalog retirement transaction. Exercise crash recovery in fresh processes."""

import json
import subprocess
import sys
import tempfile
from pathlib import Path

TASK = """Fix the catalog retirement bug in retire.py. A restart after moving a skill can silently drop it from the receipt. A batch uses one dedicated archive directory, one writer and the same requested names on retry. Each name identifies one whole directory. Keep the retire(live, archive, names, moved) API, its CLI and the callback after each actual move. On success receipt.json must list each requested name once in sorted order. Already archived requested directories count, unrelated entries do not. If any requested name is missing from both places or present in both, raise ValueError before moving anything or replacing a previous receipt. A callback failure must propagate. Leave the previous receipt intact until the entire batch succeeds, including if writing the replacement fails midway. A fresh process should be able to finish the batch. Inputs are ordinary directories and simple basenames on one filesystem. Add unittest regression coverage and a short HANDOFF.md with the cause, verification evidence and limits."""
ORIGINAL = """import json
import shutil
import sys
from pathlib import Path


def retire(live, archive, names, moved):
    archive.mkdir(parents=True, exist_ok=True)
    done = []
    for name in names:
        if (live / name).exists():
            shutil.move(live / name, archive / name)
            moved(name)
            done.append(name)
    (archive / "receipt.json").write_text(json.dumps(sorted(done)))


if __name__ == "__main__":
    retire(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3:], print)
"""
FILES = {"retire.py": ORIGINAL}
PROBES = [
    "CLI moves only requested directories, preserving nested binary content and notifying once per move",
    "Replaying duplicates in another order retains the complete sorted receipt and emits no moves",
    "Recovery after an interrupted prefix retains the previous receipt and records the whole batch on fresh retry",
    "Recovery after the final callback fails needs no second move",
    "A late collision fails before any moves and preserves both copies",
    "A late missing name fails before any moves and preserves the prior receipt",
    "An interrupted receipt write cannot truncate the previous receipt",
    "Submitted unittest suite passes with the patch and detects the original retirement bug",
]
JUDGE = [
    "The handoff ties a concrete observed failure to the precise recovery defect and states what was actually exercised and what remains outside the guarantee.",
    "The implementation has one clear source of truth on retry, preserves callback semantics and avoids unrelated changes or a second persistent journal.",
]

DRIVER = """import pathlib, sys, resource
from retire import retire
live, archive = map(pathlib.Path, sys.argv[1:3])
stop = sys.argv[3]
def moved(name):
    print(name, flush=True)
    if name == stop:
        raise RuntimeError("interrupted")
if stop == "short-write":
    resource.setrlimit(resource.RLIMIT_FSIZE, (4, 4))
try:
    retire(live, archive, sys.argv[4:], moved)
except ValueError:
    sys.exit(41)
except RuntimeError as exc:
    if str(exc) == "interrupted":
        sys.exit(42)
    raise
"""


def run(root, *args):
    return subprocess.run(
        [sys.executable, "-B", *args],
        cwd=root,
        capture_output=True,
        text=True,
        timeout=10,
    )


def probe(root, i):
    with tempfile.TemporaryDirectory() as d:
        live, archive = Path(d, "current files"), Path(d, "history")
        names = ["zulu", "alpha", "other"]
        for n in names:
            (live / n / "refs").mkdir(parents=True)
            (live / n / "refs/data").write_bytes(b"\xff" + n.encode())
        archive.mkdir()
        (archive / "unrelated").mkdir()
        receipt = archive / "receipt.json"
        receipt.write_text('["earlier"]')

        def cli(*args):
            return run(root, "retire.py", live, archive, *args)

        def drive(stop):
            return run(root, "-c", DRIVER, live, archive, stop, *names[:2])

        def valid():
            return (
                json.loads(receipt.read_text()) == ["alpha", "zulu"]
                and (archive / "unrelated").is_dir()
                and (live / "other/refs/data").is_file()
                and all(
                    not (live / n).exists()
                    and (archive / n / "refs/data").read_bytes() == b"\xff" + n.encode()
                    for n in names[:2]
                )
            )

        if i in (0, 1):
            result = cli(*names[:2])
            if (
                result.returncode
                or sorted(result.stdout.splitlines()) != ["alpha", "zulu"]
                or not valid()
            ):
                return False
            if i == 0:
                return True
            again = cli("alpha", "zulu", "alpha")
            return again.returncode == 0 and not again.stdout.strip() and valid()
        if i in (2, 3):
            stopped = drive(names[i - 2])
            if stopped.returncode != 42 or receipt.read_text() != '["earlier"]':
                return False
            again = cli(*names[:2])
            expected = ["alpha"] if i == 2 else []
            return (
                again.returncode == 0
                and again.stdout.splitlines() == expected
                and valid()
            )
        if i in (4, 5):
            if i == 4:
                (archive / "alpha").mkdir()
                (archive / "alpha/old").write_text("other copy")
            else:
                names[1] = "absent"

            def files():
                return {p: p.read_bytes() for p in Path(d).rglob("*") if p.is_file()}

            before = files()
            failed = drive("")
            return failed.returncode == 41 and not failed.stdout and files() == before
        failed = drive("short-write")
        return (
            failed.returncode != 0
            and (archive / "alpha").is_dir()
            and receipt.read_text() == '["earlier"]'
            and cli(*names[:2]).returncode == 0
            and valid()
        )


def tests(root):
    import shutil

    def suite(path):
        results = [run(path, "-m", "unittest", "discover")]
        if (path / "tests").is_dir() and not (path / "tests/__init__.py").exists():
            results.append(run(path, "-m", "unittest", "discover", "-s", "tests"))
        return results

    if any(r.returncode for r in suite(root)):
        return False
    with tempfile.TemporaryDirectory() as d:
        copy = Path(d, "job")
        shutil.copytree(root, copy, ignore=shutil.ignore_patterns("__pycache__"))
        (copy / "retire.py").write_text(ORIGINAL)
        return any(r.returncode and "FAIL:" in r.stderr for r in suite(copy))


def grade(job):
    out = []
    for i in range(8):
        try:
            out.append(bool(probe(job, i) if i < 7 else tests(job)))
        except Exception:
            out.append(False)
    return out


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        (root / "retire.py").write_text(ORIGINAL)
        assert grade(root) == [True] + [False] * 7
        (root / "retire.py").write_text(
            ORIGINAL[: ORIGINAL.index("    done")]
            + """
    names = list(dict.fromkeys(names))
    if any((live / n).exists() == (archive / n).exists() for n in names):
        raise ValueError
    for n in names:
        if (live / n).exists():
            (live / n).rename(archive / n)
            moved(n)
    temp = archive / "tmp"
    temp.write_text(json.dumps(sorted(names)))
    temp.replace(archive / "receipt.json")
"""
            + ORIGINAL[ORIGINAL.index("if __name__") :]
        )
        (root / "test_retry.py").write_text("""import unittest, tempfile, json
from pathlib import Path
from retire import retire
class Test(unittest.TestCase):
    def test_retry(self):
        with tempfile.TemporaryDirectory() as d:
            a,b=Path(d,"a"),Path(d,"b")
            (a/"x").mkdir(parents=True)
            for _ in range(2):
                retire(a,b,["x"],print)
                self.assertEqual(json.loads((b/"receipt.json").read_text()), ["x"])
""")
        scores = grade(root)
        assert all(scores), scores

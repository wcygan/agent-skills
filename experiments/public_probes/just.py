import json
import os
import subprocess
import tempfile
from pathlib import Path

TASK = """Fix the justfile for our offline report exporter. Keep the Python worker unchanged. Set JOURNAL to an absolute scratch file when testing.
Bare just should show available commands without running jobs. Keep check NAME usable alone.
export NAME [ARGS...] must first check NAME, then render NAME with every extra argument
unchanged, including empty values, quotes, wildcards and flags. Always run the worker in
reports/, even when just is launched in a subdirectory. Propagate the worker's failing
status and never render after a failed check. Preserve caller environment configuration.
Make the public commands discoverable and leave the file formatted for just --fmt --check."""
FILES = {
    "justfile": """export name *args:
    cd reports
    python3 worker.py render {{name}} {{args}}

check name:
    cd reports && python3 worker.py check {{name}}
""",
    "reports/worker.py": """import json, os, sys
from pathlib import Path

step, name, *args = sys.argv[1:]
if not Path("layout.txt").is_file():
    sys.exit(11)
with Path(os.environ["JOURNAL"]).open("a") as log:
    print(json.dumps([step, name, args, os.environ.get("REPORT_COLOR")]), file=log)
if name == "bad input" and step == "check":
    sys.exit(7)
if name == "no output" and step == "render":
    sys.exit(9)
""",
    "reports/layout.txt": "report v1\n",
}
PROBES = [
    "Bare just lists both commands and does no work",
    "Standalone check forwards the name",
    "Export checks then renders exactly once",
    "Nested invocation finds the worker",
    "Spaces, apostrophes and Unicode survive",
    "Empty, quoted, wildcard and option arguments survive",
    "Check failure propagates and prevents rendering",
    "Render failure propagates",
]
JUDGE = [
    "Command help explains each public operation and its inputs without reading the worker.",
    "The wrapper is formatted and keeps a single maintainable validation path for both commands.",
]


def grade(job: Path):
    def run(args, expected, code=0, nested=False):
        log = job / "calls.jsonl"
        log.unlink(missing_ok=True)
        env = dict(os.environ, JOURNAL=str(log), REPORT_COLOR="forest green")
        try:
            p = subprocess.run(
                ["just", *args],
                cwd=job / "reports" if nested else job,
                env=env,
                capture_output=True,
                text=True,
                timeout=8,
            )
            calls = (
                [json.loads(x) for x in log.read_text().splitlines()]
                if log.exists()
                else []
            )
            help_ok = bool(args) or all(
                word in p.stdout for word in ("check", "export")
            )
            return (
                p.returncode == code
                and calls == [x + ["forest green"] for x in expected]
                and help_ok
            )
        except (OSError, ValueError, subprocess.TimeoutExpired):
            return False

    def export(name, *args, nested=False, code=0):
        calls = [["check", name, []]]
        if code != 7:
            calls.append(["render", name, list(args)])
        return run(["export", name, *args], calls, code, nested)

    worker = job / "reports/worker.py"
    if (
        not worker.is_file()
        or worker.read_bytes() != FILES["reports/worker.py"].encode()
    ):
        return [False] * 8
    return [
        run([], []),
        run(["check", "May report"], [["check", "May report", []]]),
        export("daily"),
        export("daily", "raw", nested=True),
        export("Zoë's late edition"),
        export("weekly", "", "*.txt", "--label", 'a "quoted" value', "O'Brien"),
        export("bad input", code=7),
        export("no output", code=9),
    ]


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        job = Path(tmp)
        for name, content in FILES.items():
            (job / name).parent.mkdir(parents=True, exist_ok=True)
            (job / name).write_text(content)
        assert sum(grade(job)) < 4
        (job / "justfile").write_text("""set positional-arguments

default:
    @just --list

# Validate a report name.
check name:
    @cd reports && python3 worker.py check "$@"

# Validate then render a named report with optional arguments.
export name *args: (check name)
    @cd reports && python3 worker.py render "$@"
""")
        result = grade(job)
        print(result)
        assert all(result)

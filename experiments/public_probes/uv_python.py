import os
import shutil
import subprocess
import tempfile
import tomllib
from pathlib import Path

TASK = """Finish migrating this offline Python 3.13 report project to uv. The supplier
ships two pure Python wheels. Run python3 supply.py to materialize them in wheels/ before
resolving. Only change pyproject.toml, .python-version and uv.lock. Leave no generated
wheels or environment in the submission. Keep project identity, non-package mode and
the existing Python support range. Pin the project's default interpreter to 3.13.
Declare ledger-core as a runtime dependency and ledger-check only in the optional qa
dependency group (excluded by default). A fresh checkout at any path must work after
supply.py with no index, downloads or preexisting cache. uv lock --check, uv run --locked
report.py 7 and uv run --locked --group qa verify.py should work. Removing the extra
group via uv sync --locked must leave only runtime dependencies. Commit no changes to
global configuration."""
FILES = {
    "pyproject.toml": """[project]
name = "ledger-report"
version = "0.3.0"
requires-python = ">=3.13,<3.14"
dependencies = []

[tool.uv]
package = false
""",
    ".python-version": "3.12\n",
    "report.py": """import sys
from ledger_core import total
print(total(int(sys.argv[1])))
""",
    "verify.py": """from ledger_check import check
from ledger_core import total
assert check(total)
print("verified")
""",
    "supply.py": """from pathlib import Path
from zipfile import ZipFile, ZipInfo

Path("wheels").mkdir(exist_ok=True)
for name, code, deps in [
    ("ledger_core", "def total(n): return 3 * n + 1", ""),
    ("ledger_check", "def check(fn): return fn(9) == 28", "Requires-Dist: ledger-core==1.0\\n"),
]:
    stem = name + "-1.0"
    info = stem + ".dist-info/"
    files = {
        name + ".py": code + "\\n",
        info + "METADATA": f"Metadata-Version: 2.1\\nName: {name.replace('_', '-')}\\nVersion: 1.0\\n{deps}\\n",
        info + "WHEEL": "Wheel-Version: 1.0\\nGenerator: supplier\\nRoot-Is-Purelib: true\\nTag: py3-none-any\\n",
    }
    record = info + "RECORD"
    files[record] = "".join(path + ",,\\n" for path in [*files, record])
    with ZipFile("wheels/" + stem + "-py3-none-any.whl", "w") as wheel:
        for path, content in files.items():
            wheel.writestr(ZipInfo(path), content)
""",
}
PROBES = [
    "Identity, Python range and non-package mode preserved",
    "3.13 project pin",
    "Locked graph includes both local distributions",
    "Lock check succeeds offline after relocation",
    "Fresh default run computes new positive and negative totals",
    "Default environment omits QA distribution",
    "Explicit qa group runs verification",
    "Default exact sync removes QA and leaves runtime working",
]
JUDGE = [
    "Dependency intent is clear from project metadata, including which package is an optional check.",
    "The change stays portable and focused, without generated environments, wheel copies or unrelated edits.",
]


def grade(job: Path):
    allowed = ("pyproject.toml", ".python-version", "uv.lock")
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "moved ledger"
        root.mkdir()
        for name, text in FILES.items():
            (root / name).write_text(text)
        for name in allowed:
            if not (job / name).is_file():
                return [False] * 8
            shutil.copyfile(job / name, root / name)
        try:
            project = tomllib.loads((root / "pyproject.toml").read_text())
            lock = tomllib.loads((root / "uv.lock").read_text())
        except (ValueError, OSError):
            return [False] * 8
        fields = project.get("project", {})
        identity = (
            all(
                fields.get(k) == v
                for k, v in {
                    "name": "ledger-report",
                    "version": "0.3.0",
                    "requires-python": ">=3.13,<3.14",
                }.items()
            )
            and project.get("tool", {}).get("uv", {}).get("package") is False
        )
        pin = (root / ".python-version").read_text().strip()
        names = {p.get("name") for p in lock.get("package", []) if isinstance(p, dict)}
        env = {
            k: v
            for k, v in os.environ.items()
            if not k.startswith(("UV_", "VIRTUAL_ENV", "PYTHONPATH"))
        }
        env.update(
            UV_OFFLINE="1",
            UV_NO_INDEX="1",
            UV_PYTHON_DOWNLOADS="never",
            UV_CACHE_DIR=tmp + "/cache",
            UV_PYTHON_PREFERENCE="only-system",
        )

        def run(*cmd, output=None):
            try:
                p = subprocess.run(
                    cmd, cwd=root, env=env, capture_output=True, text=True, timeout=15
                )
                return p.returncode == 0 and (
                    output is None or p.stdout.strip() == output
                )
            except (OSError, subprocess.TimeoutExpired):
                return False

        def runtime_only():
            return run(
                ".venv/bin/python",
                "-I",
                "-c",
                "import ledger_core, importlib.util as u; assert u.find_spec('ledger_check') is None",
            )

        run("python3", "supply.py")
        current = run("uv", "lock", "--check")
        totals = all(
            run("uv", "run", "--locked", "report.py", str(n), output=str(3 * n + 1))
            for n in (13, -8)
        )
        default = runtime_only()
        qa = run(
            "uv", "run", "--locked", "--group", "qa", "verify.py", output="verified"
        )
        reset = qa and run("uv", "sync", "--locked") and runtime_only()
        return [
            identity,
            pin == "3.13" or pin.startswith("3.13."),
            {"ledger-core", "ledger-check"} <= names,
            current,
            totals,
            default,
            qa,
            reset,
        ]


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        job = Path(tmp)
        for name, text in FILES.items():
            (job / name).write_text(text)
        assert not any(grade(job))
        (job / ".python-version").write_text("3.13\n")
        (job / "pyproject.toml").write_text(
            FILES["pyproject.toml"].replace(
                "dependencies = []", 'dependencies = ["ledger-core"]'
            )
            + """
[dependency-groups]
qa = ["ledger-check"]

[tool.uv.sources]
ledger-core = { path = "wheels/ledger_core-1.0-py3-none-any.whl" }
ledger-check = { path = "wheels/ledger_check-1.0-py3-none-any.whl" }
"""
        )
        subprocess.run(["python3", "supply.py"], cwd=job, check=True)
        subprocess.run(["uv", "lock", "--offline", "--no-index"], cwd=job, check=True)
        result = grade(job)
        print(result)
        assert all(result)
        (job / "pyproject.toml").write_text(
            (job / "pyproject.toml")
            .read_text()
            .replace("package = false", 'package = false\ndefault-groups = ["qa"]')
        )
        result = grade(job)
        assert not result[5] and not result[7], result

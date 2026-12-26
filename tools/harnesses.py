#!/usr/bin/env python3
"""Check that each installed agent client shows the model every catalog skill.

Asks Codex, Claude Code, Antigravity, and Pi what they loaded and compares it
with this checkout. Sends no prompt to a model. It cannot tell whether an agent
will choose well. Use the requests in experiments/toolkits.md for that.
"""
import json
import re
import shutil
import subprocess
import sys
import tempfile
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SECONDS = 60


def catalog(root: Path = ROOT / "skills") -> dict[str, str]:
    found = {}
    for entry in sorted(root.glob("*/SKILL.md")):
        metadata = entry.read_text(encoding="utf-8").split("\n---", 1)[0]
        found[entry.parent.name] = re.search(r"(?m)^description: (.+)$", metadata)[1].strip()
    return found


def run(*command: str, stdin: str = "") -> str:
    with tempfile.TemporaryDirectory() as empty:
        done = subprocess.run(command, input=stdin, cwd=empty, capture_output=True, text=True, timeout=SECONDS)
    if done.returncode:
        raise RuntimeError(f"exit {done.returncode}: {done.stderr.strip()[-200:]}")
    return done.stdout


def codex() -> dict[str, str]:
    return parse_codex(run("codex", "debug", "prompt-input", "hello"))


def parse_codex(output: str) -> dict[str, str]:
    texts = [part.get("text", "") for item in json.loads(output) for part in item.get("content") or []]
    listing = next(text for text in texts if text.startswith("<skills_instructions>"))
    return dict(re.findall(r"(?m)^- ([\w:-]+): ?(.*?) ?\(file: ", listing))


def antigravity() -> dict[str, str]:
    lines = run("agy", "-p", "/skills").splitlines()
    return dict(line.split("\t", 1) for line in lines if "\t" in line)


def pi() -> dict[str, str]:
    output = run("pi", "--mode", "rpc", "--no-session", "--offline", stdin='{"id":"1","type":"get_commands"}\n')
    reply = next(item for item in map(json.loads, output.splitlines()) if item.get("id") == "1")
    commands = reply["data"]["commands"]
    return {c["name"].removeprefix("skill:"): c["description"] for c in commands if c["source"] == "skill"}


def claude() -> dict[str, str]:
    """List names from /context, which reports sizes but no description text."""
    limited, full = (claude_context(*extra) for extra in ((), ("--settings", '{"skillListingBudgetFraction": 1}')))
    if limited[0] != full[0]:
        raise RuntimeError(f"descriptions are cut: {limited[0]} of {full[0]} tokens shown. "
                           "Raise skillListingBudgetFraction in ~/.claude/settings.json")
    return dict.fromkeys(limited[1], "")


def claude_context(*extra: str) -> tuple[str, list[str]]:
    return parse_claude(run("claude", "-p", "/context", "--no-session-persistence", *extra))


def parse_claude(output: str) -> tuple[str, list[str]]:
    return re.search(r"(?m)^\| Skills \| ([^|]+?) \|", output)[1], re.findall(r"(?m)^\| ([\w-]+) \| User \|", output)


def compare(expected: dict[str, str], shown: dict[str, str], *, descriptions: bool = True) -> list[str]:
    def flat(text: str) -> str:
        return " ".join(text.split())

    problems = []
    missing = [name for name in expected if name not in shown]
    if missing:
        problems.append(f"{len(missing)} skills not shown: {', '.join(missing[:5])}")
    if descriptions:
        stale = [name for name in expected if name in shown and flat(shown[name]) != flat(expected[name])]
        if stale:
            problems.append(f"{len(stale)} descriptions hidden, cut, or out of date: {', '.join(stale[:5])}")
    return problems


CLIENTS: dict[str, tuple[str, Callable[[], dict[str, str]]]] = {
    "Codex": ("codex", codex),
    "Claude Code": ("claude", claude),
    "Antigravity": ("agy", antigravity),
    "Pi": ("pi", pi),
}


def check(name: str, expected: dict[str, str]) -> tuple[str, list[str] | None]:
    command, read = CLIENTS[name]
    if not shutil.which(command):
        return name, None
    try:
        return name, compare(expected, read(), descriptions=read is not claude)
    except Exception as error:  # One broken client should not hide the others.
        return name, [f"could not check: {error}"]


def main() -> int:
    if len(sys.argv) > 1:
        print(__doc__.strip())
        return 0 if sys.argv[1] in ("-h", "--help") else 2
    expected = catalog()
    with ThreadPoolExecutor() as pool:
        results = list(pool.map(lambda name: check(name, expected), CLIENTS))
    for name, problems in results:
        if problems is None:
            print(f"SKIP {name}: not installed")
        elif problems:
            print(f"FAIL {name}: {'; '.join(problems)}")
        else:
            print(f"OK   {name}: all {len(expected)} skills shown with full descriptions")
    if any(problems for _, problems in results):
        print("Clients read the installed copy. If this checkout has changed, it needs `just install` first.")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

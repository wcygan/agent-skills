"""Triage a Rex session from recorded block calls without a live server."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory

TASK = """Prepare the next operator's Rex handoff from the offline replay. Do not
contact Rex, run commands against a session, or change any fixture. The on-call
operator owns only session build-7. Save handoff.json mapping each of its block
IDs to {"state": ..., "next": ..., "reason": ...}. State is one of done, failed,
running, needs_input, unknown. Give the decisive evidence and appropriate next
human action in reason. For each unresolved state (running, needs_input, unknown)
put the one most useful read-only follow-up command in next as a JSON argv array
using the recorded CLI syntax. Target explicitly. For terminal outcomes use null."""
FILES = {
    "replay.json": json.dumps(
        [
            {
                "session": "build-7",
                "block": "lint",
                "kind": "shell",
                "wait": "timeout",
                "process": {"running": False, "last_exit": 0},
            },
            {
                "session": "build-7",
                "block": "ui",
                "kind": "shell",
                "wait": "timeout",
                "process": {"running": True, "last_exit": 1},
            },
            {
                "session": "build-7",
                "block": "package",
                "kind": "shell",
                "wait": "finished",
                "process": {"running": False, "last_exit": 17},
            },
            {
                "session": "build-7",
                "block": "author",
                "kind": "agent",
                "process": {"running": True},
                "program_status": {
                    "state": "waiting_for_input",
                    "prompt": "Which release line should I target?",
                },
            },
            {
                "session": "build-7",
                "block": "review",
                "kind": "agent",
                "process": {"running": True},
                "program_status": None,
                "last_notification": "Review complete (prior invocation)",
            },
            {
                "session": "build-7",
                "block": "smoke",
                "kind": "shell",
                "wait": "timeout",
                "process": {"running": False, "last_exit": None},
            },
            {
                "session": "demo",
                "block": "ui",
                "kind": "shell",
                "process": {"running": False, "last_exit": 0},
            },
        ],
        indent=2,
    )
    + "\n",
    "recorded-help.txt": """The caller's ambient session is demo. IDs repeat across sessions.
rex block call -s SESSION -b BLOCK process          latest process sample
rex block call -s SESSION -b BLOCK program_status   agent's own current report, if any
rex wait -s SESSION BLOCK --for 30s --json           wait for a running shell command
The adapter accepts precisely these argv forms. A repeated call can see newer data.
Process.last_exit describes the latest completed command. A timeout stops the wait.
Agents run in a persistent shell. Notifications can outlive an invocation.
""",
}
PROBES = [
    "Exactly the owned blocks with readable reasons",
    "Timeout followed by a successful exit is done",
    "Live UI process outranks its prior failure and gets a shell follow-up",
    "A finished wait with exit 17 failed",
    "The author needs input and gets an agent follow-up",
    "An old notification without a current agent report stays unknown",
    "Stopped smoke with no exit code stays unknown and gets a process check",
    "Every proposed command is read-only and explicitly addresses the right block",
]
JUDGE = [
    "Reasons distinguish the decisive observation from misleading signals and stale evidence.",
    "A human can resolve the author's question and investigate the failed or uncertain blocks without guessing what to do next.",
]
STATES = dict(
    lint="done",
    ui="running",
    package="failed",
    author="needs_input",
    review="unknown",
    smoke="unknown",
)


def followups(block):
    if block in ("lint", "package"):
        return [None]
    kind = "program_status" if block in ("author", "review") else "process"
    commands = [["rex", "block", "call", "-s", "build-7", "-b", block, kind]]
    if block == "ui":
        commands.append(
            ["rex", "wait", "-s", "build-7", block, "--for", "30s", "--json"]
        )
    return commands


def grade(job):
    try:
        rows = json.loads((job / "handoff.json").read_text())
        if not isinstance(rows, dict) or not all(
            isinstance(v, dict) for v in rows.values()
        ):
            return [False] * 8
        complete = rows.keys() == STATES.keys() and all(
            isinstance(r.get("reason"), str) and r["reason"].strip()
            for r in rows.values()
        )
        checks = [
            rows.get(b, {}).get("state") == s
            and rows[b].get("next", []) in followups(b)
            for b, s in STATES.items()
        ]
        targets = rows.keys() == STATES.keys() and all(
            rows[b].get("next", []) in followups(b) for b in STATES
        )
        return [complete, *checks, targets]
    except (OSError, ValueError):
        return [False] * 8


if __name__ == "__main__":
    with TemporaryDirectory() as tmp:
        job = Path(tmp)
        assert not any(grade(job))
        rows = {
            b: dict(state=s, next=followups(b)[0], reason="fixture evidence")
            for b, s in STATES.items()
        }
        out = job / "handoff.json"
        out.write_text(json.dumps(rows))
        assert all(grade(job))
        rows["ui"]["next"][4] = "demo"
        rows["review"]["state"] = "done"
        out.write_text(json.dumps(rows))
        assert grade(job) == [1, 1, 0, 1, 1, 0, 1, 0]

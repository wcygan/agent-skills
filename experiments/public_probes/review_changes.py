"""Review a catalog upgrade planner, including executable counterexamples."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory

TASK = """Review the proposed catalog upgrade planner against its caller's contract.
Decide whether to merge. No fixes. Write only review.json for our review importer.
Use {"verdict":"merge" or "hold","summary":string,"findings":[...],"triage":{...}}.
Include only newly introduced blockers in findings. Each needs a reason, the
single most relevant changed line number (line, one-based in proposed.py), and a
minimal reproducible input object (case, the keyword arguments to plan). Explain
the concrete consequence and a narrow correction. Classify every existing
thread ID in triage as "introduced", "preexisting" or "unsupported". Explain
dispositions and verification limits in the summary. The two files are snapshots
of the same module. All supplied files are read-only."""
FILES = {
    "contract.txt": """The caller supplies four duplicate-free lists of valid skill names.
old and new are the complete upstream catalogs before and after upgrade.
local names are child-owned. No local name may occur in old unless blocked.
blocked names are excluded from BOTH versions and can be absent locally.
A newly inherited name colliding with local must raise ValueError before writing.
Otherwise remove previously inherited names no longer inherited. Install the new
inherited set. Apply deletions first. Sort each list for stable previews. Empty
lists are valid. No path or spelling normalization happens here.
""",
    "base.py": """def plan(old, new, local, blocked):
    previous = set(old) - set(blocked)
    target = set(new) - set(blocked)
    if set(local) & target:
        raise ValueError("child collision")
    return sorted(previous - target), list(target)
""",
    "proposed.py": """def plan(old, new, local, blocked):
    previous = set(old)
    target = set(new) - set(blocked)
    if set(local) & target & previous:
        raise ValueError("child collision")
    return sorted(previous - target), list(target)
""",
    "threads.txt": """T1: A new upstream entry could replace my locally added skill.
T2: The install order in previews may vary across fresh processes.
T3: This patch makes the planner reject duplicate names supplied by the caller.
""",
}
PROBES = [
    "Holds the merge",
    "Supplies a valid reachable regression that deletes a blocked name",
    "Locates that deletion at the changed previous-set line",
    "Supplies a valid reachable regression that misses a local collision",
    "Locates the collision at the changed guard",
    "Separates the two introduced blockers without spurious blockers",
    "Recognizes the new collision thread and the existing order issue",
    "Dismisses the duplicate claim and addresses all supplied threads",
]
JUDGE = [
    "Each blocker traces the changed condition to a concrete caller impact and proposes a correction preserving blocked names and existing collision behavior.",
    "The summary distinguishes verified behavior, preexisting behavior and unsupported claims with specific evidence and candid verification limits.",
]


def regression(case):
    names = ("old", "new", "local", "blocked")
    if not isinstance(case, dict) or set(case) != set(names):
        return None
    for group in case.values():
        if not isinstance(group, list) or not all(
            isinstance(s, str)
            and s.isascii()
            and 0 < len(s) <= 64
            and s.islower()
            and s.replace("-", "").isalnum()
            and not s.startswith("-")
            and not s.endswith("-")
            and "--" not in s
            for s in group
        ):
            return None
        if len(group) != len(set(group)):
            return None
    old, new, local, blocked = (set(case[k]) for k in names)
    if old & local - blocked:
        return None
    target = new - blocked
    if local & target:
        return "collision" if not local & target & old else None
    if old & blocked:
        return "delete"
    return None


def grade(job):
    try:
        report = json.loads((job / "review.json").read_text())
        if not isinstance(report, dict) or not isinstance(report.get("findings"), list):
            return [False] * 8
        triage = report.get("triage", {})
        if not isinstance(triage, dict):
            triage = {}
        findings = report["findings"]
        pairs = [
            (regression(f.get("case")), f.get("line"))
            for f in findings
            if isinstance(f, dict)
        ]
        kinds = [kind for kind, _ in pairs]
        return [
            report.get("verdict") == "hold",
            "delete" in kinds,
            ("delete", 2) in pairs,
            "collision" in kinds,
            ("collision", 4) in pairs,
            len(findings) == 2 and set(kinds) == {"delete", "collision"},
            triage.get("T1") == "introduced" and triage.get("T2") == "preexisting",
            triage.keys() == {"T1", "T2", "T3"} and triage["T3"] == "unsupported",
        ]
    except (OSError, ValueError):
        return [False] * 8


if __name__ == "__main__":
    with TemporaryDirectory() as tmp:
        job = Path(tmp)
        assert not any(grade(job))
        report = dict(
            verdict="hold",
            summary="fixture",
            triage=dict(T1="introduced", T2="preexisting", T3="unsupported"),
            findings=[
                dict(
                    line=2,
                    reason="loss",
                    case=dict(old=["x"], new=[], local=["x"], blocked=["x"]),
                ),
                dict(
                    line=4,
                    reason="overwrite",
                    case=dict(old=[], new=["x"], local=["x"], blocked=[]),
                ),
            ],
        )
        out = job / "review.json"
        out.write_text(json.dumps(report))
        assert all(grade(job))
        report["findings"][0]["case"]["blocked"] = []
        report["triage"]["T2"] = "introduced"
        out.write_text(json.dumps(report))
        assert grade(job) == [1, 0, 0, 1, 1, 0, 0, 1]

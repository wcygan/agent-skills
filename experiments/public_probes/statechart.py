"""Replay a retry race and compare the full checked transition relation to the service."""

import os
import re
import subprocess
import tempfile
from pathlib import Path

TASK = """An export occasionally publishes an obsolete worker's result. Model the attached
service in Retry.tla and show whether the proposed fence fixes it. Use variables
phase (the exact service strings), issued and published (integers), constants
Max and Fenced. Preserve all possible callbacks, including delayed ones. Expose
Init and Next, invariant Fresh (every published result belongs to the latest
attempt), and TypeOK. Check both invariants and deadlock freedom, treating
legitimate completion as terminal. Supply incident.cfg and fixed.cfg for Max=2,
respectively without and with the fence. The configs must also work at Max=3.
Use the supplied skills/statechart/scripts/statechart.ts with Node and the configured
EVERYSTATE. Include a reader-friendly view.mjs distinguishing stale and fresh
outcomes, plus the generated report.md and chart.mmd under incident/ and fixed/
using that view. Omit raw logs. In handoff.md explain the evidence for a release
decision, replay the failure against the service and state the limits of the check."""
FILES = {
    "service.mjs": """// A callback may arrive for any issued attempt, even after timeout.
// The scheduler invokes each enabled event nondeterministically. Done is final.
export const initial = {phase:'queued', issued:0, published:0};
export function* successors(s, max, fenced) {
  if (s.phase === 'done') return;
  if (s.phase === 'queued')
    yield ['start', {...s, phase:'running', issued:s.issued+1}];
  if (s.phase === 'running' && s.issued < max)
    yield ['timeout', {...s, phase:'queued'}];
  for (let i=1; i<=s.issued; ++i)
    if (!fenced || (s.phase === 'running' && i === s.issued))
      yield ['publish '+i, {...s, phase:'done', published:i}];
}
"""
}
PROBES = [
    "Incident check finds Fresh violation while TypeOK holds",
    "Fixed check proves both named invariants on the finite model",
    "Both runs check deadlocks without a spurious terminal deadlock",
    "Incident transition graph exactly matches the executable service at two attempts",
    "Fixed graph preserves all valid starts, retries and completions at two attempts",
    "Both full transition graphs and verdicts still match at three attempts",
    "Submitted incident report and chart reproduce with a marked shortest failure",
    "Submitted fixed report and chart reproduce with the view and passing checks",
]
JUDGE = [
    "The handoff maps a concrete failing sequence to service events, explains the fence and makes a defensible bounded release recommendation without claiming general liveness.",
    "The reader-facing diagrams make the queued retry window, competing callbacks and safe versus obsolete outcomes intelligible without decoding raw tuples.",
]


def cli():
    return Path(
        os.environ.get(
            "STATECHART_CLI",
            Path(__file__).resolve().parents[2]
            / "skills/statechart/scripts/statechart.ts",
        )
    )


def run(job, name, out, view, cfg=None):
    return subprocess.run(
        [
            "node",
            str(cli()),
            "Retry.tla",
            "--config",
            str(cfg or name + ".cfg"),
            "--view",
            str(view),
            "--out",
            str(out),
        ],
        cwd=job,
        capture_output=True,
        timeout=35,
        env={**os.environ, "EVERYSTATE": os.environ.get("EVERYSTATE", "everystate")},
    ).returncode


def reference(folder, limit, fenced):
    # Execute the untouched reference, independent of the submitted service file.
    (folder / "service.mjs").write_text(FILES["service.mjs"])
    js = """import {initial, successors} from './service.mjs';
const key = s => s.phase+'X'+s.issued+'X'+s.published;
const todo = [initial], seen = new Set(), edges = [];
while (todo.length) {
  const s = todo.pop();
  if (seen.has(key(s))) continue;
  seen.add(key(s));
  for (const [,t] of successors(s,Number(process.argv[1]),process.argv[2]==='true')) {
    edges.push(key(s)+' '+key(t)); todo.push(t);
  }
}
console.log(edges.join('\\n'));"""
    return set(
        subprocess.check_output(
            ["node", "--input-type=module", "-e", js, str(limit), str(fenced).lower()],
            cwd=folder,
            text=True,
            timeout=5,
        ).splitlines()
    )


def edges(chart):
    labels = dict(re.findall(r"^\s*(s\d+): (\w+)\s*$", chart, re.M))
    start = re.search(r"\[\*\] --> (s\d+)", chart)
    if not start or labels.get(start[1]) != "queuedX0X0":
        return set()
    return {
        labels[a] + " " + labels[b]
        for a, b in re.findall(r"(s\d+) --> (s\d+)", chart)
        if a != b
    }


def holds(report, rule):
    section = report.partition("## Rules that hold\n")[2].split("\n##")[0]
    return rule in re.findall(r"\w+", section)


def grade(job):
    score = [False] * 8
    if not all((job / p).is_file() for p in ("Retry.tla", "incident.cfg", "fixed.cfg")):
        return score
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        oracle = root / "oracle.mjs"
        oracle.write_text("export const state=s=>s.phase+'X'+s.issued+'X'+s.published;")
        large = []
        for i, name in enumerate(("incident", "fixed")):
            for limit in (2, 3):
                ok = False
                try:
                    cfg = root / f"{name}{limit}.cfg"
                    data = (job / (name + ".cfg")).read_text()
                    if limit == 3:
                        data = re.sub(r"(\bMax\s*=\s*)2\b", r"\g<1>3", data)
                    cfg.write_text(data)
                    dest = root / f"{name}{limit}"
                    status = run(job, name, dest, oracle, cfg)
                    report = (dest / "report.md").read_text()
                    chart = (dest / "chart.mmd").read_text()
                    verdict = (
                        status == 1 - i
                        and holds(report, "TypeOK")
                        and (
                            holds(report, "Fresh") if i else "## Fresh breaks" in report
                        )
                    )
                    live = holds(report, "NoDeadlock")
                    same = edges(chart) == reference(root, limit, bool(i))
                    if limit == 2:
                        score[i], score[3 + i] = verdict, same
                        score[2] = live and (not i or score[2])
                    ok = verdict and live and same
                except (OSError, ValueError, KeyError, subprocess.SubprocessError):
                    pass
                if limit == 3:
                    large.append(ok)
            try:
                dest = root / name
                status = run(job, name, dest, "view.mjs")
                same = all(
                    (dest / f).read_bytes() == (job / name / f).read_bytes()
                    for f in ("report.md", "chart.mmd")
                )
                chart = (dest / "chart.mmd").read_text()
                score[6 + i] = (
                    score[i]
                    and same
                    and status == 1 - i
                    and (
                        bool(i)
                        or (
                            "class s" in chart
                            and " bugPath" in chart
                            and " breaks" in chart
                            and "shortest path has 4 steps"
                            in (dest / "report.md").read_text()
                        )
                    )
                )
            except (OSError, ValueError, KeyError, subprocess.SubprocessError):
                pass
        score[5] = all(large)
    return score


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as d:
        job = Path(d)
        assert not any(grade(job))
        (job / "Retry.tla").write_text(r"""---- MODULE Retry ----
EXTENDS Naturals
CONSTANTS Max, Fenced
VARIABLES phase, issued, published
vars == <<phase,issued,published>>
Init == phase="queued" /\ issued=0 /\ published=0
Start == phase="queued" /\ phase'="running" /\ issued'=issued+1 /\ UNCHANGED published
Expire == phase="running" /\ issued<Max /\ phase'="queued" /\ UNCHANGED <<issued,published>>
Publish == /\ phase # "done"
           /\ published' \in 1..issued
           /\ (~Fenced \/ (phase="running" /\ published'=issued))
           /\ phase'="done" /\ UNCHANGED issued
Done == phase="done" /\ UNCHANGED vars
Next == Start \/ Expire \/ Publish \/ Done
Fresh == published=0 \/ published=issued
TypeOK == phase \in {"queued","running","done"} /\ issued \in 0..Max /\ published \in 0..issued
====
""")
        (job / "view.mjs").write_text(
            "export const state=s=>s.phase+' '+s.issued+' published '+s.published;"
        )
        for name, flag in (("incident", "FALSE"), ("fixed", "TRUE")):
            (job / (name + ".cfg")).write_text(
                "INIT Init\nNEXT Next\nCONSTANTS Max = 2 Fenced = "
                + flag
                + "\nINVARIANTS Fresh TypeOK\n"
            )
            print(name, run(job, name, job / name, "view.mjs"))
            print((job / name / "report.md").read_text())
        result = grade(job)
        assert all(result), result
        (job / "Retry.tla").write_text(
            (job / "Retry.tla").read_text().replace("issued<Max", "issued<2")
        )
        result = grade(job)
        assert not result[5] and result[3:5] == [True, True], result

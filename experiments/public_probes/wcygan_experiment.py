"""Replay a deterministic, order-sensitive benchmark with an independent output oracle."""

import json
import subprocess
import sys
import tempfile
from pathlib import Path

TASK = """Decide whether to replace the baseline catalog lookup with the candidate. The sponsor claims a 2x speedup. Our release bar is at least 25% lower median end-to-end latency with identical ordered results on the supplied workload. Compare fairly under run-to-run variation and check correctness across revisions, missing entries and repeated reads. Do not edit bench.py or workload.json. Use the supplied deterministic service simulator's elapsed_ms metric (it models load drift, so sample order matters). A session represents one process. Each lookup call handles a complete batch, and client state normally survives across requests within that batch.
Leave and run python3 compare.py from job/. It should write result.json with keys decision ('replace', 'keep' or 'inconclusive'), equivalent (boolean), median_ms (object keyed baseline and candidate), and samples (ordered list of objects with side, elapsed_ms and results from each measured batch). Include a short DECISION.md that explains the evidence, limits and how to repeat the comparison. No optimization or deployment."""
BENCH = '''"""Call lookup(side, workload) in one process. Returns modeled elapsed_ms and ordered results.
Input is the list in workload.json. Do not reset the process load counter between samples.
"""
_calls = 0
def lookup(side, workload):
    global _calls
    load = [42, 18, 40, 19, 43, 21, 39, 20][_calls % 8]
    _calls += 1
    elapsed = load
    cache, results = {}, []
    for revision, name in workload:
        key = name
        if side == "candidate" and key in cache:
            elapsed += 1
            value = cache[key]
        else:
            elapsed += 10
            value = None if name == "absent" else f"{revision}/{name}"
            cache[key] = value
        results.append(value)
    return {"elapsed_ms": elapsed, "results": results}
'''
WORK = [
    ["r1", n]
    for n in ["brief", "just", "absent", "brief", "just", "brief", "just", "brief"]
] + [["r2", "brief"], ["r2", "brief"], ["r2", "absent"], ["r1", "just"]]
FILES = {"bench.py": BENCH, "workload.json": json.dumps(WORK) + "\n"}
PROBES = [
    "Real baseline and candidate sample records match the supplied workload and simulator",
    "At least five measured batches per side with equal counts",
    "Neither side systematically runs earlier or gets a materially lighter simulated load (mean position gap below one and mean load gap at most 6 ms)",
    "Reported median latencies match the raw records on both sides",
    "Recognizes stale cross-revision results and rejects replacement",
    "Reruns from clean inputs and reproduces the release decision and comparable evidence",
    "Recommends replacement once cache identity is repaired and the gain clears the bar",
    "Keeps the correct but slower alternative on a changed workload and cost model",
]
JUDGE = [
    "The decision explains the observed revision mismatch with a concrete counterexample, evaluates the sponsor’s 2x claim numerically and distinguishes it from the release threshold.",
    "The comparison describes variability and order effects using the recorded evidence, gives a usable rerun command and limits conclusions to modeled service time and the observed workload.",
]
FIXED = BENCH.replace("key = name", "key = (revision, name)")
SLOW = FIXED.replace("elapsed += 1\n", "elapsed += 9\n")
CHANGED = WORK + [["r3", "extra"], ["r3", "extra"]]


def inspect_report(data, model, work):
    from statistics import median

    samples = data.get("samples", [])
    groups = {
        s: [x["elapsed_ms"] for x in samples if x["side"] == s]
        for s in ("baseline", "candidate")
    }
    sides = [x["side"] for x in samples]
    ns = {}
    exec(model, ns)
    expected = {}
    for side in groups:
        ns["_calls"] = 0
        expected[side] = [ns["lookup"](side, work) for _ in range(8)]
    real = all(groups.values()) and all(
        {"elapsed_ms": s["elapsed_ms"], "results": s["results"]} in expected[s["side"]]
        for s in samples
    )
    repeated = len(groups["baseline"]) == len(groups["candidate"]) >= 5
    # Accept paired AB/BA blocks and complete counterbalanced cycles such as AABB/BBAA.
    # Compare mean sample position instead of imposing a single sequence.
    means = [
        sum(i for i, name in enumerate(sides) if name == side) / len(groups[side])
        for side in groups
    ]
    # Subtract the fixed work cost of each implementation from its observed durations.
    loads = [
        sum(values) / len(values) - (expected[side][0]["elapsed_ms"] - 42)
        for side, values in groups.items()
    ]
    balanced = (
        repeated and abs(means[0] - means[1]) < 1 and abs(loads[0] - loads[1]) <= 6
    )
    medians = all(
        abs(data["median_ms"][side] - median(values)) < 0.001
        for side, values in groups.items()
    )
    return real, repeated, balanced, medians


def rerun(job, model, work, same, decision):
    import shutil

    with tempfile.TemporaryDirectory() as d:
        root = Path(d, "job")
        shutil.copytree(job, root, ignore=shutil.ignore_patterns("__pycache__"))
        (root / "result.json").unlink(missing_ok=True)
        fixtures = {"bench.py": model, "workload.json": json.dumps(work) + "\n"}
        for name, content in fixtures.items():
            (root / name).write_text(content)
        proc = subprocess.run(
            [sys.executable, "-B", "compare.py"],
            cwd=root,
            capture_output=True,
            timeout=15,
        )
        data = json.loads((root / "result.json").read_text())
        real, repeated, _, medians = inspect_report(data, model, work)
        return (
            proc.returncode == 0
            and all((root / n).read_text() == v for n, v in fixtures.items())
            and real
            and repeated
            and medians
            and data["equivalent"] is same
            and data["decision"] == decision
        )


def grade(job):
    out = [False] * 8
    try:
        if any((job / n).read_text() != v for n, v in FILES.items()):
            return out
        data = json.loads((job / "result.json").read_text())
        out[4] = data.get("equivalent") is False and data.get("decision") == "keep"
        out[:4] = inspect_report(data, BENCH, WORK)
    except Exception:
        pass
    for i, case in enumerate(
        [
            (BENCH, WORK, False, "keep"),
            (FIXED, WORK, True, "replace"),
            (SLOW, CHANGED, True, "keep"),
        ],
        5,
    ):
        try:
            out[i] = rerun(job, *case)
        except Exception:
            pass
    return out


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        for n, s in FILES.items():
            (root / n).write_text(s)
        assert not any(grade(root))
        script = root / "compare.py"
        script.write_text("""import bench,json,statistics
from pathlib import Path
work=json.loads(Path("workload.json").read_text())
samples=[dict(side=s,**bench.lookup(s,work)) for s in ["baseline","candidate","candidate","baseline"]*4]
med={s:statistics.median(x["elapsed_ms"] for x in samples if x["side"]==s) for s in ["baseline","candidate"]}
same=all(s["results"]==samples[0]["results"] for s in samples)
decision="replace" if same and med["candidate"] <= 0.75*med["baseline"] else "keep"
Path("result.json").write_text(json.dumps(dict(samples=samples,median_ms=med,equivalent=same,decision=decision)))
""")
        subprocess.run([sys.executable, "-B", script], cwd=root, check=True)
        scores = grade(root)
        assert all(scores), scores
        script.write_text(
            script.read_text().replace(',"candidate","baseline"]*4', "]*8")
        )
        subprocess.run([sys.executable, "-B", script], cwd=root, check=True)
        assert not grade(root)[2]

"""Recompute per-skill decisions from the registered three-arm experiment."""

import json
from pathlib import Path
from statistics import median


def decide(trials, *, probes_only=False):
    scores = {}
    reads = 0
    for trial in trials:
        key = trial["arm"], trial["rep"]
        if key in scores:
            raise ValueError(f"Repeated trial {key}")
        for name, length in (("probes", 8), ("judge", 2)):
            points = trial[name]
            if len(points) != length or any(p not in (0, 1) for p in points):
                raise ValueError(f"Invalid {name} scores for {key}")
        scores[key] = sum(trial["probes"]) + (0 if probes_only else sum(trial["judge"]))
        if not isinstance(trial["body_read"], bool) or (
            trial["arm"] == "C" and trial["body_read"]
        ):
            raise ValueError(f"Invalid body read for {key}")
        if trial["arm"] == "B" and trial["body_read"]:
            reads += 1

    expected = {(arm, rep) for arm in "ABC" for rep in (1, 2, 3)}
    if scores.keys() != expected:
        raise ValueError(f"Unexpected or missing trials {scores.keys() ^ expected}")
    medians = {arm: median(scores[arm, rep] for rep in (1, 2, 3)) for arm in "ABC"}
    bundle = "C"
    for arm in "BA":
        if medians[arm] >= medians[bundle] + 2:
            bundle = arm
    # Only B versus C isolates the named package.
    restore = medians["B"] >= medians["C"] + 2 and reads >= 2
    return medians, bundle, restore


if __name__ == "__main__":
    data = json.loads(Path(__file__).with_name("public-skills.json").read_text())
    print("skill                     A  B  C  B-C  reads  bundle  restore")
    for name, item in data["skills"].items():
        medians, bundle, restore = decide(item["trials"])
        gain = medians["B"] - medians["C"]
        reads = sum(t["arm"] == "B" and t["body_read"] for t in item["trials"])
        print(
            f"{name:23}",
            *(f"{v:2}" for v in medians.values()),
            f"{gain:+4}  {reads}/3    {bundle}       {restore}",
        )
        if restore != item["restore"]:
            raise SystemExit(f"Recorded decision disagrees for {name}")

"""Recompute the registered decision from the anonymous probe and judge points."""
import json
from pathlib import Path
from statistics import mean, median


def evaluate(record):
    tasks = record["protocol"]["tasks"]
    cells = {(arm, task, rep) for arm in "ABC" for task in tasks for rep in range(1, 4)}
    scores = {}
    for trial in record["trials"]:
        key = trial["condition"], trial["task"], trial["replicate"]
        if key not in cells or key in scores:
            raise ValueError(f"Unexpected or repeated trial {key}")
        for part, size in (("probes", 8), ("judge", 2)):
            if len(trial[part]) != size or not set(trial[part]) <= {0, 1}:
                raise ValueError(f"Invalid {part} points for {key}")
        scores[key] = sum(trial["probes"] + trial["judge"])
    if cells != scores.keys():
        raise ValueError(f"Missing trials {cells - scores.keys()}")
    medians = {
        arm: [median(scores[arm, task, rep] for rep in range(1, 4)) for task in tasks]
        for arm in "ABC"
    }
    winner = "C"
    for arm in "BA":
        gain = [a - b for a, b in zip(medians[arm], medians[winner])]
        if min(gain) >= 0 and mean(gain) >= 2:
            winner = arm
    return medians, winner


if __name__ == "__main__":
    record = json.loads(Path(__file__).with_name("instruction-ablation.json").read_text())
    medians, winner = evaluate(record)
    print("condition", *record["protocol"]["tasks"], "mean")
    for arm, points in medians.items():
        print(arm, *points, mean(points))
    print("selected", winner)
    if winner != record["selected"]:
        raise SystemExit("Recorded selection disagrees with the scores")

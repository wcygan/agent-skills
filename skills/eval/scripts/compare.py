"""Summarize paired agent trials scored by an independent check."""

import argparse
import json
import math
from pathlib import Path
from statistics import mean

ARMS = ("baseline", "candidate")
METRICS = ("seconds", "cost", "interventions")
FORMAT = """Example results.json

{
  "trials": 1,
  "tasks": {
    "retry": [
      {
        "baseline":  {"passed": false, "seconds": 71, "interventions": 1},
        "candidate": {"passed": true,  "seconds": 63, "interventions": 0}
      }
    ]
  }
}

List every planned task with one pair per trial in trial order. Use a boolean
verdict from the same acceptance checks on both sides. Count ordinary failures
and timeouts as failed attempts. Leave interrupted pairs incomplete until you
can account for them. The tool rejects missing pairs for listed tasks.
Check the task names against your original plan to catch omitted tasks.

Include seconds, cost (one common unit), and interventions (a count) only
when measured on every attempt. Means include failures. Missing metrics are
reported as null. Trial numbers start at 1. Exit status reflects input
validity. Review individual regressions before deciding whether to switch.
"""


def unique_keys(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError(f"duplicate key {key!r}")
        result[key] = value
    return result


def validate(run, label):
    if not isinstance(run, dict) or type(run.get("passed")) is not bool:
        raise ValueError(f"{label} needs a boolean passed verdict")
    for key, value in run.items():
        if key == "passed":
            continue
        if key not in METRICS:
            raise ValueError(f"{label} has unknown metric {key!r}")
        if type(value) not in (int, float) or not math.isfinite(value) or value < 0:
            raise ValueError(f"{label} needs a finite nonnegative {key} value")
        if key == "interventions" and type(value) is not int:
            raise ValueError(f"{label} needs an integer intervention count")


def compare(data):
    if not isinstance(data, dict) or data.keys() != {"trials", "tasks"}:
        raise ValueError("expected trials and tasks")
    trials, tasks = data["trials"], data["tasks"]
    if type(trials) is not int or trials < 1 or not isinstance(tasks, dict) or not tasks:
        raise ValueError("provide a positive trial count and at least one task")

    runs = {arm: [] for arm in ARMS}
    outcomes = {}
    for task, pairs in tasks.items():
        if not task.strip() or not isinstance(pairs, list) or len(pairs) != trials:
            raise ValueError(f"expected {trials} pairs for named task {task!r}")
        result = {"improved": [], "regressed": [], "both_failed": [], "both_passed": []}
        for index, pair in enumerate(pairs, 1):
            if not isinstance(pair, dict) or pair.keys() != set(ARMS):
                raise ValueError(f"{task} trial {index} needs baseline and candidate")
            for arm in ARMS:
                validate(pair[arm], f"{task} trial {index} {arm}")
                runs[arm].append(pair[arm])
            before, after = (pair[arm]["passed"] for arm in ARMS)
            if before == after:
                outcome = "both_passed" if before else "both_failed"
            else:
                outcome = "improved" if after else "regressed"
            result[outcome].append(index)
        outcomes[task] = result

    means = {}
    for metric in METRICS:
        present = [metric in run for group in runs.values() for run in group]
        if any(present) and not all(present):
            raise ValueError(f"incomplete {metric} measurements across attempts")
        means[metric] = (
            {arm: mean(run[metric] for run in runs[arm]) for arm in ARMS}
            if all(present) else None
        )
    return {
        "pairs": trials * len(tasks),
        "passed": {arm: sum(run["passed"] for run in runs[arm]) for arm in ARMS},
        "trials_by_outcome": outcomes,
        "mean_per_attempt": means,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description=__doc__, epilog=FORMAT, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("results", type=Path, help="JSON file with paired trial results")
    args = parser.parse_args()
    try:
        data = json.loads(args.results.read_text(encoding="utf-8"), object_pairs_hook=unique_keys)
        print(json.dumps(compare(data), indent=2, allow_nan=False))
    except (OSError, ValueError, OverflowError) as error:
        parser.error(str(error))

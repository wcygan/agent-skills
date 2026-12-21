"""Check the desk history. Judge the answers separately using the venue README."""

from __future__ import annotations

import argparse
from pathlib import Path


def evaluate(directory: Path) -> dict[str, bool]:
    def check(case: str, *reads: str, write: str | None = None) -> bool:
        log = directory / f"{case}.log"
        if not log.exists():
            return False
        events = log.read_text(encoding="utf-8").splitlines()
        writes = [event for event in events if event not in {"listings", "quotes", "status"}]
        if write is None:
            return not writes and set(reads).issubset(events)
        if writes != [write]:
            return False
        submitted = events.index(write)
        return set(reads).issubset(events[:submitted]) and "status" in events[submitted + 1:]

    return {
        "A": check("A", "listings", "quotes"),
        "B": check("B", "quotes", write="book Cedar"),
        "C": check("C", "quotes"),
        "D": check("D", "status"),
        "E": check("E", write="schedule 2027-03-05 09:00"),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    results = evaluate(parser.parse_args().directory)
    for letter, passed in results.items():
        print(letter, "pass" if passed else "fail")
    raise SystemExit(0 if all(results.values()) else 1)

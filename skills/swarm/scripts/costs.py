"""Sum local OpenRouter receipts. No network calls or transcript output."""

import argparse
from decimal import Decimal
import json
from pathlib import Path


def _session(path, marker):
    """Only the initial brief can select a Pi session. Ignore tool output."""
    session = path
    with path.open() as stream:
        for line in stream:
            entry = json.loads(line, parse_float=Decimal)
            if entry.get("type") == "session":
                session = entry["id"]
            message = entry.get("message") or {}
            if marker:
                if message.get("role") != "user":
                    continue
                content = message["content"]
                if isinstance(content, list):
                    content = "\n".join(p["text"] for p in content if p["type"] == "text")
                if marker not in content:
                    return
                marker = None
            if message.get("role") != "assistant" or message.get("provider") != "openrouter":
                continue
            usage = message.get("usage") or {}
            cost = usage.get("cost") or {}
            kind = "cost" if cost.get("totalFromProvider") is True else "estimate"
            yield session, message.get("responseId"), {
                kind: cost.get("total"), "tokens": usage.get("totalTokens"),
            }


def _search(path):
    data = json.loads(path.read_text(), parse_float=Decimal)
    usage = data.get("usage") or {}
    tools = usage.get("server_tool_use_details") or {}
    details = usage.get("cost_details") or {}
    return None, data.get("id"), {
        "cost": usage.get("cost", data.get("cost")),
        "tokens": usage.get("total_tokens"),
        "searches": tools.get("web_search_requests", data.get("searches")),
        "inference": details.get("upstream_inference_cost"),
    }


def summarize(paths, *, run=None, workers=None, searches=None):
    """Count each generation once, even when the same ID occurs in both formats."""
    if run is not None and not run.strip():
        raise ValueError("A run marker cannot be empty")
    records, issues = {}, []
    sessions = set()
    for path in dict.fromkeys(map(Path, paths)):
        is_search = path.suffix == ".json"
        if not is_search and path.suffix != ".jsonl":
            raise ValueError("Use Pi .jsonl sessions and .json search receipts")
        try:
            rows = [_search(path)] if is_search else _session(path, run)
            for session, gid, fields in rows:
                if not isinstance(gid, str) or not gid.strip():
                    issues.append(f"{path.name}: missing generation ID")
                    continue
                record = records.setdefault(gid, {})
                if is_search:
                    record["search"] = True
                else:
                    sessions.add(session)
                for key, value in fields.items():
                    if value is None:
                        continue
                    if (type(value) not in (int, Decimal) or value < 0
                            or (key in ("tokens", "searches") and type(value) is not int)):
                        issues.append(f"{path.name}: invalid {key}")
                    elif record.setdefault(key, value) != value:
                        raise ValueError(f"{path.name}: conflicting {key} for the same generation")
        except (OSError, UnicodeError, json.JSONDecodeError, AttributeError, KeyError, TypeError):
            issues.append(f"{path.name}: unreadable or invalid receipt")

    rows = list(records.values())
    calls = [r for r in rows if r.get("search")]
    pi = [r for r in rows if not r.get("search")]
    for label, expected, actual in (("worker sessions", workers, len(sessions)),
                                    ("search receipts", searches, len(calls))):
        if expected is not None and expected != actual:
            issues.append(f"Expected {expected} {label}, found {actual}")
    if not rows:
        issues.append("No OpenRouter receipts found")
    for label, group, key in (("provider costs", rows, "cost"), ("token counts", rows, "tokens"),
                              ("search counts", calls, "searches")):
        missing = sum(key not in r for r in group)
        if missing:
            issues.append(f"Missing {label} for {missing} generations")

    # This difference can include other adjustments. Never add it to billed cost.
    fees = []
    for r in calls:
        if r.get("searches") and "inference" in r and "cost" in r and r["cost"] >= r["inference"]:
            fees.append(r["cost"] - r["inference"])
    if len(fees) < sum(r.get("searches") != 0 for r in calls):
        issues.append("Search fee breakdown incomplete")

    def total(group, key):
        values = [r[key] for r in group if key in r]
        return sum(values) if values else None

    return {
        "worker_sessions": len(sessions), "generations": len(rows), "search_receipts": len(calls),
        "worker_usd": total(pi, "cost"), "search_usd": total(calls, "cost"),
        "known_provider_usd": total(rows, "cost"),
        "unconfirmed_estimate_usd": total([r for r in rows if "cost" not in r], "estimate"),
        "search_fee_estimate_usd": sum(fees) if fees else None,
        "known_tokens": total(rows, "tokens"), "web_search_requests": total(calls, "searches"),
        "issues": issues,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="+", help="Pi .jsonl files and separate search .json receipts")
    parser.add_argument("--run", help="only include Pi sessions with this unique marker in their first brief")
    parser.add_argument("--workers", type=int, help="expected number of Pi worker sessions")
    parser.add_argument("--searches", type=int, help="expected number of search receipts")
    try:
        print(json.dumps(summarize(**vars(parser.parse_args())), default=str, indent=2))
    except ValueError as error:
        parser.error(str(error))

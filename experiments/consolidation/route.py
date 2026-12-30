#!/usr/bin/env python3
"""Ask fresh Claude Code sessions ordinary requests and record which skills they open.

Usage: route.py SKILLS_DIR OUT.json [--arm old|new] [--repeats N] [--jobs N] [--only ID,ID] [--requests FILE]

Each session sees only SKILLS_DIR, the client's bundled skills, and the
personal guidance in ~/.claude/CLAUDE.md. It can open skills and read files,
nothing else. This calls a model and spends usage.
"""
import argparse
import json
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).parent


def ask(case, project, catalog, args):
    command = ["claude", "-p", case["ask"], "--output-format", "stream-json", "--verbose",
               "--setting-sources", "project", "--strict-mcp-config", "--model", args.model,
               "--tools", "Skill,Read", "--allowedTools", "Skill,Read", "--max-turns", "10",
               "--no-session-persistence"]
    try:
        done = subprocess.run(command, cwd=project, capture_output=True, text=True, timeout=300, stdin=subprocess.DEVNULL)
    except subprocess.TimeoutExpired:
        return {"id": case["id"], "error": "timed out"}
    row = {"id": case["id"], "skills": [], "reads": [], "answer": "", "visible": 0}
    for line in done.stdout.splitlines():
        event = json.loads(line)
        if event.get("subtype") == "init":
            row["visible"] = len(catalog & set(event.get("skills", [])))
        if event.get("type") == "result":
            row.update(answer=event.get("result", ""), cost=event.get("total_cost_usd"), ms=event.get("duration_ms"))
            if event.get("is_error") or event.get("subtype") != "success":
                row["error"] = event.get("subtype")
        if event.get("type") != "assistant":
            continue
        for block in event["message"]["content"]:
            if block.get("type") != "tool_use":
                continue
            if block["name"] == "Skill":
                row["skills"].append(block["input"].get("skill"))
            elif block["name"] == "Read":
                path = block["input"].get("file_path", "")
                row["reads"].append(path.split("/skills/")[-1])
    if not row["visible"]:
        row["error"] = "catalog not loaded: " + done.stderr[-200:]
    fits = set(case[args.arm])
    # Reading another skill's entry point counts as opening it.
    opened = set(row["skills"]) | {r.split("/")[0] for r in row["reads"] if r.endswith("SKILL.md")}
    opened &= catalog
    row["opened"] = sorted(opened)
    row["pass"] = bool(opened & fits) if fits else not opened
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("skills", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--arm", choices=["old", "new"], default="new")
    parser.add_argument("--repeats", type=int, default=2)
    parser.add_argument("--jobs", type=int, default=8)
    parser.add_argument("--model", default="claude-opus-5-6")
    parser.add_argument("--only")
    parser.add_argument("--requests", type=Path, default=HERE / "requests.json")
    args = parser.parse_args()
    cases = json.loads(args.requests.read_text())
    if args.only:
        cases = [c for c in cases if c["id"] in args.only.split(",")]
    skills = args.skills.resolve()
    catalog = {p.parent.name for p in skills.glob("*/SKILL.md")}
    with tempfile.TemporaryDirectory() as tmp:
        project = Path(tmp).resolve()
        (project / ".claude").mkdir()
        (project / ".claude/skills").symlink_to(skills)
        (project / ".claude/settings.json").write_text('{"skillListingBudgetFraction": 0.08}')
        personal = Path.home() / ".claude/CLAUDE.md"
        if personal.exists():
            (project / "CLAUDE.md").write_text(personal.read_text())
        with ThreadPoolExecutor(args.jobs) as pool:
            rows = list(pool.map(lambda c: ask(c, project, catalog, args), cases * args.repeats))
    args.out.write_text(json.dumps({"arm": args.arm, "model": args.model, "catalog": len(catalog), "rows": rows}, indent=1))
    for row in rows:
        mark = "error" if row.get("error") else "ok" if row["pass"] else "MISS"
        print(f"{mark:5} {row['id']:22} {row.get('opened')} {row.get('error', '')}")
    print(f"{sum(r.get('pass', False) and not r.get('error') for r in rows)}/{len(rows)} fit, "
          f"{sum(bool(r.get('error')) for r in rows)} errors, ${sum(r.get('cost') or 0 for r in rows):.2f}")


if __name__ == "__main__":
    main()

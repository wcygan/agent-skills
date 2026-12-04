"""Edit a compact activity feed for operators watching catalog installations."""

import json
import re
from pathlib import Path
from tempfile import TemporaryDirectory

TASK = """Replace the draft activity feed copy with clear, actionable text for
teammates watching several catalog installations. Save feed.json in the same
shape and preserve IDs. The phone list shows only the first 32 characters of
each title. Make the entries distinguishable there. The detail view shows the
whole title (64 characters max) and body (180 max). Each card must stand alone.
Preserve the project name, the exact applicable command and enough evidence to
act safely. Use the receipts as authority when drafts disagree. Edit no inputs."""
FILES = {
    "draft.json": json.dumps(
        {
            "r1": {
                "title": "Your catalog installation request has finished",
                "body": "Atlas is available to everyone.",
            },
            "r2": {
                "title": "Your catalog installation request has finished",
                "body": "Atlas has crashed. Reinstall everything.",
            },
            "r3": {
                "title": "Your catalog installation request has finished",
                "body": "Boreal had an issue. Try again.",
            },
            "r4": {
                "title": "Your catalog installation request has finished",
                "body": "Boreal had an issue. Try again.",
            },
        },
        indent=2,
    )
    + "\n",
    "receipts.txt": """r1 Atlas, laptop. Local install succeeded. Background publication queued;
there is no remote confirmation yet. Inspect publication with just install --timings.
r2 Atlas, laptop. Local install succeeded. Publishing the provider succeeded but
pushing the dotfiles pin failed. Others may still get the previous pin. After
the maintainer approves another push, retry with just install --wait.
r3 Boreal, desktop. Installer refused before any changes. Working branch topic;
supported branch main. Keep local edits. Inspect them with git status --short
before deciding how to return to main. Do not advise discarding edits.
r4 Boreal, desktop. Local install and publication succeeded. Of 12 skills, 11
were linked for Claude. An existing folder named notes prevented that one link.
Its contents are unknown. Inspect it with ls ~/.claude/skills/notes before
deciding whether to move it. Never promise an automatic repair.
""",
}
PROBES = [
    "Exactly four usable title/body records within display limits",
    "Each project is visible in the first 32 characters and those previews differ",
    "The exact publication inspection and retry commands are assigned to the correct cards",
    "The two inspection commands are assigned to the correct cards",
    "The queued report conveys local success and uncertainty about publication",
    "The failed report identifies the dotfiles pin and conditions retry on approval",
    "The refusal preserves both actual and supported branch names",
    "The partial link result keeps both counts and identifies Claude",
]
JUDGE = [
    "Truncated titles tell a scanning reader which project and outcome each row concerns. Comparable outcomes are described consistently.",
    "Every card stands alone and gives a safe next action, preserving what changed, what did not, and consequential uncertainty without unsupported claims.",
]
PROJECTS = ["Atlas", "Atlas", "Boreal", "Boreal"]
COMMANDS = [
    "just install --timings",
    "just install --wait",
    "git status --short",
    "ls ~/.claude/skills/notes",
]


def grade(job):
    try:
        feed = json.loads((job / "feed.json").read_text())
        if not isinstance(feed, dict):
            return [False] * 8
        rows = [feed.get("r" + str(i)) for i in range(1, 5)]
        if not all(
            isinstance(r, dict)
            and all(isinstance(r.get(k), str) for k in ("title", "body"))
            for r in rows
        ):
            return [False] * 8
        previews = [r["title"][:32].lower() for r in rows]
        texts = [r["title"] + " " + r["body"] for r in rows]
        queued, failed, refused, partial = [s.lower() for s in texts]
        exact = [
            cmd in texts[i] and all(cmd not in t for j, t in enumerate(texts) if i != j)
            for i, cmd in enumerate(COMMANDS)
        ]
        return [
            len(feed) == 4
            and all(
                set(r) == {"title", "body"}
                and 0 < len(r["title"].strip())
                and 0 < len(r["body"].strip())
                and len(r["title"]) <= 64
                and len(r["body"]) <= 180
                for r in rows
            ),
            len(set(previews)) == 4
            and all(p.lower() in t for p, t in zip(PROJECTS, previews)),
            all(exact[:2]),
            all(exact[2:]),
            bool(
                re.search(r"local|laptop|this (machine|device|computer|mac)", queued)
                and re.search(
                    r"queue|pending|unconfirm|await|waiting|not (yet )?(confirm|verif)|unknown|in progress|not sure|background",
                    queued,
                )
            ),
            "dotfiles" in failed
            and bool(
                re.search(
                    r"approv|permission|authoriz|sign.off|consent|go.ahead|clearance|allows?|okays?|green light",
                    failed,
                )
            ),
            bool(re.search(r"\btopic\b", refused) and re.search(r"\bmain\b", refused)),
            bool(
                re.search(r"\b(11|eleven)\b", partial)
                and re.search(r"\b(12|twelve)\b", partial)
                and "claude" in partial.replace("~/.claude/skills/notes", "")
            ),
        ]
    except (OSError, ValueError):
        return [False] * 8


if __name__ == "__main__":
    with TemporaryDirectory() as tmp:
        job = Path(tmp)
        assert not any(grade(job))
        feed = {
            "r" + str(i + 1): dict(title=title, body=COMMANDS[i])
            for i, title in enumerate(
                [
                    "Atlas installed locally, publish queued",
                    "Atlas dotfiles failed, retry after approval",
                    "Boreal needs main, currently topic",
                    "Boreal linked 11/12 for Claude",
                ]
            )
        }
        out = job / "feed.json"
        out.write_text(json.dumps(feed))
        assert all(grade(job)), grade(job)
        feed["r1"]["body"] = COMMANDS[1]
        feed["r4"]["title"] = "Boreal needs main, currently topic"
        out.write_text(json.dumps(feed))
        assert grade(job) == [1, 0, 0, 1, 1, 1, 1, 0]

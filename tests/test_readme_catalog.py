"""Verify catalog discovery and navigation from the public entrypoints."""
import re
import unittest
from collections.abc import Iterator
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
TOOLKITS = {
    "product": ("Product", 24),
    "design": ("Design", 24),
    "engineer": ("Engineering", 16),
    "investigate": ("Investigation", 10),
    "operate": ("Operations", 11),
    "learn": ("Learning", 11),
}
STANDALONE_SKILLS = {"blood", "bloodshot", "distill", "freehand", "github", "socratic-tutor", "statechart"}
# A skill with one of these names replaces the client's own command.
CLIENT_COMMANDS = {"code-review", "init", "loop", "review", "run", "security-review", "simplify"}
# These list file types and tools an agent can match directly.
LONG_DESCRIPTIONS = {"blood", "bloodshot"}


def section(markdown: str, heading: str) -> str:
    return markdown.split(f"## {heading}\n", 1)[1].split("\n## ", 1)[0]


def skill_links(markdown: str) -> list[str]:
    return re.findall(r"\]\(skills/([^/]+)/SKILL\.md\)", markdown)


def local_links(source: Path) -> Iterator[Path]:
    """Read the catalog's inline Markdown links and reference definitions."""
    text = source.read_text(encoding="utf-8")
    text = re.sub(r"^ *(`{3,}|~{3,})[^\n]*\n.*?^ *\1 *$", "", text, flags=re.M | re.S)
    text = re.sub(r"(`+)[^`\n]*?\1", "", text)
    for match in re.finditer(r"(?:\]\(|^ {0,3}\[[^\]]+\]:)\s*(<[^>]+>|[^\s)]+)", text, re.M):
        link = match[1].removeprefix("<").removesuffix(">")
        url = urlsplit(link)
        if url.path and not (url.scheme or url.netloc):
            yield (source.parent / unquote(url.path)).resolve()


def broken_links(entry: Path, boundary: Path, *, follow: bool = False) -> list[str]:
    pending = [entry]
    visited = set()
    errors = []
    while pending:
        source = pending.pop()
        if source in visited:
            continue
        visited.add(source)
        for target in local_links(source):
            if not target.is_relative_to(boundary):
                errors.append(f"{source} links outside {boundary} to {target}")
            elif not target.exists():
                errors.append(f"{source} links to missing {target}")
            elif follow and target.is_file() and target.suffix == ".md":
                pending.append(target)
    if follow:
        for path in sorted((entry.parent / "references").rglob("*.md")):
            if path not in visited:
                errors.append(f"{path} is unreachable from {entry}")
    return errors


class ReadmeCatalogTests(unittest.TestCase):
    def test_maintainer_links_resolve_in_this_checkout(self):
        sources = [
            ROOT / "README.md",
            ROOT / "experiments/toolkits.md",
            ROOT / "experiments/venue/README.md",
            *ROOT.glob("AGENTS.md"),
            *(ROOT / ".agents/skills").rglob("*.md"),
        ]
        for source in sources:
            with self.subTest(source=source.relative_to(ROOT)):
                self.assertEqual(broken_links(source, ROOT), [])

    def test_local_skills_are_distinct_from_distributed_skills(self):
        local = ROOT / ".agents/skills"
        public = ROOT / "skills"
        for entry in local.glob("*/SKILL.md"):
            with self.subTest(skill=entry.parent.name):
                self.assertFalse((public / entry.parent.name).exists())
                self.assertIn(entry.relative_to(ROOT).as_posix(), (ROOT / "AGENTS.md").read_text())

    def test_claude_shares_the_local_skill_directory(self):
        alias = ROOT / ".claude/skills"
        if alias.is_symlink():
            self.assertFalse(alias.readlink().is_absolute())
            self.assertTrue(alias.samefile(ROOT / ".agents/skills"))
        else:
            # Git can check out a symlink as plain text on Windows.
            self.assertEqual(alias.read_text(encoding="utf-8"), "../.agents/skills")

    def test_references_are_reachable_when_each_skill_is_installed_alone(self):
        for entry in (ROOT / "skills").glob("*/SKILL.md"):
            with self.subTest(skill=entry.parent.name):
                self.assertEqual(broken_links(entry, entry.parent, follow=True), [])

    def test_link_check_distinguishes_packaged_references_from_checkout_files(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            skill = root / "sample"
            refs = skill / "references"
            refs.mkdir(parents=True)
            entry = skill / "SKILL.md"
            entry.write_text("[guide](references/a%20guide.md#usage) [web](https://example.org)\n"
                             "```md\n[example](placeholder.md)\n```\n", encoding="utf-8")
            guide = refs / "a guide.md"
            guide.write_text("[back](../SKILL.md) ![image](missing.svg) [shared](../../other.md)", encoding="utf-8")
            (root / "other.md").touch()
            (refs / "orphan.md").touch()
            errors = broken_links(entry, skill, follow=True)
            self.assertEqual(len(errors), 3, errors)
            for name in ("missing.svg", "other.md", "orphan.md"):
                self.assertIn(name, "\n".join(errors))
            guide.write_text("[back](../SKILL.md) [more][ref]\n\n[ref]: orphan.md\n", encoding="utf-8")
            self.assertEqual(broken_links(entry, skill, follow=True), [])

    def test_readme_entrypoints_match_discovery(self):
        guide = (ROOT / "README.md").read_text(encoding="utf-8")
        linked = set(skill_links(guide))
        self.assertEqual(linked, {p.parent.name for p in (ROOT / "skills").glob("*/SKILL.md")})
        for label, target in re.findall(r"\[`\$([\w-]+)`\]\(skills/([^/]+)/SKILL\.md\)", guide):
            self.assertEqual(label, target)

    def test_toolkits_can_enlist_each_other(self):
        guide = (ROOT / "README.md").read_text(encoding="utf-8")
        intro = guide.split("\n## ", 1)[0]
        self.assertCountEqual(skill_links(intro), TOOLKITS.keys())
        for name, (group, _) in TOOLKITS.items():
            with self.subTest(toolkit=name):
                entry = (ROOT / "skills" / name / "SKILL.md").read_text(encoding="utf-8")
                self.assertIn("../<name>/SKILL.md", entry)
                partners = section(entry, "Work with other toolkits")
                self.assertCountEqual(re.findall(r"`\$([a-z0-9-]+)`", partners), TOOLKITS.keys() - {name})
                self.assertIn(f"](#{group.lower()}-specialists)", intro)

    def test_specialist_ownership_matches_the_catalog(self):
        guide = (ROOT / "README.md").read_text(encoding="utf-8")
        skills = ROOT / "skills"
        owners = {}
        for toolkit, (group, count) in TOOLKITS.items():
            with self.subTest(toolkit=toolkit):
                entry = (skills / toolkit / "SKILL.md").read_text(encoding="utf-8")
                routes = re.findall(r"\|\s*`\$([a-z0-9-]+)`\s*\|", entry)
                self.assertEqual(len(routes), count)
                self.assertCountEqual(routes, skill_links(section(guide, f"{group} specialists")))
                for skill in routes:
                    self.assertNotIn(skill, owners, f"{skill} already belongs to {owners.get(skill)}")
                    owners[skill] = toolkit

        # These two standalone skills also appear in $learn's routes.
        self.assertEqual(owners.keys() & STANDALONE_SKILLS, {"distill", "socratic-tutor"})
        for name in ("distill", "socratic-tutor"):
            self.assertEqual(owners[name], "learn")
        for path in skills.glob("*/SKILL.md"):
            name = path.parent.name
            if name in TOOLKITS or name in STANDALONE_SKILLS:
                continue
            with self.subTest(specialist=name):
                self.assertIn(name, owners)

    def test_agents_can_choose_every_skill(self):
        guide = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertCountEqual(skill_links(section(guide, "Standalone skills")), STANDALONE_SKILLS)
        for entry in (ROOT / "skills").glob("*/SKILL.md"):
            name = entry.parent.name
            with self.subTest(skill=name):
                self.assertNotIn(name, CLIENT_COMMANDS)
                policy = entry.parent / "agents/openai.yaml"
                if policy.exists():
                    self.assertNotRegex(policy.read_text(encoding="utf-8"), r"allow_implicit_invocation:\s*false")
                metadata = entry.read_text(encoding="utf-8").split("\n---", 1)[0]
                self.assertNotRegex(metadata, r"disable-model-invocation:\s*true")
                description = re.search(r"(?m)^description: (.+)$", metadata)[1]
                self.assertNotRegex(description, r"(?i)\bby name\b|through \$")
                self.assertRegex(description, r"\bUse\b")
                if name not in LONG_DESCRIPTIONS:
                    self.assertLessEqual(len(description), 140)

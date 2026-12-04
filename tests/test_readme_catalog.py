"""Verify catalog discovery and navigation from the public entrypoints."""
import re
import unittest
from collections.abc import Iterator
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]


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
        sources = [ROOT / "README.md", *ROOT.glob("AGENTS.md"), *(ROOT / ".agents/skills").rglob("*.md")]
        for source in sources:
            with self.subTest(source=source.relative_to(ROOT)):
                self.assertEqual(broken_links(source, ROOT), [])

    def test_local_skill_aliases_resolve(self):
        for alias in (ROOT / ".claude/skills").glob("*"):
            if alias.is_symlink():
                with self.subTest(alias=alias.name):
                    self.assertTrue((alias / "SKILL.md").is_file())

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
        linked = set(re.findall(r"\]\(skills/([^/]+)/SKILL\.md\)", guide))
        self.assertEqual(linked, {p.parent.name for p in (ROOT / "skills").glob("*/SKILL.md")})

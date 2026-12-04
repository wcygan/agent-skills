from __future__ import annotations

import argparse
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from skill_catalog import catalog, vendor

from tools import sync_skills


ROOT = Path(__file__).resolve().parents[1]


class SyncSkillsCharacterizationTests(unittest.TestCase):
    def test_positive_int_accepts_one(self) -> None:
        self.assertEqual(sync_skills.positive_int("1"), 1)

    def test_positive_int_rejects_zero(self) -> None:
        with self.assertRaisesRegex(argparse.ArgumentTypeError, "must be at least 1"):
            sync_skills.positive_int("0")

    def test_provider_manifests_are_excluded_case_insensitively(self) -> None:
        names = ["SKILL.md", "openai.yaml", "OPENAI.YML", "notes.md"]

        self.assertEqual(
            sync_skills.exclude_provider_manifests("ignored", names),
            {"openai.yaml", "OPENAI.YML"},
        )

    def test_frontmatter_normalization_removes_selected_top_level_fields(self) -> None:
        text = "---\nname: demo\nmodel: old\nmetadata:\n  model: nested\n---\nBody\n"

        normalized = sync_skills.normalize_frontmatter(
            text,
            {"remove_frontmatter": ["model"]},
        )

        self.assertEqual(
            normalized,
            "---\nname: demo\nmetadata:\n  model: nested\n---\nBody\n",
        )

    def test_frontmatter_normalization_removes_multiline_fields(self) -> None:
        text = (
            "---\nname: demo\ntags: desktop\nrequirements:\n  - agent-desktop\n"
            "description: >\n  Desktop automation\nmetadata:\n  tags: retained\n---\nBody\n"
        )
        self.assertEqual(
            sync_skills.normalize_frontmatter(text, {"remove_frontmatter": ["tags", "requirements"]}),
            "---\nname: demo\ndescription: >\n  Desktop automation\nmetadata:\n  tags: retained\n---\nBody\n",
        )

    def test_check_output_keeps_current_text_without_color(self) -> None:
        self.assertEqual(
            sync_skills.format_check_result("example/repo", "abc", "def", False),
            "[UPDATE AVAILABLE] example/repo: locked abc, available def",
        )

    def test_validate_command_keeps_current_success_output(self) -> None:
        result = subprocess.run(
            [sys.executable, "tools/sync_skills.py", "validate"],
            cwd=ROOT,
            env={**os.environ, "NO_COLOR": "1"},
            check=True,
            text=True,
            capture_output=True,
        )

        sources = sync_skills.load_lock()["sources"]
        names = {name for source in sources for name in source["skills"].values()}
        if (ROOT / catalog.LOCK_NAME).exists():
            names.intersection_update(catalog.load_manifest(ROOT)["skills"])
        count = len(names)
        expected = (f"validated {count} vendored skills\n" if sources
                    else "no vendored sources configured\n")
        self.assertEqual(result.stdout, expected)

    def test_attributions_travel_with_the_catalog(self) -> None:
        files = catalog.load_snapshot(ROOT)["files"]
        for name in ("vendor/ATTRIBUTIONS.md", "vendor/LOCAL-ATTRIBUTIONS.md", "vendor/skills-lock.json"):
            self.assertIn(name, files)

    def test_conversion_of_last_vendor_requires_clean_marker_and_offline_attribution_refresh(self) -> None:
        with tempfile.TemporaryDirectory() as scratch:
            root = Path(scratch)
            skill = root / "skills/demo"
            skill.mkdir(parents=True)
            (skill / "SKILL.md").write_text("demo")
            marker = skill / ".vendored"
            marker.write_text("source=example/repo\nupstream_skill=old\nrevision=abc\n")
            lock = {"sources": [{"repository": "example/repo", "ref": "abc", "license": "MIT",
                                 "skills": {"old": "demo"}}]}
            with patch.multiple(vendor, ROOT=root, SKILLS_DIR=skill.parent,
                                ATTRIBUTIONS_PATH=root / "ATTRIBUTIONS.md", load_lock=lambda: lock):
                vendor.write_attributions(lock)
                self.assertEqual(vendor.validate(lock, None), 1)
                marker.write_text(marker.read_text().replace("abc", "def"))
                with self.assertRaisesRegex(SystemExit, "disagrees"):
                    vendor.validate(lock, None)
                lock["sources"].clear()
                with self.assertRaisesRegex(SystemExit, "without a vendor lock entry"):
                    vendor.validate(lock, None)
                marker.unlink()
                with self.assertRaisesRegex(SystemExit, "is stale"):
                    vendor.validate(lock, None)
                with patch.object(sys, "argv", ["sync_skills.py", "attributions"]):
                    self.assertEqual(vendor.main(), 0)
                self.assertEqual(vendor.validate(lock, None), 0)

    def test_child_owned_markers_and_blocked_skills_are_outside_parent_vendor_validation(self) -> None:
        with tempfile.TemporaryDirectory() as scratch:
            root = Path(scratch)
            (root / catalog.LOCK_NAME).touch()
            local = root / "skills/local"
            local.mkdir(parents=True)
            (local / ".vendored").write_text("child source")
            lock = {"sources": [{"repository": "example/repo", "ref": "abc", "license": "MIT",
                                 "skills": {"old": "blocked"}}]}
            with patch.multiple(vendor, ROOT=root, SKILLS_DIR=local.parent, ATTRIBUTIONS_PATH=root / "ATTRIBUTIONS.md"), \
                    patch.object(catalog, "load_manifest", return_value={"skills": {}}):
                vendor.write_attributions(lock)
                self.assertEqual(vendor.validate(lock, None), 0)

    def test_root_skill_import_is_selective_pinned_and_preserves_license(self) -> None:
        source = {
            "repository": "example/repo",
            "branch": "main",
            "ref": "pinned-revision",
            "skills_root": ".",
            "skills": {".": "demo"},
            "include": ["SKILL.md"],
            "license_files": {"LICENSE": "references/LICENSE"},
            "supplemental_files": {"NOTICE": "references/NOTICE"},
        }

        def clone(source: dict, checkout: Path, ref: str) -> str:
            self.assertEqual(ref, "pinned-revision")
            checkout.mkdir()
            (checkout / "SKILL.md").write_text("---\nname: demo\ndescription: Demo\n---\nBody\n")
            (checkout / "LICENSE").write_text("Copyright and permission notice\n")
            (checkout / ".git").mkdir()
            (checkout / "README.md").write_text("Repository infrastructure\n")
            return ref

        with tempfile.TemporaryDirectory() as scratch:
            skills = Path(scratch)
            (skills / "NOTICE").write_text("Bundled resource notice\n")
            with patch.object(vendor, "SKILLS_DIR", skills), patch.object(vendor, "ROOT", skills), patch.object(vendor, "clone_source", clone):
                vendor.sync_source(source, update_lock=False)
            target = skills / "demo"
            self.assertTrue((target / "SKILL.md").is_file())
            self.assertFalse((target / ".git").exists())
            self.assertFalse((target / "README.md").exists())
            self.assertEqual((target / "references/LICENSE").read_text(), "Copyright and permission notice\n")
            self.assertEqual((target / "references/NOTICE").read_text(), "Bundled resource notice\n")
            self.assertIn("revision=pinned-revision", (target / ".vendored").read_text())

    def test_root_skill_attribution_uses_original_path(self) -> None:
        with tempfile.TemporaryDirectory() as scratch:
            attribution = Path(scratch) / "ATTRIBUTIONS.md"
            with patch.object(vendor, "ATTRIBUTIONS_PATH", attribution):
                vendor.write_attributions({"sources": [{
                    "repository": "example/repo", "ref": "abc", "license": "MIT",
                    "skills_root": ".", "skills": {".": "demo"},
                }]})
            self.assertIn("`demo` from `.`", attribution.read_text())


if __name__ == "__main__":
    unittest.main()

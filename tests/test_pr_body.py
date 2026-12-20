"""Exercise the GitHub description checker without contacting GitHub."""

import os
from pathlib import Path
import subprocess
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "skills/github/scripts/pr-body.sh"


@unittest.skipUnless(os.name == "posix", "requires a POSIX shell")
class PullRequestBodyTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.directory = Path(tmp.name)
        self.calls = self.directory / "calls"
        gh = self.directory / "gh"
        gh.write_text('#!/bin/sh\necho "$@" >> calls\ncat response\n')
        gh.chmod(0o755)

    def check(self, argument, status=0):
        result = subprocess.run(
            [SCRIPT, argument],
            cwd=self.directory,
            env={**os.environ, "PATH": f"{self.directory}{os.pathsep}{os.defpath}"},
            text=True,
            capture_output=True,
        )
        self.assertEqual(result.returncode, status, result.stdout + result.stderr)
        return result.stdout + result.stderr

    def test_help_and_missing_files_stay_offline(self):
        self.assertIn("PR number", self.check("--help"))
        self.assertIn("missing.md", self.check("missing.md", 2))
        self.assertFalse(self.calls.exists())

    def test_local_preview_accepts_project_format_and_pending_attachments(self):
        draft = self.directory / "draft notes.md"
        draft.write_text(
            "## Reproduction\nRan `make test` successfully.\n![Result](./after.png)"
        )
        self.check(draft.name)
        self.assertFalse(self.calls.exists())

    def test_local_paths_are_flagged(self):
        draft = self.directory / "draft.md"
        draft.write_text("See https://github.com/users/example")
        self.check(draft.name)
        for path in (
            "/Users/name/image",
            "file:///Users/name/image",
            "/home/name/log",
            r"C:\Users\name\test",
        ):
            with self.subTest(path=path):
                draft.write_text(f"See `{path}`")
                self.assertIn("local path", self.check(draft.name, 1))

    def test_noreply_exceptions_apply_to_individual_addresses(self):
        draft = self.directory / "draft.md"
        bots = "noreply@github.com and 123+bot@users.noreply.github.com"
        draft.write_text(bots)
        self.check(draft.name)
        for private in ("person@example.com", "personal+work@example.dev"):
            with self.subTest(private=private):
                draft.write_text(f"{bots} and {private}")
                self.assertIn("email address", self.check(draft.name, 1))

    def test_failed_pr_read_cannot_pass(self):
        self.assertNotIn("passes", self.check("42", 1))

    def test_published_images_must_resolve_to_uploads(self):
        response = self.directory / "response"
        uploaded = "![A](https://github.com/user-attachments/assets/123)"
        response.write_text(
            f'{uploaded} <img src="https://user-images.githubusercontent.com/1/a.png">'
        )
        self.check("42")
        self.assertEqual(self.calls.read_text(), "pr view 42 --json body -q .body\n")
        for image in (
            "![B](./local.png)",
            '<img src="./local.png">',
            "<img src='local.png'>",
        ):
            with self.subTest(image=image):
                response.write_text(f"{uploaded} {image}")
                self.assertIn("image", self.check("42", 1))

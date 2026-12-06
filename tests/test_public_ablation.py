import hashlib
import json
import os
import runpy
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from experiments.score_public import decide


def trials(a, b, c, reads=3):
    return [
        dict(
            arm=arm,
            rep=i,
            probes=[int(j < score) for j in range(8)],
            judge=[int(score > 8), int(score > 9)],
            body_read=arm != "C" and i <= reads,
        )
        for arm, values in zip("ABC", (a, b, c))
        for i, score in enumerate(values, 1)
    ]


class PublicAblationTests(unittest.TestCase):
    def test_full_catalog_gain_cannot_identify_one_skill(self):
        rows = trials([10] * 3, [7, 7, 10], [6] * 3)
        self.assertEqual(decide(rows), (dict(A=10, B=7, C=6), "A", False))

    def test_two_points_and_two_body_reads_qualify(self):
        rows = trials([9] * 3, [2, 8, 9], [6] * 3, reads=2)
        self.assertEqual(decide(rows), (dict(A=9, B=8, C=6), "B", True))
        rows = trials([9] * 3, [2, 8, 9], [6] * 3, reads=1)
        self.assertFalse(decide(rows)[2])

    def test_ties_and_probe_only_sensitivity(self):
        rows = trials([10] * 3, [10] * 3, [8] * 3)
        self.assertEqual(decide(rows)[1:], ("B", True))
        self.assertEqual(decide(rows, probes_only=True)[1:], ("C", False))

    def test_incomplete_or_repeated_trials_cannot_decide(self):
        rows = trials([8] * 3, [8] * 3, [8] * 3)
        for broken in (rows[:-1], rows + rows[:1]):
            with self.assertRaises(ValueError):
                decide(broken)

    def test_metadata_or_missing_guidance_cannot_count_as_a_read(self):
        for arm, value in (("B", "metadata"), ("C", True)):
            rows = trials([9] * 3, [8] * 3, [6] * 3)
            next(t for t in rows if t["arm"] == arm)["body_read"] = value
            with self.assertRaises(ValueError):
                decide(rows)


EXPERIMENTS = Path(__file__).resolve().parents[1] / "experiments"


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


class RecordedExperimentTests(unittest.TestCase):
    def test_macos_browser_probe_requires_headless_shell(self):
        module = runpy.run_path(str(EXPERIMENTS / "public_probes/visual_explainer.py"))
        browser_executable = module["browser_executable"]
        with TemporaryDirectory() as tmp, patch.object(sys, "platform", "darwin"):
            with patch.dict(os.environ, {"PLAYWRIGHT_BROWSERS_PATH": tmp}, clear=True):
                with self.assertRaisesRegex(RuntimeError, "Install Playwright"):
                    browser_executable()
                desktop_browser = Path(tmp) / "Google Chrome"
                desktop_browser.touch(mode=0o700)
                os.environ["CHROME"] = str(desktop_browser)
                with self.assertRaisesRegex(RuntimeError, "chrome-headless-shell"):
                    browser_executable()
                shell = Path(tmp) / "chrome-headless-shell"
                shell.touch(mode=0o700)
                os.environ["CHROME"] = str(shell)
                self.assertEqual(browser_executable(), str(shell))

    def test_renderer_crash_stops_before_second_viewport(self):
        module = runpy.run_path(str(EXPERIMENTS / "public_probes/brief.py"))
        with TemporaryDirectory() as tmp:
            job = Path(tmp)
            (job / "brief.html").write_text("<p>test</p>")
            with patch.dict(
                module["browser"].__globals__, browser_executable=lambda: "shell"
            ):
                with patch(
                    "subprocess.run",
                    side_effect=subprocess.CalledProcessError(-6, "shell"),
                ) as launch:
                    with self.assertRaisesRegex(RuntimeError, "Renderer failed"):
                        module["grade"](job)
                    launch.assert_called_once()

    def test_chart_capture_fits_each_rendered_height(self):
        module = runpy.run_path(str(EXPERIMENTS / "public_probes/visual_explainer.py"))
        shots = []

        def browser(job, name, width, script="", shot=None, height=None):
            if shot is None:
                return {480: 460, 960: 920}[width]
            shots.append((width, height))
            return True

        with patch.dict(module["render"].__globals__, browser=browser):
            module["render"](Path("."), Path("."))
        self.assertEqual(shots, [(480, 700), (960, 920)])

    def test_registered_fixtures_and_decisions(self):
        record = json.loads((EXPERIMENTS / "public-skills.json").read_text())
        self.assertEqual(len(record["skills"]), 16)
        ids = set()
        for name, item in record["skills"].items():
            with self.subTest(skill=name):
                module = runpy.run_path(str(EXPERIMENTS / item["fixture"]))
                spec = {
                    "task": module["TASK"],
                    "probes": module["PROBES"],
                    "judge": module["JUDGE"],
                    "fixture": {k: digest(v) for k, v in module["FILES"].items()},
                }
                self.assertEqual(
                    digest(json.dumps(spec, sort_keys=True)), item["spec_sha256"]
                )
                rows = item["trials"]
                ids.update(t["id"] for t in rows)
                self.assertEqual(
                    decide(rows), (item["medians"], item["bundle"], item["restore"])
                )
                self.assertEqual(
                    decide(rows, probes_only=True)[0], item["probe_medians"]
                )
        self.assertEqual(len(ids), 144)

    def test_portable_positive_and_negative_controls(self):
        external = {
            "brief",
            "design_loop",
            "visual_explainer",
            "statechart",
            "uv_python",
            "just",
        }
        # The retirement probe's crash driver limits file size with the POSIX-only `resource` module.
        posix_only = {"wcygan_mode"}
        for path in sorted((EXPERIMENTS / "public_probes").glob("*.py")):
            if path.stem in external:
                continue
            with self.subTest(task=path.stem):
                if os.name != "posix" and path.stem in posix_only:
                    self.skipTest("the probe's crash driver needs the POSIX resource module")
                subprocess.run([sys.executable, path], timeout=90, check=True)

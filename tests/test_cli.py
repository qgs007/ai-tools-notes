from __future__ import annotations

import os
from pathlib import Path
import subprocess
import sys
import unittest

REPO_ROOT = Path(__file__).resolve().parent.parent


class TestUnifiedCLI(unittest.TestCase):
    def _run(self, *args: str) -> subprocess.CompletedProcess[str]:
        env = dict(os.environ)
        env["PYTHONUTF8"] = "1"
        env["PYTHONIOENCODING"] = "utf-8"
        return subprocess.run(
            [sys.executable, "-m", "aitools", *args],
            cwd=str(REPO_ROOT),
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )

    def test_list_command(self):
        res = self._run("list")
        self.assertEqual(res.returncode, 0, msg=res.stderr)
        self.assertIn("ctx", res.stdout)
        self.assertIn("card", res.stdout)
        self.assertIn("srt", res.stdout)

    def test_ctx_stats_only(self):
        res = self._run("ctx", "examples", "--stats-only", "--budget", "5000")
        self.assertEqual(res.returncode, 0, msg=res.stderr)
        self.assertIn("Context Pack Summary", res.stdout)

    def test_srt_check(self):
        res = self._run("srt", "check", "examples/sample_en.srt")
        self.assertEqual(res.returncode, 0, msg=res.stderr)
        self.assertIn("cues", res.stdout.lower())

    def test_card_help(self):
        res = self._run("card", "--help")
        self.assertEqual(res.returncode, 0, msg=res.stderr)
        self.assertIn("--port", res.stdout)

    def test_wf_command(self):
        res = self._run("wf")
        self.assertEqual(res.returncode, 0, msg=res.stderr)
        self.assertIn("qwen-image-t2i.json", res.stdout)
        self.assertIn("qwen-prompt-wan21-t2v.json", res.stdout)
        self.assertIn("Total: 13 workflow JSON file(s)", res.stdout)

    def test_stats_command(self):
        res = self._run("stats", "examples", "--todos")
        self.assertEqual(res.returncode, 0, msg=res.stderr)
        self.assertIn("Code Metrics Summary", res.stdout)

    def test_cfg_command(self):
        res = self._run("cfg", "convert", "pyproject.toml", "--to", "json")
        self.assertEqual(res.returncode, 0, msg=res.stderr)
        self.assertIn('"name": "ai-tools-notes"', res.stdout)

    def test_rel_command(self):
        res = self._run("rel", "changelog", "--from-file", "examples/sample_commits.txt", "--version", "v1.1.0")
        self.assertEqual(res.returncode, 0, msg=res.stderr)
        self.assertIn("## v1.1.0", res.stdout)
        self.assertIn("### Breaking Changes", res.stdout)


if __name__ == "__main__":
    unittest.main()

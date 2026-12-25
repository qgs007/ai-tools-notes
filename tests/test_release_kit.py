from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest

REPO_ROOT = Path(__file__).resolve().parent.parent
TOOL_PATH = REPO_ROOT / "tools" / "06-git-release-kit" / "release_kit.py"


def _load():
    spec = importlib.util.spec_from_file_location("test_release_kit_mod", TOOL_PATH)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["test_release_kit_mod"] = mod
    spec.loader.exec_module(mod)
    return mod


release_kit = _load()


class TestReleaseKit(unittest.TestCase):
    def test_parse_and_lint_commits(self):
        c1 = release_kit.parse_commit("feat(cli): add stats command")
        self.assertTrue(c1.valid)
        self.assertEqual(c1.commit_type, "feat")
        self.assertEqual(c1.scope, "cli")
        self.assertFalse(c1.breaking)

        c2 = release_kit.parse_commit("feat(api)!: change response schema")
        self.assertTrue(c2.valid)
        self.assertTrue(c2.breaking)

        c3 = release_kit.parse_commit("Updated readme stuff")
        self.assertFalse(c3.valid)

        self.assertEqual(release_kit.main(["lint-msg", str(REPO_ROOT / "examples" / "sample_commits.txt"), "--file"]), 0)
        self.assertEqual(release_kit.main(["lint-msg", "bad commit header"]), 1)

    def test_changelog_grouping(self):
        lines = [
            "feat(cli): add stats",
            "fix(cfg): preserve comments",
            "perf(ctx): faster walk",
            "docs: update readme",
            "feat!: breaking change",
        ]
        md = release_kit.render_changelog(lines, version="v2.0.0", release_date="2026-12-25")
        self.assertIn("## v2.0.0 (2026-12-25)", md)
        self.assertIn("### Breaking Changes", md)
        self.assertIn("### Features", md)
        self.assertIn("### Bug Fixes", md)
        self.assertIn("### Performance", md)
        self.assertIn("### Documentation", md)

    def test_semver_bump_and_file_apply(self):
        self.assertEqual(release_kit.bump_semver("v1.2.3", "patch"), "v1.2.4")
        self.assertEqual(release_kit.bump_semver("v1.2.3", "minor"), "v1.3.0")
        self.assertEqual(release_kit.bump_semver("v1.2.3", "major"), "v2.0.0")

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            pyproj = root / "pyproject.toml"
            pyproj.write_text('[project]\nname = "demo"\nversion = "1.0.0"\n', encoding="utf-8")
            self.assertEqual(release_kit.main(["bump", "--file", str(pyproj), "--level", "minor", "--apply"]), 0)
            self.assertEqual(release_kit.read_version_from_file(pyproj), "1.1.0")

            pkg = root / "package.json"
            pkg.write_text(json.dumps({"name": "demo", "version": "0.2.0"}), encoding="utf-8")
            self.assertEqual(release_kit.main(["bump", "--file", str(pkg), "--level", "patch", "--apply"]), 0)
            self.assertEqual(release_kit.read_version_from_file(pkg), "0.2.1")

            init_py = root / "__init__.py"
            init_py.write_text('__version__ = "1.0.0"\n', encoding="utf-8")
            self.assertEqual(
                release_kit.main([
                    "bump",
                    "--file",
                    str(init_py),
                    "--level",
                    "auto",
                    "--commits",
                    str(REPO_ROOT / "examples" / "sample_commits.txt"),
                    "--apply",
                ]),
                0,
            )
            self.assertEqual(release_kit.read_version_from_file(init_py), "2.0.0")


if __name__ == "__main__":
    unittest.main()

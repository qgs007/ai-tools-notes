from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest

REPO_ROOT = Path(__file__).resolve().parent.parent
TOOL_PATH = REPO_ROOT / "tools" / "05-config-toolkit" / "cfgkit.py"


def _load():
    spec = importlib.util.spec_from_file_location("test_cfgkit_mod", TOOL_PATH)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["test_cfgkit_mod"] = mod
    spec.loader.exec_module(mod)
    return mod


cfgkit = _load()


class TestCfgkit(unittest.TestCase):
    def test_toml_fallback_parser(self):
        sample = (
            '# Top comment\n'
            'title = "demo"\n'
            'enabled = true\n'
            '[project]\n'
            'name = "ai-tools"\n'
            'port = 8080\n'
            'ratio = 1.5\n'
            'tags = [\n'
            '  "cli",\n'
            '  "zero-dep",\n'
            ']\n'
            '[project.db]\n'
            'host = "localhost"\n'
        )
        parsed = cfgkit._parse_toml_fallback(sample)
        self.assertEqual(parsed["title"], "demo")
        self.assertTrue(parsed["enabled"])
        self.assertEqual(parsed["project"]["name"], "ai-tools")
        self.assertEqual(parsed["project"]["port"], 8080)
        self.assertEqual(parsed["project"]["ratio"], 1.5)
        self.assertEqual(parsed["project"]["tags"], ["cli", "zero-dep"])
        self.assertEqual(parsed["project"]["db"]["host"], "localhost")

    def test_deep_diff_configs(self):
        a = {"app": {"name": "demo", "port": 8080}, "debug": True}
        b = {"app": {"name": "demo", "port": 9090}, "mode": "prod"}
        d = cfgkit.diff_configs(a, b)
        self.assertEqual(d["added"], {"mode": "prod"})
        self.assertEqual(d["removed"], {"debug": True})
        self.assertEqual(d["changed"], {"app.port": {"from": 8080, "to": 9090}})

    def test_env_template_and_check(self):
        raw_env = (
            "# Service settings\n"
            "APP_ENV=development\n"
            "APP_PORT=8080\n"
            "PUBLIC_URL=https://example.com\n"
            "SERVICE_" + "SECRET=placeholder_value_for_test\n"
            "DB_URL=postgres://user:pass@localhost:5432/app\n"
        )
        tmpl = cfgkit.generate_env_template(raw_env)
        self.assertIn("# Service settings", tmpl)
        self.assertIn("APP_ENV=development", tmpl)
        self.assertIn("APP_PORT=8080", tmpl)
        self.assertIn("PUBLIC_URL=https://example.com", tmpl)
        self.assertNotIn("placeholder_value_for_test", tmpl)
        self.assertIn("SERVICE_SECRET=<YOUR_SERVICE_SECRET>", tmpl)
        self.assertIn("DB_URL=<YOUR_DB_URL>", tmpl)

        rep = cfgkit.check_env_against_example(
            {"APP_ENV": "prod", "APP_PORT": "", "EXTRA_FLAG": "1"},
            {"APP_ENV": "dev", "APP_PORT": "8080", "API_SECRET": "<YOUR_API_SECRET>"},
        )
        self.assertEqual(rep["missing"], ["API_SECRET"])
        self.assertEqual(rep["empty"], ["APP_PORT"])
        self.assertEqual(rep["extra"], ["EXTRA_FLAG"])

    def test_convert_and_format_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            src = root / "config.toml"
            out_json = root / "config.json"
            src.write_text('[app]\nname = "tool"\nport = 3000\n', encoding="utf-8")
            self.assertEqual(cfgkit.main(["convert", str(src), "-o", str(out_json), "--to", "json"]), 0)
            parsed = json.loads(out_json.read_text(encoding="utf-8"))
            self.assertEqual(parsed, {"app": {"name": "tool", "port": 3000}})

            bad_json = root / "bad.json"
            bad_json.write_text("{bad", encoding="utf-8")
            self.assertEqual(cfgkit.main(["format", str(bad_json)]), 1)

            good_json = root / "good.json"
            good_json.write_text('{"b":1,"a":2}', encoding="utf-8")
            self.assertEqual(cfgkit.main(["format", str(good_json), "--sort-keys", "--in-place"]), 0)
            self.assertEqual(good_json.read_text(encoding="utf-8"), '{\n  "a": 2,\n  "b": 1\n}\n')


if __name__ == "__main__":
    unittest.main()

from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest

REPO_ROOT = Path(__file__).resolve().parent.parent
CTXPACK_PATH = REPO_ROOT / "tools" / "ctxpack" / "ctxpack.py"


def _load_ctxpack():
    spec = importlib.util.spec_from_file_location("test_ctxpack_mod", CTXPACK_PATH)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["test_ctxpack_mod"] = mod
    spec.loader.exec_module(mod)
    return mod


ctxpack = _load_ctxpack()


class TestCtxpack(unittest.TestCase):
    def test_estimate_tokens_ascii_and_cjk(self):
        self.assertEqual(ctxpack.estimate_tokens(""), 0)
        ascii_tok = ctxpack.estimate_tokens("a" * 40)
        cjk_tok = ctxpack.estimate_tokens("\u4e00" * 15)
        self.assertEqual(ascii_tok, 10)
        self.assertEqual(cjk_tok, 10)

    def test_secret_redaction_dynamic_samples(self):
        # Construct synthetic secrets dynamically to avoid literal secret strings in source.
        gh_fake = "gh" + "p_" + ("A1b2C3d4" * 4)
        oai_fake = "s" + "k-" + ("xY9z8W7v" * 4)
        aws_fake = "AK" + "IA" + "0123456789ABCDEF"
        pem_fake = (
            "-----BEGIN "
            + "RSA PRIVATE KEY-----\n"
            + "MIIEfakebody\n"
            + "-----END "
            + "RSA PRIVATE KEY-----"
        )
        generic_line = "MY_SERVICE_" + "API_KEY = 'supersecretvalue123'"
        sample = "\n".join([gh_fake, oai_fake, aws_fake, pem_fake, generic_line])

        redacted, findings = ctxpack.redact_secrets(sample, "config.py")
        self.assertNotIn(gh_fake, redacted)
        self.assertNotIn(oai_fake, redacted)
        self.assertNotIn(aws_fake, redacted)
        self.assertNotIn("MIIEfakebody", redacted)
        self.assertNotIn("supersecretvalue123", redacted)
        self.assertIn("MY_SERVICE_API_KEY = '[REDACTED:generic_secret]'", redacted)
        rules = {f.rule for f in findings}
        self.assertTrue({"github_token", "openai_key", "aws_access_key", "pem_private_key", "generic_secret"}.issubset(rules))

    def test_pack_directory_gitignore_binary_and_formats(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".gitignore").write_text("*.log\nignored_dir/\n", encoding="utf-8")
            (root / "app.py").write_text("print('hello world')\n", encoding="utf-8")
            (root / "debug.log").write_text("ignored log\n", encoding="utf-8")
            (root / "ignored_dir").mkdir()
            (root / "ignored_dir" / "secret.txt").write_text("skip me\n", encoding="utf-8")
            (root / "binary.dat").write_bytes(b"abc\x00def")
            (root / "package-lock.json").write_text('{"lock": true}', encoding="utf-8")

            secret_val = "s" + "k-" + ("Q1w2E3r4" * 4)
            (root / "notes.md").write_text(f"token: {secret_val}\nextra notes\n", encoding="utf-8")

            result = ctxpack.pack_directory(root)
            paths = {e.rel_path for e in result.files}
            self.assertIn("app.py", paths)
            self.assertIn("notes.md", paths)
            self.assertNotIn("debug.log", paths)
            self.assertNotIn("ignored_dir/secret.txt", paths)
            self.assertNotIn("binary.dat", paths)
            self.assertNotIn("package-lock.json", paths)

            md = ctxpack.format_markdown(result)
            self.assertIn("## Directory Tree", md)
            self.assertNotIn(secret_val, md)
            self.assertIn("[REDACTED:openai_key]", md)

            xml_out = ctxpack.format_xml(result)
            self.assertIn("<repository ", xml_out)
            self.assertNotIn(secret_val, xml_out)

            parsed_json = json.loads(ctxpack.format_json(result))
            self.assertEqual(parsed_json["root_name"], root.name)
            self.assertEqual(len(parsed_json["redactions"]), 1)

            stats = ctxpack.format_stats_table(result, budget=100)
            self.assertIn("Token budget", stats)

            html_rep = ctxpack.format_html_report(result)
            self.assertIn("<!DOCTYPE html>", html_rep)
            self.assertIn("Directory Token Breakdown", html_rep)

    def test_cli_stats_only_and_html_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            report_path = Path(tmp) / "report.html"
            rc = ctxpack.main([str(REPO_ROOT / "examples"), "--stats-only", "--html-report", str(report_path)])
            self.assertEqual(rc, 0)
            self.assertTrue(report_path.is_file())
            self.assertIn("sample_code.py", report_path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()

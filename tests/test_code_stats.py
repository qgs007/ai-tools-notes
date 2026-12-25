from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest

REPO_ROOT = Path(__file__).resolve().parent.parent
TOOL_PATH = REPO_ROOT / "tools" / "04-code-metrics" / "code_stats.py"


def _load():
    spec = importlib.util.spec_from_file_location("test_code_stats_mod", TOOL_PATH)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["test_code_stats_mod"] = mod
    spec.loader.exec_module(mod)
    return mod


code_stats = _load()


class TestCodeStats(unittest.TestCase):
    def test_count_lines_python_and_js(self):
        py_src = "# header\n\ndef add(a, b):\n    return a + b\n"
        self.assertEqual(code_stats.count_lines(py_src, "#", None), (4, 2, 1, 1))

        js_src = "/* block\ncomment */\n// line\nconst x = 1;\n\n"
        self.assertEqual(code_stats.count_lines(js_src, "//", ("/*", "*/")), (5, 1, 3, 1))

    def test_analyze_python_complexity_and_markers(self):
        src = (
            "# TODO: simplify this function\n"
            "def complex_fn(a, b, c, d, e, f, g):\n"
            "    if a:\n"
            "        if b:\n"
            "            if c and d:\n"
            "                return 1\n"
            "    for x in range(3):\n"
            "        if x > 1:\n"
            "            # FIXME: magic number\n"
            "            return x\n"
            "    return 0\n"
        )
        findings = code_stats.analyze_python_file(src, "sample.py", max_complexity=5, max_func_lines=60, max_args=6)
        self.assertEqual(len(findings), 1)
        f = findings[0]
        self.assertEqual(f.name, "complex_fn")
        self.assertGreater(f.complexity, 5)
        self.assertEqual(f.args_count, 7)

        markers = code_stats.scan_markers(src, "sample.py")
        self.assertEqual([m.tag for m in markers], ["TODO", "FIXME"])

    def test_directory_gitignore_and_fail_exit_code(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".gitignore").write_text("ignored.py\n", encoding="utf-8")
            (root / "ignored.py").write_text("print('skip')\n", encoding="utf-8")
            (root / "main.py").write_text(
                "def tricky(a, b, c, d, e):\n"
                "    if a and b:\n"
                "        return 1\n"
                "    return 2\n",
                encoding="utf-8",
            )
            res = code_stats.analyze_directory(root, max_complexity=2, max_args=3)
            self.assertEqual(res.total_files, 1)
            self.assertTrue(len(res.complexity_findings) == 1)
            md = code_stats.format_markdown(res, show_complexity=True, show_todos=True)
            self.assertIn("Code Metrics Report", md)
            self.assertIn("tricky()", md)

            rc = code_stats.main([str(root), "--max-complexity", "2", "--fail-on-complexity", "--format", "json"])
            self.assertEqual(rc, 1)


if __name__ == "__main__":
    unittest.main()

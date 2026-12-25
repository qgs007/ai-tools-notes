from __future__ import annotations

import importlib.util
from pathlib import Path
import sys
import tempfile
import unittest

REPO_ROOT = Path(__file__).resolve().parent.parent
SRT_PATH = REPO_ROOT / "tools" / "03-subtitle-studio" / "srt_studio.py"


def _load_srt():
    spec = importlib.util.spec_from_file_location("test_srt_mod", SRT_PATH)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["test_srt_mod"] = mod
    spec.loader.exec_module(mod)
    return mod


srt = _load_srt()


class TestSrtStudio(unittest.TestCase):
    def test_srt_vtt_ass_roundtrip(self):
        cues = [
            srt.Cue(1, 500, 2500, "Hello world."),
            srt.Cue(2, 2700, 5200, "Second line\nNext part"),
        ]
        srt_text = srt.format_srt(cues)
        self.assertEqual(len(srt.parse_srt(srt_text)), 2)

        vtt_text = srt.format_vtt(cues)
        self.assertTrue(vtt_text.startswith("WEBVTT"))
        parsed_vtt = srt.parse_vtt(vtt_text)
        self.assertEqual(parsed_vtt[0].start_ms, 500)
        self.assertEqual(parsed_vtt[1].text, "Second line\nNext part")

        ass_text = srt.format_ass(cues, bilingual=True)
        self.assertIn("[V4+ Styles]", ass_text)
        parsed_ass = srt.parse_ass(ass_text)
        self.assertEqual(len(parsed_ass), 2)
        self.assertEqual(parsed_ass[0].start_ms, 500)

    def test_split_long_cues(self):
        long_cue = srt.Cue(
            1,
            0,
            6000,
            "This is a long sentence, with natural punctuation; and it should split cleanly into smaller readable parts.",
        )
        split = srt.split_long_cues([long_cue], max_chars=40)
        self.assertGreaterEqual(len(split), 3)
        self.assertEqual(split[0].start_ms, 0)
        self.assertEqual(split[-1].end_ms, 6000)
        for c in split:
            self.assertLessEqual(len(c.text), 40)
            self.assertLess(c.start_ms, c.end_ms)

    def test_shift_and_speed_clamping(self):
        cues = [srt.Cue(1, 500, 1500, "A"), srt.Cue(2, 2000, 4000, "B")]
        shifted = srt.shift_cues(cues, offset_ms=-1000, speed=1.0)
        self.assertEqual(shifted[0].start_ms, 0)
        self.assertEqual(shifted[0].end_ms, 500)
        self.assertEqual(shifted[1].start_ms, 1000)

        scaled = srt.shift_cues(cues, offset_ms=0, speed=2.0)
        self.assertEqual(scaled[0].start_ms, 1000)
        self.assertEqual(scaled[0].end_ms, 3000)

    def test_merge_bilingual(self):
        en = srt.load_subtitles(REPO_ROOT / "examples" / "sample_en.srt")
        zh = srt.load_subtitles(REPO_ROOT / "examples" / "sample_zh.srt")
        merged = srt.merge_bilingual(en, zh, order="primary-top")
        self.assertEqual(len(merged), len(en))
        self.assertIn("\n", merged[0].text)
        self.assertTrue(merged[0].text.startswith("Welcome"))
        self.assertIn("欢迎使用", merged[0].text)

    def test_check_cues_all_rules(self):
        cues = [
            srt.Cue(1, 1000, 1000, "Zero duration"),
            srt.Cue(2, 900, 1100, "Way too fast and overlaps previous cue with forbidden word"),
            srt.Cue(3, 1200, 10000, "Line too long " * 5),
        ]
        issues = srt.check_cues(cues, max_cps=15.0, max_line_chars=40, blocklist=["forbidden"])
        codes = {i.code for i in issues}
        self.assertIn("negative_duration", codes)
        self.assertIn("overlap", codes)
        self.assertIn("too_short", codes)
        self.assertIn("too_long", codes)
        self.assertIn("high_cps", codes)
        self.assertIn("line_too_long", codes)
        self.assertIn("blocklist_match", codes)

    def test_preview_html_generation(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "preview.html"
            rc = srt.main(["preview", str(REPO_ROOT / "examples" / "sample_en.srt"), "-o", str(out)])
            self.assertEqual(rc, 0)
            content = out.read_text(encoding="utf-8")
            self.assertIn("<!DOCTYPE html>", content)
            self.assertIn("Total Cues", content)
            self.assertIn("Welcome to the zero-dependency AI toolkit.", content)


if __name__ == "__main__":
    unittest.main()

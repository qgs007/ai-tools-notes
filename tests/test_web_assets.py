from __future__ import annotations

from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parent.parent
CARD_DIR = REPO_ROOT / "tools" / "02-visual-cards"


class TestWebAssets(unittest.TestCase):
    def test_files_exist_and_link_cleanly(self):
        html_path = CARD_DIR / "index.html"
        css_path = CARD_DIR / "styles.css"
        js_path = CARD_DIR / "app.js"
        self.assertTrue(html_path.is_file())
        self.assertTrue(css_path.is_file())
        self.assertTrue(js_path.is_file())

        html = html_path.read_text(encoding="utf-8")
        css = css_path.read_text(encoding="utf-8")
        js = js_path.read_text(encoding="utf-8")

        self.assertIn('href="styles.css"', html)
        self.assertIn('src="app.js"', html)
        self.assertNotIn("<foreignObject", js)

        # Ensure zero external CDN dependencies across all web assets.
        combined = "\n".join([html, css, js]).lower()
        for banned in ("https://cdn", "http://cdn", "unpkg.com", "jsdelivr.net", "fonts.googleapis.com"):
            self.assertNotIn(banned, combined, f"Found external CDN reference: {banned}")

        # Verify 3 modes, bilingual toggle, 8 themes, and SVG/PNG export hooks.
        for mode in ('data-mode="code"', 'data-mode="chat"', 'data-mode="markdown"'):
            self.assertIn(mode, html)
        self.assertIn('data-lang="zh"', html)
        self.assertIn('data-lang="en"', html)
        self.assertIn("exportSvg", js)
        self.assertIn("exportPng", js)
        self.assertIn("renderCardSVG", js)
        for theme_id in (
            "midnight-aurora",
            "sunset-coral",
            "emerald-glass",
            "obsidian-minimal",
            "ocean-breeze",
            "warm-paper",
            "cyber-indigo",
            "rose-dusk",
        ):
            self.assertIn(theme_id, js)


if __name__ == "__main__":
    unittest.main()

# 02 — Visual Cards Studio (`tools/02-visual-cards`)

100% client-side, privacy-first card generator for **Code snippets**, **AI Chat transcripts**, and **Markdown notes**. No backend, no build step, no external CDN.

100% 浏览器本地运行的视觉卡片生成器，支持**代码卡片**、**AI 对话卡片**和**Markdown 知识卡片**。无需安装、无需上传服务器、不依赖任何外部 CDN。

## Live Demo / 在线使用

- GitHub Pages: **https://qgs007.github.io/ai-tools-notes/** (auto-deployed via `.github/workflows/pages.yml`)
- Local open: Double-click `index.html` directly, or run:

```bash
python -m aitools card --open
```

## Features / 核心功能

- **3 Card Modes**:
  1. **Code**: Lightweight local syntax highlighter for Python, JS/TS, Go, Rust, Bash, JSON, SQL, and HTML/CSS.
  2. **AI Chat**: Parses `User:` / `AI:` (or `用户:` / `助手:`) multi-turn blocks into clean chat bubbles.
  3. **Markdown**: Renders `#` / `##` headings, `-` bullet lists, `>` blockquotes, `**bold**`, and `` `inline code` ``.
- **8 Curated Themes**: Aurora, Sunset, Emerald, Obsidian, Ocean, Paper (light), Cyber, and Rose.
- **Aspect & Styling Controls**: Auto / `1:1` / `3:4` / `16:9`, macOS / Minimal / Borderless chrome, title, watermark, padding, font size, corner radius, line numbers.
- **Pure SVG + 2× PNG Export**: Single `renderCardSVG()` pipeline using pure SVG primitives (never `<foreignObject>`), so both `.svg` and high-DPI `.png` exports work offline without canvas tainting.
- **Bilingual UI**: Switch between **EN** and **中文** with one click.

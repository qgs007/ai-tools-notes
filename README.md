# ai-tools-notes

[![CI](https://github.com/qgs007/ai-tools-notes/actions/workflows/ci.yml/badge.svg)](https://github.com/qgs007/ai-tools-notes/actions/workflows/ci.yml)
[![Pages](https://github.com/qgs007/ai-tools-notes/actions/workflows/pages.yml/badge.svg)](https://qgs007.github.io/ai-tools-notes/)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/downloads/)
[![Zero Dependencies](https://img.shields.io/badge/dependencies-0-brightgreen.svg)](#)
[![License: MIT](https://img.shields.io/badge/license-MIT-yellow.svg)](LICENSE)

**English** | [简体中文](README.zh-CN.md)

A **zero-dependency, privacy-first** collection of practical tools and workflows for AI engineers, developers, and content creators. Run every tool locally — no external packages, no cloud uploads, no CDN tracking.

---

## Tool Categories

### AI & Creator Tools

| # | Category | What it solves | Entry | Docs |
| - | -------- | -------------- | ----- | ---- |
| **01** | **AI Context Packer (`ctxpack`)** | Pack a codebase into LLM-ready Markdown/XML/JSON, estimate CJK-aware token budgets, and auto-redact leaked secrets | `python -m aitools ctx` | [README](tools/01-ai-context/README.md) |
| **02** | **Visual Cards Studio (Web)** | Turn code snippets, AI chat transcripts, or Markdown notes into crisp SVG / 2× PNG cards completely offline | [Live Studio](https://qgs007.github.io/ai-tools-notes/) / `aitools card` | [README](tools/02-visual-cards/README.md) |
| **03** | **Smart Subtitle Studio (`srt_studio`)** | Convert SRT/VTT/ASS, smart-split long lines, shift/scale timing, merge bilingual tracks, run QA checks, and preview in HTML | `python -m aitools srt` | [README](tools/03-subtitle-studio/README.md) |

### Code & Developer Tools

| # | Category | What it solves | Entry | Docs |
| - | -------- | -------------- | ----- | ---- |
| **04** | **Code Metrics (`code_stats`)** | Multi-language LOC counter, Python AST complexity/length/args analyzer, and `TODO`/`FIXME` tech-debt scanner | `python -m aitools stats` | [README](tools/04-code-metrics/README.md) |
| **05** | **Config & `.env` Toolkit (`cfgkit`)** | Deep diff JSON/`.env`/INI/TOML, sanitize `.env.example`, check missing keys, convert formats, and validate/format JSON | `python -m aitools cfg` | [README](tools/05-config-toolkit/README.md) |
| **06** | **Git & Release Kit (`release_kit`)** | Lint Conventional Commits, generate grouped Markdown changelogs, and bump SemVer in `pyproject.toml`/`package.json`/`__init__.py` | `python -m aitools rel` | [README](tools/06-git-release-kit/README.md) |

### ComfyUI Workflows

| # | Category | What it solves | Entry | Docs |
| - | -------- | -------------- | ----- | ---- |
| **WF** | **ComfyUI Workflows (12+)** | Ready-to-load workflows for **Video** (Qwen/Wan2.1 T2V, I2V, FLF2V, LTX-Video), **T2I** (Qwen-Image, Flux.1, SDXL Refiner), **I2I** (Qwen-Image-Edit, Img2Img, Inpaint), and **Upscale / ControlNet** + original `workflow.json` | `python -m aitools wf` | [README](workflows/README.md) |

---

## 30-Second Quick Start

```bash
git clone https://github.com/qgs007/ai-tools-notes.git
cd ai-tools-notes

# List all categorized tools and workflows
python -m aitools list

# 01 — Inspect token budget of any repo (redacts secrets by default)
python -m aitools ctx . --stats-only --budget 128000
python -m aitools ctx . -f markdown -o context.md --html-report report.html

# 02 — Launch the offline Visual Cards Studio in your browser
python -m aitools card --open

# 03 — Check, merge, and preview bilingual subtitles
python -m aitools srt check examples/sample_en.srt
python -m aitools srt merge examples/sample_en.srt examples/sample_zh.srt -o bilingual.ass --format ass
python -m aitools srt preview examples/sample_en.srt -o preview.html

# 04 — Code metrics, Python complexity hotspots & TODO scan
python -m aitools stats . --complexity --todos

# 05 — Config diff, .env sanitization & format conversion
python -m aitools cfg env-template .env -o .env.example
python -m aitools cfg convert pyproject.toml --to json

# 06 — Lint commits, build changelog & calculate next SemVer
python -m aitools rel lint-msg examples/sample_commits.txt --file
python -m aitools rel changelog --from-file examples/sample_commits.txt --version v1.1.0

# WF — List all categorized ComfyUI workflows
python -m aitools wf
```

> Want the `aitools` command globally? Install in editable mode with zero extra packages:
> `pip install -e .`

---

## Repository Structure

```text
ai-tools-notes/
├── aitools/                     # Unified CLI (`python -m aitools`)
├── tools/
│   ├── 01-ai-context/           # Context packer, token analyzer & secret redactor
│   ├── 02-visual-cards/         # Zero-CDN Code / AI Chat / Markdown card studio (GitHub Pages)
│   ├── 03-subtitle-studio/      # SRT / VTT / ASS converter, splitter, syncer, merger & QA
│   ├── 04-code-metrics/         # LOC counter, Python AST complexity & TODO/FIXME scanner
│   ├── 05-config-toolkit/       # JSON / .env / INI / TOML diff, template, check & convert
│   └── 06-git-release-kit/      # Conventional Commits linter, changelog & SemVer bumper
├── workflows/                   # 12 categorized ComfyUI workflows (video, T2I, I2I, upscale/control)
├── examples/                    # Safe demo code, configs, commits & bilingual subtitle samples
├── tests/                       # Stdlib unittest suite (CI on Linux & Windows)
├── workflow.json                # Original ComfyUI SDXL portrait workflow
└── .github/workflows/           # Automated CI & GitHub Pages deployment
```

---

## Why This Toolkit?

| Concern | Typical Tooling | `ai-tools-notes` |
| ------- | --------------- | ---------------- |
| Installation | Heavy npm/pip dependency trees | **Zero runtime dependencies** (Python stdlib / static HTML) |
| Privacy | Uploads code or snippets to remote SaaS | **100% local execution** + default secret redaction |
| Offline / Air-gapped | Breaks when CDN or API is down | **Pure SVG + local scripts**, works offline |
| Maintainability | Monolithic scripts | **Clean numbered categories**, unit tests & CI matrix |

---

## Preserved Workflow (`workflow.json`)

The original ComfyUI SDXL portrait generation workflow (`sd_xl_base_1.0.safetensors`, `dpmpp_2m` + `karras`, 1024×1024) remains verbatim at [`workflow.json`](workflow.json). See [`workflows/README.md`](workflows/README.md) for usage notes.

## Testing

```bash
python -m unittest discover -s tests -v
```

## Contributing & Security

- Contributions welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md).
- For privacy/security details, see [SECURITY.md](SECURITY.md).

## License

[MIT](LICENSE) © 2026 qgs007

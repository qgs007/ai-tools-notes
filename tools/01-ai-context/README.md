# 01 — AI Context Packer & Secret Redactor (`ctxpack`)

Zero-dependency Python CLI to pack local codebases into LLM-ready Markdown, XML, or JSON while estimating token usage and automatically redacting common secrets.

零依赖 Python 命令行工具：按 `.gitignore` 规则扫描本地项目、生成目录树、估算 Token 占用（支持中文/CJK 加权）、自动脱敏常见密钥，并导出 Markdown / XML / JSON 及离线 HTML 报告。

## Features / 核心功能

- **Zero dependencies**: Python 3.10+ standard library only.
- **Smart ignore**: Respects `.gitignore`, skips build/cache dirs, lockfiles, binaries, and oversized files (`--max-file-kb`).
- **CJK-aware token estimation**: Weighs CJK characters at ~1.5 chars/token and ASCII at ~4 chars/token.
- **Automatic secret redaction** (on by default): Replaces common private keys, cloud/API tokens, and credential assignments with `[REDACTED:<rule>]`.
- **Multiple outputs**: `markdown`, `xml`, `json`, CLI budget summary (`--stats-only --budget 128000`), and offline dark-mode HTML dashboard (`--html-report`).

## Quick Start / 快速上手

```bash
# 1. Inspect token budget only (不输出全文，只看 Token 占比)
python tools/01-ai-context/ctxpack.py . --stats-only --budget 128000

# 2. Pack into Markdown with secret redaction
python tools/01-ai-context/ctxpack.py . -f markdown -o context.md --stats

# 3. Export Claude-friendly XML + filter files
python tools/01-ai-context/ctxpack.py . -f xml --include "*.py" --exclude "tests/*" -o context.xml

# 4. Generate offline visual HTML report
python tools/01-ai-context/ctxpack.py . --stats-only --html-report report.html

# Or via the unified CLI:
python -m aitools ctx . --stats-only --budget 128000
```

## CLI Options / 参数说明

| Flag | Description |
| ---- | ----------- |
| `path` | Directory or single file to scan (default: `.`) |
| `-f, --format` | `markdown` (default), `xml`, or `json` |
| `-o, --output` | Write output to a file path |
| `--stats` | Print token breakdown to stderr |
| `--stats-only` | Print token breakdown only (no packed file bodies) |
| `--budget` | Show utilization against a token budget |
| `--html-report` | Write a self-contained HTML dashboard |
| `--include` / `--exclude` | Repeatable glob filters |
| `--max-file-kb` | Skip files larger than this size (default: `256`) |
| `--no-redact` | Disable automatic secret redaction |
| `--no-gitignore` | Ignore `.gitignore` rules |
| `--include-lockfiles` | Include lockfiles such as `package-lock.json` |

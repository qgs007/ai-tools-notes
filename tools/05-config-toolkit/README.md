# 05 — Config & `.env` Toolkit (`cfgkit.py`)

Zero-dependency Python CLI for comparing, sanitizing, checking, converting, and formatting configuration files across **JSON**, **`.env`**, **INI/CFG**, and **TOML** (Python 3.10+ compatible via a built-in TOML fallback parser).

零依赖配置与环境变量工具箱：支持 JSON / `.env` / INI / TOML 结构化对比、脱敏生成 `.env.example`、校验缺失环境变量、格式互转以及 JSON 校验美化（兼容 Python 3.10+）。

## Quick Start / 快速上手

```bash
# Structural diff between two config files (even JSON vs TOML)
python -m aitools cfg diff config.dev.json config.prod.json

# Generate a safe .env.example template (sensitive values replaced)
python -m aitools cfg env-template .env -o .env.example

# Verify .env covers all keys from .env.example (use --strict in CI)
python -m aitools cfg env-check .env --example examples/sample.env.example --strict

# Convert between JSON / .env / INI / TOML
python -m aitools cfg convert pyproject.toml -o pyproject.json --to json

# Validate and pretty-print JSON
python -m aitools cfg format workflow.json --indent 2 --sort-keys
```

## Subcommands / 子命令

| Command | Purpose |
| ------- | ------- |
| `diff` | Deep dotted-key comparison (`added`, `removed`, `changed`) |
| `env-template` | Generate `.env.example` while redacting secrets and preserving comments |
| `env-check` | Report `missing`, `empty`, and `extra` keys against a template |
| `convert` | Convert between `json`, `env`, `ini`, and `toml` |
| `format` | Validate and pretty-print JSON with line/column error locations |

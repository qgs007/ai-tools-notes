# 06 — Git & Release Kit (`release_kit.py`)

Zero-dependency Python CLI for validating **Conventional Commits**, generating grouped **Markdown Changelogs**, and computing/applying **SemVer** version bumps across `pyproject.toml`, `package.json`, and Python `__init__.py`.

零依赖 Git 与发版助手：支持 Conventional Commits 规范校验、自动按类型分组生成 Markdown 更新日志（Changelog），以及一键计算/回写 `pyproject.toml`、`package.json` 或 `__init__.py` 的 SemVer 版本号。

## Quick Start / 快速上手

```bash
# Validate a single commit message (or pass --file for a list)
python -m aitools rel lint-msg "feat(cli): add code metrics command"
python -m aitools rel lint-msg examples/sample_commits.txt --file

# Generate grouped Markdown release notes
python -m aitools rel changelog --from-file examples/sample_commits.txt --version v1.1.0

# Infer next SemVer from commits (or explicitly pass --level major|minor|patch)
python -m aitools rel bump --current v1.0.0 --level auto --commits examples/sample_commits.txt
python -m aitools rel bump --file pyproject.toml --level minor --apply
```

## Subcommands / 子命令

| Command | Purpose |
| ------- | ------- |
| `lint-msg` | Validate commit header(s) against Conventional Commits |
| `changelog` | Group commits into Breaking Changes, Features, Bug Fixes, Performance, Refactoring, Docs, Other |
| `bump` | Calculate next SemVer (`major`/`minor`/`patch`/`auto`) and optionally update file (`--apply`) |

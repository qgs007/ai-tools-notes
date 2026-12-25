# 04 — Code Metrics & AST Complexity Analyzer (`code_stats.py`)

Zero-dependency Python CLI to count lines of code across languages, inspect Python function complexity via stdlib `ast`, and scan for `TODO` / `FIXME` / `HACK` / `XXX` tech-debt markers.

零依赖代码统计与质量分析工具：支持多语言代码行/注释行/空行统计（遵循 `.gitignore`）、基于 Python `ast` 的函数圈复杂度/行数/参数检查，以及 `TODO`/`FIXME` 技术债扫描。

## Quick Start / 快速上手

```bash
# Language LOC summary
python -m aitools stats .

# Include Python complexity hotspots and TODO/FIXME markers
python -m aitools stats . --complexity --todos

# Export as Markdown or JSON
python -m aitools stats . --format markdown --complexity
python -m aitools stats . --format json

# Use as a CI quality gate (exits 1 if a function exceeds thresholds)
python -m aitools stats src/ --max-complexity 10 --max-func-lines 50 --fail-on-complexity
```

## CLI Flags / 参数说明

| Flag | Default | Description |
| ---- | ------- | ----------- |
| `path` | `.` | Directory or file to scan |
| `--format` | `table` | Output format: `table`, `markdown`, or `json` |
| `--todos` | off | Show `TODO`/`FIXME`/`HACK`/`XXX` findings |
| `--complexity` | off | Show Python AST complexity hotspots |
| `--max-complexity` | `12` | Cyclomatic complexity threshold |
| `--max-func-lines` | `60` | Function length threshold |
| `--max-args` | `6` | Parameter count threshold (excluding `self`/`cls`) |
| `--fail-on-complexity` | off | Return exit code `1` when hotspots are detected |
| `--no-gitignore` | off | Do not apply `.gitignore` rules |

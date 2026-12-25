#!/usr/bin/env python3
"""Zero-dependency AI context packer, token budget analyzer, and secret redactor.

Scans a local directory (respecting .gitignore), estimates token consumption
with CJK-aware heuristics, automatically redacts common credential patterns,
and exports Markdown, XML, JSON, CLI budget summaries, or an offline HTML report.
"""

from __future__ import annotations

import argparse
from collections import defaultdict
from dataclasses import asdict, dataclass, field
import fnmatch
import html
import json
import os
from pathlib import Path
import re
import sys
from typing import Iterable, Sequence

DEFAULT_IGNORE_DIRS = frozenset(
    {
        ".git",
        ".hg",
        ".svn",
        "node_modules",
        "__pycache__",
        ".venv",
        "venv",
        "env",
        ".env",
        "dist",
        "build",
        ".next",
        ".nuxt",
        ".output",
        ".svelte-kit",
        ".turbo",
        ".cache",
        ".pytest_cache",
        ".mypy_cache",
        ".ruff_cache",
        ".tox",
        "htmlcov",
        "coverage",
        ".idea",
        ".vscode",
        ".vs",
        "target",
        "vendor",
        "bower_components",
    }
)

DEFAULT_IGNORE_FILES = frozenset(
    {
        ".DS_Store",
        "Thumbs.db",
        "desktop.ini",
    }
)

LOCKFILE_NAMES = frozenset(
    {
        "package-lock.json",
        "yarn.lock",
        "pnpm-lock.yaml",
        "poetry.lock",
        "Cargo.lock",
        "Pipfile.lock",
        "composer.lock",
        "Gemfile.lock",
    }
)

LANGUAGE_BY_EXT = {
    ".py": "python",
    ".pyi": "python",
    ".js": "javascript",
    ".mjs": "javascript",
    ".cjs": "javascript",
    ".jsx": "jsx",
    ".ts": "typescript",
    ".mts": "typescript",
    ".cts": "typescript",
    ".tsx": "tsx",
    ".go": "go",
    ".rs": "rust",
    ".java": "java",
    ".kt": "kotlin",
    ".kts": "kotlin",
    ".swift": "swift",
    ".c": "c",
    ".h": "c",
    ".cpp": "cpp",
    ".cc": "cpp",
    ".cxx": "cpp",
    ".hpp": "cpp",
    ".cs": "csharp",
    ".rb": "ruby",
    ".php": "php",
    ".sh": "bash",
    ".bash": "bash",
    ".zsh": "zsh",
    ".ps1": "powershell",
    ".bat": "batch",
    ".cmd": "batch",
    ".sql": "sql",
    ".html": "html",
    ".htm": "html",
    ".css": "css",
    ".scss": "scss",
    ".less": "less",
    ".json": "json",
    ".jsonc": "json",
    ".yaml": "yaml",
    ".yml": "yaml",
    ".toml": "toml",
    ".ini": "ini",
    ".cfg": "ini",
    ".xml": "xml",
    ".svg": "xml",
    ".md": "markdown",
    ".markdown": "markdown",
    ".rst": "rst",
    ".txt": "text",
    ".csv": "csv",
    ".srt": "text",
    ".vtt": "text",
    ".ass": "ini",
    ".dockerfile": "dockerfile",
    ".tf": "hcl",
    ".lua": "lua",
    ".r": "r",
    ".dart": "dart",
    ".vue": "vue",
}

LANGUAGE_BY_NAME = {
    "Dockerfile": "dockerfile",
    "Makefile": "makefile",
    "LICENSE": "text",
    ".gitignore": "text",
    ".editorconfig": "ini",
}

_CJK_RE = re.compile(r"[\u4e00-\u9fff\u3040-\u30ff\uac00-\ud7af]")

# Build regexes cleanly without embedding literal provider-prefixed secret samples.
_PEM_PATTERN = re.compile(
    r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----[\s\S]*?-----END [A-Z0-9 ]*PRIVATE KEY-----"
)
_SECRET_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("pem_private_key", _PEM_PATTERN),
    ("github_pat", re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}\b")),
    ("github_token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b")),
    ("anthropic_key", re.compile(r"\bsk-ant-[A-Za-z0-9\-_]{16,}\b")),
    ("openai_key", re.compile(r"\bsk-[A-Za-z0-9\-_]{20,}\b")),
    ("aws_access_key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("google_api_key", re.compile(r"\bAIza[0-9A-Za-z\-_]{35}\b")),
    ("slack_token", re.compile(r"\bxox[baprs]-[0-9A-Za-z\-]{10,}\b")),
]

_GENERIC_ASSIGN_RE = re.compile(
    r"(?i)(?P<prefix>\b[A-Z0-9_]*(?:API_KEY|SECRET_KEY|ACCESS_TOKEN|AUTH_TOKEN|API_TOKEN|CLIENT_SECRET|PASSWORD)\b\s*[:=]\s*)"
    r"(?P<quote>['\"]?)(?P<value>[^\s'\",;}{]{6,})(?P=quote)"
)


@dataclass
class RedactionFinding:
    file_path: str
    line_number: int
    rule: str


@dataclass
class FileEntry:
    rel_path: str
    size_bytes: int
    tokens: int
    language: str
    content: str
    redactions: int = 0


@dataclass
class PackResult:
    root_name: str
    tree: str
    files: list[FileEntry] = field(default_factory=list)
    total_bytes: int = 0
    total_tokens: int = 0
    dir_tokens: dict[str, int] = field(default_factory=dict)
    language_tokens: dict[str, int] = field(default_factory=dict)
    redactions: list[RedactionFinding] = field(default_factory=list)
    skipped_count: int = 0


def infer_language(path: Path) -> str:
    if path.name in LANGUAGE_BY_NAME:
        return LANGUAGE_BY_NAME[path.name]
    return LANGUAGE_BY_EXT.get(path.suffix.lower(), "text")


def is_binary_file(path: Path) -> bool:
    try:
        with path.open("rb") as fh:
            chunk = fh.read(4096)
        return b"\x00" in chunk
    except OSError:
        return True


def estimate_tokens(text: str) -> int:
    """Estimate LLM token count using a CJK-aware heuristic."""
    if not text:
        return 0
    cjk_count = len(_CJK_RE.findall(text))
    other_count = len(text) - cjk_count
    est = (cjk_count / 1.5) + (other_count / 4.0)
    return max(1, int(round(est)))


def _line_number_at(text: str, pos: int) -> int:
    return text.count("\n", 0, pos) + 1


def redact_secrets(text: str, rel_path: str = "") -> tuple[str, list[RedactionFinding]]:
    """Replace common secret patterns with [REDACTED:<rule>] markers."""
    findings: list[RedactionFinding] = []
    redacted = text

    for rule, pattern in _SECRET_PATTERNS:
        matches = list(pattern.finditer(redacted))
        if not matches:
            continue
        for m in matches:
            findings.append(
                RedactionFinding(
                    file_path=rel_path,
                    line_number=_line_number_at(redacted, m.start()),
                    rule=rule,
                )
            )
        redacted = pattern.sub(f"[REDACTED:{rule}]", redacted)

    def _replace_generic(match: re.Match[str]) -> str:
        val = match.group("value")
        # Do not double-redact already redacted placeholders or obvious template vars.
        if val.startswith("[REDACTED:") or val.startswith("${") or val.startswith("<"):
            return match.group(0)
        findings.append(
            RedactionFinding(
                file_path=rel_path,
                line_number=_line_number_at(redacted, match.start()),
                rule="generic_secret",
            )
        )
        quote = match.group("quote")
        return f"{match.group('prefix')}{quote}[REDACTED:generic_secret]{quote}"

    redacted = _GENERIC_ASSIGN_RE.sub(_replace_generic, redacted)
    findings.sort(key=lambda f: (f.line_number, f.rule))
    return redacted, findings


def load_gitignore_patterns(root: Path) -> list[str]:
    """Load non-comment, non-blank patterns from a directory's .gitignore."""
    gitignore = root / ".gitignore"
    if not gitignore.is_file():
        return []
    patterns: list[str] = []
    try:
        for raw_line in gitignore.read_text(encoding="utf-8", errors="ignore").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#"):
                continue
            patterns.append(line)
    except OSError:
        return []
    return patterns


def is_ignored(rel_posix: str, patterns: Sequence[str], is_dir: bool = False) -> bool:
    """Match a POSIX relative path against simplified .gitignore patterns."""
    norm = rel_posix.strip("/")
    if not norm:
        return False
    basename = norm.rsplit("/", 1)[-1]
    parts = norm.split("/")

    ignored = False
    for raw in patterns:
        pat = raw.strip()
        if not pat or pat.startswith("#"):
            continue
        negated = False
        if pat.startswith("!"):
            negated = True
            pat = pat[1:]
            if not pat:
                continue

        dir_only = pat.endswith("/")
        pat_clean = pat.rstrip("/")
        anchored = pat_clean.startswith("/")
        pat_clean = pat_clean.lstrip("/")

        if dir_only and not is_dir:
            # Check if any parent directory matches the dir-only pattern.
            parent_match = any(
                fnmatch.fnmatch(p, pat_clean) or fnmatch.fnmatch("/".join(parts[: i + 1]), pat_clean)
                for i, p in enumerate(parts[:-1])
            )
            if parent_match:
                ignored = not negated
            continue

        matched = False
        if anchored or "/" in pat_clean:
            matched = fnmatch.fnmatch(norm, pat_clean)
        else:
            matched = fnmatch.fnmatch(basename, pat_clean) or any(
                fnmatch.fnmatch(p, pat_clean) for p in parts
            )

        if matched:
            ignored = not negated

    return ignored


def _matches_any_glob(rel_posix: str, globs: Sequence[str]) -> bool:
    basename = rel_posix.rsplit("/", 1)[-1]
    return any(
        fnmatch.fnmatch(rel_posix, g) or fnmatch.fnmatch(basename, g)
        for g in globs
    )


def build_tree(root_name: str, rel_paths: Iterable[str]) -> str:
    """Render an ASCII directory tree for the included relative paths."""
    root_node: dict[str, dict] = {}
    for rel in sorted(rel_paths):
        parts = rel.split("/")
        cursor = root_node
        for part in parts:
            cursor = cursor.setdefault(part, {})

    lines = [f"{root_name}/"]

    def _walk(node: dict[str, dict], prefix: str) -> None:
        items = sorted(node.items(), key=lambda kv: (len(kv[1]) == 0, kv[0].lower()))
        for idx, (name, children) in enumerate(items):
            is_last = idx == len(items) - 1
            branch = "└── " if is_last else "├── "
            suffix = "/" if children else ""
            lines.append(f"{prefix}{branch}{name}{suffix}")
            if children:
                ext = "    " if is_last else "│   "
                _walk(children, prefix + ext)

    _walk(root_node, "")
    return "\n".join(lines)


def pack_directory(
    root: str | Path,
    *,
    include: Sequence[str] | None = None,
    exclude: Sequence[str] | None = None,
    max_file_kb: int = 256,
    redact: bool = True,
    use_gitignore: bool = True,
    include_lockfiles: bool = False,
) -> PackResult:
    """Scan a directory and pack eligible text files with token stats and redaction."""
    root_path = Path(root).resolve()
    if not root_path.exists():
        raise FileNotFoundError(f"Path does not exist: {root_path}")
    if root_path.is_file():
        return _pack_single_file(root_path, redact=redact, max_file_kb=max_file_kb)

    patterns = load_gitignore_patterns(root_path) if use_gitignore else []
    max_bytes = max(1, max_file_kb) * 1024
    include_globs = list(include or [])
    exclude_globs = list(exclude or [])

    entries: list[FileEntry] = []
    dir_tokens: dict[str, int] = defaultdict(int)
    lang_tokens: dict[str, int] = defaultdict(int)
    all_redactions: list[RedactionFinding] = []
    skipped = 0

    for current_root, dirnames, filenames in os.walk(root_path):
        curr_path = Path(current_root)
        rel_dir = curr_path.relative_to(root_path).as_posix()
        if rel_dir == ".":
            rel_dir = ""

        # Filter directories in-place so os.walk skips ignored subtrees early.
        kept_dirs: list[str] = []
        for d in sorted(dirnames):
            if d in DEFAULT_IGNORE_DIRS:
                skipped += 1
                continue
            rel_d = f"{rel_dir}/{d}" if rel_dir else d
            if patterns and is_ignored(rel_d, patterns, is_dir=True):
                skipped += 1
                continue
            if exclude_globs and _matches_any_glob(rel_d, exclude_globs):
                skipped += 1
                continue
            kept_dirs.append(d)
        dirnames[:] = kept_dirs

        for fname in sorted(filenames):
            if fname in DEFAULT_IGNORE_FILES:
                skipped += 1
                continue
            if not include_lockfiles and fname in LOCKFILE_NAMES:
                skipped += 1
                continue

            fpath = curr_path / fname
            rel_posix = f"{rel_dir}/{fname}" if rel_dir else fname

            if patterns and is_ignored(rel_posix, patterns, is_dir=False):
                skipped += 1
                continue
            if exclude_globs and _matches_any_glob(rel_posix, exclude_globs):
                skipped += 1
                continue
            if include_globs and not _matches_any_glob(rel_posix, include_globs):
                skipped += 1
                continue

            try:
                size = fpath.stat().st_size
            except OSError:
                skipped += 1
                continue
            if size > max_bytes or is_binary_file(fpath):
                skipped += 1
                continue

            try:
                raw_text = fpath.read_text(encoding="utf-8", errors="replace")
            except OSError:
                skipped += 1
                continue

            findings: list[RedactionFinding] = []
            content = raw_text
            if redact:
                content, findings = redact_secrets(raw_text, rel_posix)

            tokens = estimate_tokens(content)
            lang = infer_language(fpath)
            entries.append(
                FileEntry(
                    rel_path=rel_posix,
                    size_bytes=size,
                    tokens=tokens,
                    language=lang,
                    content=content,
                    redactions=len(findings),
                )
            )
            all_redactions.extend(findings)
            top_dir = rel_posix.split("/", 1)[0] if "/" in rel_posix else "."
            dir_tokens[top_dir] += tokens
            lang_tokens[lang] += tokens

    total_bytes = sum(e.size_bytes for e in entries)
    total_tokens = sum(e.tokens for e in entries)
    tree = build_tree(root_path.name, [e.rel_path for e in entries])

    return PackResult(
        root_name=root_path.name,
        tree=tree,
        files=entries,
        total_bytes=total_bytes,
        total_tokens=total_tokens,
        dir_tokens=dict(sorted(dir_tokens.items(), key=lambda kv: -kv[1])),
        language_tokens=dict(sorted(lang_tokens.items(), key=lambda kv: -kv[1])),
        redactions=all_redactions,
        skipped_count=skipped,
    )


def _pack_single_file(fpath: Path, *, redact: bool, max_file_kb: int) -> PackResult:
    size = fpath.stat().st_size
    if size > max(1, max_file_kb) * 1024 or is_binary_file(fpath):
        return PackResult(
            root_name=fpath.name,
            tree=fpath.name,
            skipped_count=1,
        )
    raw_text = fpath.read_text(encoding="utf-8", errors="replace")
    content, findings = redact_secrets(raw_text, fpath.name) if redact else (raw_text, [])
    tokens = estimate_tokens(content)
    lang = infer_language(fpath)
    entry = FileEntry(
        rel_path=fpath.name,
        size_bytes=size,
        tokens=tokens,
        language=lang,
        content=content,
        redactions=len(findings),
    )
    return PackResult(
        root_name=fpath.name,
        tree=fpath.name,
        files=[entry],
        total_bytes=size,
        total_tokens=tokens,
        dir_tokens={".": tokens},
        language_tokens={lang: tokens},
        redactions=findings,
        skipped_count=0,
    )


def _safe_fence(content: str) -> str:
    longest = 0
    for m in re.finditer(r"`+", content):
        longest = max(longest, len(m.group(0)))
    return "`" * max(3, longest + 1)


def format_markdown(result: PackResult) -> str:
    lines = [
        f"# Context Pack: {result.root_name}",
        "",
        f"- Files: {len(result.files)}",
        f"- Estimated tokens: {result.total_tokens:,}",
        f"- Total size: {result.total_bytes / 1024:.1f} KB",
        f"- Redactions applied: {len(result.redactions)}",
        "",
        "## Directory Tree",
        "",
        "```text",
        result.tree,
        "```",
        "",
        "## Files",
        "",
    ]
    for entry in result.files:
        fence = _safe_fence(entry.content)
        lines.append(f"### `{entry.rel_path}` ({entry.tokens:,} tokens)")
        lines.append("")
        lines.append(f"{fence}{entry.language}")
        lines.append(entry.content.rstrip("\n"))
        lines.append(fence)
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def format_xml(result: PackResult) -> str:
    def _esc(val: str) -> str:
        return html.escape(val, quote=True)

    lines = [
        f'<repository name="{_esc(result.root_name)}" files="{len(result.files)}" tokens="{result.total_tokens}" redactions="{len(result.redactions)}">',
        "  <tree>",
        _esc(result.tree),
        "  </tree>",
        "  <files>",
    ]
    for entry in result.files:
        lines.append(
            f'    <file path="{_esc(entry.rel_path)}" language="{_esc(entry.language)}" bytes="{entry.size_bytes}" tokens="{entry.tokens}" redactions="{entry.redactions}">'
        )
        lines.append(_esc(entry.content.rstrip("\n")))
        lines.append("    </file>")
    lines.append("  </files>")
    lines.append("</repository>")
    return "\n".join(lines) + "\n"


def format_json(result: PackResult) -> str:
    return json.dumps(asdict(result), ensure_ascii=False, indent=2) + "\n"


def format_stats_table(result: PackResult, budget: int | None = None) -> str:
    lines = [
        f"Context Pack Summary — {result.root_name}",
        "=" * 56,
        f"Files included : {len(result.files)}",
        f"Files skipped  : {result.skipped_count}",
        f"Total size     : {result.total_bytes / 1024:.1f} KB",
        f"Est. tokens    : {result.total_tokens:,}",
        f"Redactions     : {len(result.redactions)}",
    ]

    if budget and budget > 0:
        pct = (result.total_tokens / budget) * 100.0
        status = "OVER BUDGET" if result.total_tokens > budget else "OK"
        lines.append(f"Token budget   : {budget:,} ({pct:.1f}% used — {status})")

    if result.dir_tokens:
        lines.append("")
        lines.append("Tokens by top-level directory:")
        max_tok = max(result.dir_tokens.values()) or 1
        for dirname, tok in result.dir_tokens.items():
            bar_len = max(1, int(round((tok / max_tok) * 20)))
            bar = "#" * bar_len
            pct = (tok / result.total_tokens * 100.0) if result.total_tokens else 0.0
            lines.append(f"  {dirname:<22} {tok:>9,} ({pct:>5.1f}%)  {bar}")

    top_files = sorted(result.files, key=lambda e: -e.tokens)[:5]
    if top_files:
        lines.append("")
        lines.append("Largest files:")
        for entry in top_files:
            lines.append(f"  {entry.tokens:>9,} tok  {entry.rel_path}")

    if result.redactions:
        lines.append("")
        lines.append("Redacted secrets:")
        for f in result.redactions[:10]:
            lines.append(f"  [{f.rule}] {f.file_path}:{f.line_number}")
        if len(result.redactions) > 10:
            lines.append(f"  ... and {len(result.redactions) - 10} more")

    return "\n".join(lines)


def format_html_report(result: PackResult) -> str:
    esc = html.escape
    max_dir = max(result.dir_tokens.values(), default=1) or 1
    dir_rows = []
    for dirname, tok in result.dir_tokens.items():
        pct = (tok / result.total_tokens * 100.0) if result.total_tokens else 0.0
        width = max(2.0, (tok / max_dir) * 100.0)
        dir_rows.append(
            f'<div class="bar-row">'
            f'<div class="bar-label">{esc(dirname)}</div>'
            f'<div class="bar-track"><div class="bar-fill" style="width:{width:.1f}%"></div></div>'
            f'<div class="bar-val">{tok:,} ({pct:.1f}%)</div>'
            f"</div>"
        )

    top_files = sorted(result.files, key=lambda e: -e.tokens)[:20]
    file_rows = "".join(
        f"<tr><td><code>{esc(e.rel_path)}</code></td><td>{esc(e.language)}</td>"
        f'<td class="num">{e.size_bytes / 1024:.1f} KB</td>'
        f'<td class="num">{e.tokens:,}</td>'
        f'<td class="num">{e.redactions}</td></tr>'
        for e in top_files
    )

    if result.redactions:
        red_rows = "".join(
            f'<tr><td><span class="badge">{esc(f.rule)}</span></td>'
            f"<td><code>{esc(f.file_path)}</code></td>"
            f'<td class="num">{f.line_number}</td></tr>'
            for f in result.redactions
        )
        red_section = (
            "<table><thead><tr><th>Rule</th><th>File</th><th class='num'>Line</th></tr></thead>"
            f"<tbody>{red_rows}</tbody></table>"
        )
    else:
        red_section = '<p class="muted">No secret patterns detected.</p>'

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>ctxpack report — {esc(result.root_name)}</title>
<style>
  :root {{
    color-scheme: dark;
    --bg: #0b1020;
    --card: #121a30;
    --border: #233052;
    --text: #e6ecff;
    --muted: #93a4cc;
    --accent: #6aa7ff;
    --accent2: #5eead4;
    --warn: #fbbf24;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0; padding: 32px 20px;
    background: var(--bg); color: var(--text);
    font-family: ui-sans-serif, system-ui, -apple-system, Segoe UI, Roboto, sans-serif;
  }}
  .wrap {{ max-width: 1024px; margin: 0 auto; }}
  h1 {{ margin: 0 0 6px; font-size: 24px; }}
  h2 {{ margin: 0 0 14px; font-size: 16px; color: var(--accent2); }}
  .sub {{ color: var(--muted); margin-bottom: 24px; font-size: 14px; }}
  .kpis {{ display: grid; grid-template-columns: repeat(auto-fit,minmax(170px,1fr)); gap: 14px; margin-bottom: 24px; }}
  .kpi, .panel {{ background: var(--card); border: 1px solid var(--border); border-radius: 14px; padding: 18px; }}
  .kpi .label {{ font-size: 12px; color: var(--muted); text-transform: uppercase; letter-spacing: .04em; }}
  .kpi .val {{ font-size: 26px; font-weight: 700; margin-top: 6px; }}
  .panel {{ margin-bottom: 18px; }}
  .bar-row {{ display: grid; grid-template-columns: 180px 1fr 140px; gap: 12px; align-items: center; margin: 10px 0; font-size: 13px; }}
  .bar-label {{ overflow: hidden; text-overflow: ellipsis; white-space: nowrap; font-family: ui-monospace, monospace; }}
  .bar-track {{ height: 10px; background: #1a2645; border-radius: 999px; overflow: hidden; }}
  .bar-fill {{ height: 100%; background: linear-gradient(90deg, var(--accent), var(--accent2)); border-radius: 999px; }}
  .bar-val {{ text-align: right; color: var(--muted); font-variant-numeric: tabular-nums; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 13px; }}
  th, td {{ padding: 8px 10px; border-bottom: 1px solid var(--border); text-align: left; }}
  th {{ color: var(--muted); font-weight: 600; }}
  .num {{ text-align: right; font-variant-numeric: tabular-nums; }}
  code {{ font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 12.5px; color: #c7d9ff; }}
  .badge {{ display: inline-block; padding: 2px 8px; border-radius: 999px; background: rgba(251,191,36,.15); color: var(--warn); font-size: 12px; }}
  .muted {{ color: var(--muted); font-size: 13px; margin: 0; }}
  pre {{ margin: 0; white-space: pre; overflow-x: auto; font-size: 12.5px; color: #c7d9ff; }}
</style>
</head>
<body>
<div class="wrap">
  <h1>ctxpack Report: {esc(result.root_name)}</h1>
  <div class="sub">Generated locally with zero external dependencies.</div>
  <div class="kpis">
    <div class="kpi"><div class="label">Estimated Tokens</div><div class="val">{result.total_tokens:,}</div></div>
    <div class="kpi"><div class="label">Files Included</div><div class="val">{len(result.files)}</div></div>
    <div class="kpi"><div class="label">Total Size</div><div class="val">{result.total_bytes / 1024:.1f} KB</div></div>
    <div class="kpi"><div class="label">Redactions</div><div class="val">{len(result.redactions)}</div></div>
  </div>
  <div class="panel">
    <h2>Directory Token Breakdown</h2>
    {"".join(dir_rows) or '<p class="muted">No files matched.</p>'}
  </div>
  <div class="panel">
    <h2>Secret Redactions</h2>
    {red_section}
  </div>
  <div class="panel">
    <h2>Top Files by Token Count</h2>
    <table>
      <thead><tr><th>File</th><th>Language</th><th class="num">Size</th><th class="num">Tokens</th><th class="num">Redactions</th></tr></thead>
      <tbody>{file_rows}</tbody>
    </table>
  </div>
  <div class="panel">
    <h2>Directory Tree</h2>
    <pre>{esc(result.tree)}</pre>
  </div>
</div>
</body>
</html>
"""


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ctxpack",
        description="Pack a codebase into LLM-ready Markdown/XML/JSON with token estimation and secret redaction.",
    )
    parser.add_argument("path", nargs="?", default=".", help="Directory or file to scan (default: .)")
    parser.add_argument(
        "-f",
        "--format",
        choices=("markdown", "xml", "json"),
        default="markdown",
        help="Output format (default: markdown)",
    )
    parser.add_argument("-o", "--output", help="Write packed output to file instead of stdout")
    parser.add_argument("--stats", action="store_true", help="Print token summary to stderr")
    parser.add_argument("--stats-only", action="store_true", help="Print token summary only and skip packed output")
    parser.add_argument("--budget", type=int, default=None, help="Optional token budget for utilization check")
    parser.add_argument("--html-report", help="Write a self-contained HTML token/redaction report to path")
    parser.add_argument("--include", action="append", default=[], help="Include glob pattern (repeatable)")
    parser.add_argument("--exclude", action="append", default=[], help="Exclude glob pattern (repeatable)")
    parser.add_argument("--max-file-kb", type=int, default=256, help="Maximum file size in KB (default: 256)")
    parser.add_argument("--no-redact", action="store_true", help="Disable automatic secret redaction")
    parser.add_argument("--no-gitignore", action="store_true", help="Do not apply .gitignore rules")
    parser.add_argument("--include-lockfiles", action="store_true", help="Include package lockfiles")
    return parser


def _configure_utf8_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if callable(reconfigure):
            try:
                reconfigure(encoding="utf-8", errors="replace")
            except (OSError, ValueError):
                pass


def main(argv: Sequence[str] | None = None) -> int:
    _configure_utf8_stdio()
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        result = pack_directory(
            args.path,
            include=args.include,
            exclude=args.exclude,
            max_file_kb=args.max_file_kb,
            redact=not args.no_redact,
            use_gitignore=not args.no_gitignore,
            include_lockfiles=args.include_lockfiles,
        )
    except FileNotFoundError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    if args.html_report:
        report_path = Path(args.html_report)
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(format_html_report(result), encoding="utf-8")

    if args.stats_only:
        print(format_stats_table(result, budget=args.budget))
        return 0

    if args.format == "markdown":
        rendered = format_markdown(result)
    elif args.format == "xml":
        rendered = format_xml(result)
    else:
        rendered = format_json(result)

    if args.output:
        out_path = Path(args.output)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(rendered, encoding="utf-8")
    else:
        sys.stdout.write(rendered)

    if args.stats:
        print(format_stats_table(result, budget=args.budget), file=sys.stderr)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

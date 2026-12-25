#!/usr/bin/env python3
"""Zero-dependency code metrics, Python AST complexity, and tech-debt scanner.

Analyzes LOC (code / comment / blank) across common languages while respecting
.gitignore, checks Python functions for cyclomatic complexity / length / arg
count via stdlib `ast`, and extracts TODO / FIXME / HACK / XXX markers.
"""

from __future__ import annotations

import argparse
import ast
from collections import defaultdict
from dataclasses import asdict, dataclass, field
import fnmatch
import json
import os
from pathlib import Path
import re
import sys
from typing import Sequence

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
        "dist",
        "build",
        ".next",
        ".nuxt",
        ".cache",
        ".pytest_cache",
        ".mypy_cache",
        ".ruff_cache",
        ".idea",
        ".vscode",
        "target",
        "vendor",
    }
)

LANG_SPECS: dict[str, tuple[str, str | None, tuple[str, str] | None]] = {
    # ext -> (language, line_comment_prefix, block_comment_pair)
    ".py": ("Python", "#", None),
    ".pyi": ("Python", "#", None),
    ".js": ("JavaScript", "//", ("/*", "*/")),
    ".mjs": ("JavaScript", "//", ("/*", "*/")),
    ".cjs": ("JavaScript", "//", ("/*", "*/")),
    ".jsx": ("JSX", "//", ("/*", "*/")),
    ".ts": ("TypeScript", "//", ("/*", "*/")),
    ".tsx": ("TSX", "//", ("/*", "*/")),
    ".go": ("Go", "//", ("/*", "*/")),
    ".rs": ("Rust", "//", ("/*", "*/")),
    ".c": ("C", "//", ("/*", "*/")),
    ".h": ("C", "//", ("/*", "*/")),
    ".cpp": ("C++", "//", ("/*", "*/")),
    ".cc": ("C++", "//", ("/*", "*/")),
    ".hpp": ("C++", "//", ("/*", "*/")),
    ".java": ("Java", "//", ("/*", "*/")),
    ".cs": ("C#", "//", ("/*", "*/")),
    ".html": ("HTML", None, ("<!--", "-->")),
    ".htm": ("HTML", None, ("<!--", "-->")),
    ".css": ("CSS", None, ("/*", "*/")),
    ".scss": ("SCSS", "//", ("/*", "*/")),
    ".sql": ("SQL", "--", ("/*", "*/")),
    ".sh": ("Bash", "#", None),
    ".bash": ("Bash", "#", None),
    ".zsh": ("Bash", "#", None),
    ".ps1": ("PowerShell", "#", ("<#", "#>")),
    ".yaml": ("YAML", "#", None),
    ".yml": ("YAML", "#", None),
    ".toml": ("TOML", "#", None),
    ".ini": ("INI", "#", None),
    ".cfg": ("INI", "#", None),
    ".json": ("JSON", None, None),
    ".md": ("Markdown", None, None),
}

_MARKER_RE = re.compile(r"\b(TODO|FIXME|HACK|XXX)\b\s*[:\-]?\s*(.*)", re.IGNORECASE)


@dataclass
class LangStats:
    language: str
    files: int = 0
    total_lines: int = 0
    code_lines: int = 0
    comment_lines: int = 0
    blank_lines: int = 0


@dataclass
class ComplexityFinding:
    file_path: str
    name: str
    line_number: int
    line_span: int
    args_count: int
    complexity: int
    reasons: list[str] = field(default_factory=list)


@dataclass
class MarkerFinding:
    file_path: str
    line_number: int
    tag: str
    message: str


@dataclass
class MetricsResult:
    root_name: str
    total_files: int = 0
    total_lines: int = 0
    total_code: int = 0
    total_comments: int = 0
    total_blanks: int = 0
    languages: list[LangStats] = field(default_factory=list)
    complexity_findings: list[ComplexityFinding] = field(default_factory=list)
    markers: list[MarkerFinding] = field(default_factory=list)


def _configure_utf8_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if callable(reconfigure):
            try:
                reconfigure(encoding="utf-8", errors="replace")
            except (OSError, ValueError):
                pass


def is_binary_file(path: Path) -> bool:
    try:
        with path.open("rb") as fh:
            return b"\x00" in fh.read(4096)
    except OSError:
        return True


def _load_gitignore(root: Path) -> list[str]:
    gi = root / ".gitignore"
    if not gi.is_file():
        return []
    try:
        return [
            ln.strip()
            for ln in gi.read_text(encoding="utf-8", errors="ignore").splitlines()
            if ln.strip() and not ln.strip().startswith("#")
        ]
    except OSError:
        return []


def _is_ignored(rel_posix: str, patterns: Sequence[str], is_dir: bool = False) -> bool:
    norm = rel_posix.strip("/")
    if not norm:
        return False
    parts = norm.split("/")
    base = parts[-1]
    ignored = False
    for raw in patterns:
        pat = raw
        negated = False
        if pat.startswith("!"):
            negated = True
            pat = pat[1:]
        if not pat:
            continue
        dir_only = pat.endswith("/")
        pat_clean = pat.rstrip("/").lstrip("/")
        if dir_only and not is_dir:
            if any(fnmatch.fnmatch(p, pat_clean) for p in parts[:-1]):
                ignored = not negated
            continue
        matched = (
            fnmatch.fnmatch(norm, pat_clean)
            if "/" in pat_clean
            else (fnmatch.fnmatch(base, pat_clean) or any(fnmatch.fnmatch(p, pat_clean) for p in parts))
        )
        if matched:
            ignored = not negated
    return ignored


def count_lines(text: str, line_comment: str | None, block_comment: tuple[str, str] | None) -> tuple[int, int, int, int]:
    """Return (total, code, comment, blank)."""
    lines = text.splitlines()
    total = len(lines)
    code = 0
    comment = 0
    blank = 0
    in_block = False
    b_start, b_end = block_comment if block_comment else ("", "")

    for raw in lines:
        s = raw.strip()
        if not s:
            blank += 1
            continue
        if in_block:
            comment += 1
            if b_end and b_end in s:
                in_block = False
            continue
        if line_comment and s.startswith(line_comment):
            comment += 1
            continue
        if b_start and s.startswith(b_start):
            comment += 1
            if b_end and b_end not in s[len(b_start) :]:
                in_block = True
            continue
        code += 1
        if b_start and b_start in s and (not b_end or b_end not in s.split(b_start, 1)[1]):
            in_block = True

    return total, code, comment, blank


def scan_markers(text: str, rel_path: str) -> list[MarkerFinding]:
    findings: list[MarkerFinding] = []
    for idx, line in enumerate(text.splitlines(), start=1):
        m = _MARKER_RE.search(line)
        if m:
            findings.append(
                MarkerFinding(
                    file_path=rel_path,
                    line_number=idx,
                    tag=m.group(1).upper(),
                    message=m.group(2).strip(),
                )
            )
    return findings


def _cyclomatic_complexity(node: ast.AST) -> int:
    score = 1
    for child in ast.walk(node):
        if isinstance(child, (ast.If, ast.For, ast.AsyncFor, ast.While, ast.ExceptHandler, ast.With, ast.AsyncWith, ast.Assert, ast.IfExp)):
            score += 1
        elif isinstance(child, ast.BoolOp):
            score += max(0, len(child.values) - 1)
        elif isinstance(child, ast.comprehension):
            score += len(child.ifs)
    return score


def analyze_python_file(
    text: str,
    rel_path: str,
    *,
    max_complexity: int = 12,
    max_func_lines: int = 60,
    max_args: int = 6,
) -> list[ComplexityFinding]:
    """Analyze Python functions for complexity, length, and parameter count."""
    try:
        tree = ast.parse(text, filename=rel_path)
    except SyntaxError:
        return []

    findings: list[ComplexityFinding] = []
    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        end_line = getattr(node, "end_lineno", node.lineno) or node.lineno
        line_span = max(1, end_line - node.lineno + 1)
        args = node.args
        args_count = (
            len(args.posonlyargs)
            + len(args.args)
            + len(args.kwonlyargs)
            + (1 if args.vararg else 0)
            + (1 if args.kwarg else 0)
        )
        # Ignore conventional self/cls first parameter.
        all_named = list(args.posonlyargs) + list(args.args)
        if all_named and all_named[0].arg in ("self", "cls"):
            args_count = max(0, args_count - 1)

        complexity = _cyclomatic_complexity(node)
        reasons: list[str] = []
        if complexity > max_complexity:
            reasons.append(f"complexity {complexity} > {max_complexity}")
        if line_span > max_func_lines:
            reasons.append(f"lines {line_span} > {max_func_lines}")
        if args_count > max_args:
            reasons.append(f"args {args_count} > {max_args}")
        if reasons:
            findings.append(
                ComplexityFinding(
                    file_path=rel_path,
                    name=node.name,
                    line_number=node.lineno,
                    line_span=line_span,
                    args_count=args_count,
                    complexity=complexity,
                    reasons=reasons,
                )
            )
    findings.sort(key=lambda f: (-f.complexity, -f.line_span, f.file_path, f.line_number))
    return findings


def analyze_directory(
    root: str | Path,
    *,
    use_gitignore: bool = True,
    max_complexity: int = 12,
    max_func_lines: int = 60,
    max_args: int = 6,
) -> MetricsResult:
    root_path = Path(root).resolve()
    if not root_path.exists():
        raise FileNotFoundError(f"Path does not exist: {root_path}")

    patterns = _load_gitignore(root_path) if (use_gitignore and root_path.is_dir()) else []
    by_lang: dict[str, LangStats] = defaultdict(lambda: LangStats(language=""))
    all_complexity: list[ComplexityFinding] = []
    all_markers: list[MarkerFinding] = []

    def _process_file(fpath: Path, rel_posix: str) -> None:
        spec = LANG_SPECS.get(fpath.suffix.lower())
        if spec is None or is_binary_file(fpath):
            return
        lang_name, line_c, block_c = spec
        try:
            text = fpath.read_text(encoding="utf-8", errors="replace")
        except OSError:
            return
        total, code, comment, blank = count_lines(text, line_c, block_c)
        stat = by_lang[lang_name]
        stat.language = lang_name
        stat.files += 1
        stat.total_lines += total
        stat.code_lines += code
        stat.comment_lines += comment
        stat.blank_lines += blank

        all_markers.extend(scan_markers(text, rel_posix))
        if fpath.suffix.lower() == ".py":
            all_complexity.extend(
                analyze_python_file(
                    text,
                    rel_posix,
                    max_complexity=max_complexity,
                    max_func_lines=max_func_lines,
                    max_args=max_args,
                )
            )

    if root_path.is_file():
        _process_file(root_path, root_path.name)
    else:
        for curr, dirnames, filenames in os.walk(root_path):
            curr_path = Path(curr)
            rel_dir = curr_path.relative_to(root_path).as_posix()
            if rel_dir == ".":
                rel_dir = ""
            kept = []
            for d in sorted(dirnames):
                if d in DEFAULT_IGNORE_DIRS:
                    continue
                rel_d = f"{rel_dir}/{d}" if rel_dir else d
                if patterns and _is_ignored(rel_d, patterns, is_dir=True):
                    continue
                kept.append(d)
            dirnames[:] = kept
            for fname in sorted(filenames):
                rel_f = f"{rel_dir}/{fname}" if rel_dir else fname
                if patterns and _is_ignored(rel_f, patterns, is_dir=False):
                    continue
                _process_file(curr_path / fname, rel_f)

    langs_sorted = sorted(by_lang.values(), key=lambda s: -s.code_lines)
    all_complexity.sort(key=lambda f: (-f.complexity, -f.line_span, f.file_path, f.line_number))
    return MetricsResult(
        root_name=root_path.name,
        total_files=sum(s.files for s in langs_sorted),
        total_lines=sum(s.total_lines for s in langs_sorted),
        total_code=sum(s.code_lines for s in langs_sorted),
        total_comments=sum(s.comment_lines for s in langs_sorted),
        total_blanks=sum(s.blank_lines for s in langs_sorted),
        languages=langs_sorted,
        complexity_findings=all_complexity,
        markers=all_markers,
    )


def format_table(res: MetricsResult, *, show_todos: bool = False, show_complexity: bool = False) -> str:
    lines = [
        f"Code Metrics Summary — {res.root_name}",
        "=" * 68,
        f"{'LANGUAGE':<16} {'FILES':>6} {'CODE':>9} {'COMMENT':>9} {'BLANK':>8} {'TOTAL':>9}",
        "-" * 68,
    ]
    for s in res.languages:
        lines.append(
            f"{s.language:<16} {s.files:>6} {s.code_lines:>9,} {s.comment_lines:>9,} {s.blank_lines:>8,} {s.total_lines:>9,}"
        )
    lines.append("-" * 68)
    lines.append(
        f"{'TOTAL':<16} {res.total_files:>6} {res.total_code:>9,} {res.total_comments:>9,} {res.total_blanks:>8,} {res.total_lines:>9,}"
    )

    if show_complexity:
        lines.append("")
        lines.append(f"Python Complexity Hotspots ({len(res.complexity_findings)}):")
        if not res.complexity_findings:
            lines.append("  All functions are within configured thresholds.")
        for f in res.complexity_findings[:20]:
            reason_txt = ", ".join(f.reasons)
            lines.append(f"  {f.file_path}:{f.line_number}  {f.name}()  [{reason_txt}]")

    if show_todos:
        lines.append("")
        lines.append(f"Tech-Debt Markers ({len(res.markers)}):")
        if not res.markers:
            lines.append("  No TODO / FIXME / HACK / XXX markers found.")
        for m in res.markers[:30]:
            lines.append(f"  [{m.tag}] {m.file_path}:{m.line_number}  {m.message}")

    return "\n".join(lines)


def format_markdown(res: MetricsResult, *, show_todos: bool = False, show_complexity: bool = False) -> str:
    lines = [
        f"# Code Metrics Report: {res.root_name}",
        "",
        "| Language | Files | Code | Comment | Blank | Total |",
        "| -------- | ----: | ---: | ------: | ----: | ----: |",
    ]
    for s in res.languages:
        lines.append(f"| {s.language} | {s.files} | {s.code_lines:,} | {s.comment_lines:,} | {s.blank_lines:,} | {s.total_lines:,} |")
    lines.append(f"| **TOTAL** | **{res.total_files}** | **{res.total_code:,}** | **{res.total_comments:,}** | **{res.total_blanks:,}** | **{res.total_lines:,}** |")

    if show_complexity:
        lines.extend(["", "## Python Complexity Hotspots", ""])
        if not res.complexity_findings:
            lines.append("No functions exceed the configured thresholds.")
        else:
            for f in res.complexity_findings[:20]:
                lines.append(f"- `{f.file_path}:{f.line_number}` `{f.name}()` — {', '.join(f.reasons)}")

    if show_todos:
        lines.extend(["", "## Tech-Debt Markers", ""])
        if not res.markers:
            lines.append("No markers found.")
        else:
            for m in res.markers[:30]:
                lines.append(f"- **[{m.tag}]** `{m.file_path}:{m.line_number}` {m.message}")

    return "\n".join(lines) + "\n"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="code-stats",
        description="Zero-dependency LOC counter, Python AST complexity checker, and TODO/FIXME scanner.",
    )
    parser.add_argument("path", nargs="?", default=".", help="Directory or file to analyze (default: .)")
    parser.add_argument("--format", choices=("table", "markdown", "json"), default="table")
    parser.add_argument("--todos", action="store_true", help="List TODO/FIXME/HACK/XXX markers")
    parser.add_argument("--complexity", action="store_true", help="Show Python AST complexity hotspots")
    parser.add_argument("--max-complexity", type=int, default=12)
    parser.add_argument("--max-func-lines", type=int, default=60)
    parser.add_argument("--max-args", type=int, default=6)
    parser.add_argument("--fail-on-complexity", action="store_true", help="Exit 1 if any function exceeds thresholds")
    parser.add_argument("--no-gitignore", action="store_true")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    _configure_utf8_stdio()
    args = build_parser().parse_args(argv)
    try:
        res = analyze_directory(
            args.path,
            use_gitignore=not args.no_gitignore,
            max_complexity=args.max_complexity,
            max_func_lines=args.max_func_lines,
            max_args=args.max_args,
        )
    except FileNotFoundError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    if args.format == "json":
        print(json.dumps(asdict(res), ensure_ascii=False, indent=2))
    elif args.format == "markdown":
        print(format_markdown(res, show_todos=args.todos, show_complexity=args.complexity), end="")
    else:
        print(format_table(res, show_todos=args.todos, show_complexity=args.complexity))

    if args.fail_on_complexity and res.complexity_findings:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

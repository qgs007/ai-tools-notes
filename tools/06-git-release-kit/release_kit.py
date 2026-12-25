#!/usr/bin/env python3
"""Zero-dependency Git & Release helper: Conventional Commits linter, changelog generator, SemVer bumper."""

from __future__ import annotations

import argparse
from collections import defaultdict
from dataclasses import dataclass
from datetime import date
import json
from pathlib import Path
import re
import subprocess
import sys
from typing import Sequence

VALID_TYPES = frozenset(
    {"feat", "fix", "perf", "refactor", "docs", "test", "build", "ci", "chore", "style", "revert"}
)

_COMMIT_RE = re.compile(
    r"^(?P<type>[a-z]+)(?:\((?P<scope>[^()\r\n]+)\))?(?P<bang>!)?:\s+(?P<desc>\S.*)$"
)
_SEMVER_RE = re.compile(r"^v?(\d+)\.(\d+)\.(\d+)(?:[-+][A-Za-z0-9.\-]+)?$")


@dataclass
class ParsedCommit:
    raw: str
    valid: bool
    commit_type: str = ""
    scope: str = ""
    description: str = ""
    breaking: bool = False
    error: str = ""


def _configure_utf8_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if callable(reconfigure):
            try:
                reconfigure(encoding="utf-8", errors="replace")
            except (OSError, ValueError):
                pass


def parse_commit(message: str) -> ParsedCommit:
    lines = [ln for ln in message.strip().splitlines() if ln.strip()]
    if not lines:
        return ParsedCommit(raw=message, valid=False, error="Empty commit message.")
    header = lines[0].strip()
    m = _COMMIT_RE.match(header)
    if not m:
        return ParsedCommit(
            raw=header,
            valid=False,
            error="Header must match 'type(scope)!: description' (e.g. 'feat(cli): add stats command').",
        )
    ctype = m.group("type")
    if ctype not in VALID_TYPES:
        allowed = ", ".join(sorted(VALID_TYPES))
        return ParsedCommit(
            raw=header,
            valid=False,
            error=f"Unknown commit type {ctype!r}. Allowed: {allowed}.",
        )
    breaking = bool(m.group("bang")) or any("BREAKING CHANGE:" in ln for ln in lines[1:])
    return ParsedCommit(
        raw=header,
        valid=True,
        commit_type=ctype,
        scope=(m.group("scope") or "").strip(),
        description=m.group("desc").strip(),
        breaking=breaking,
    )


def parse_semver(version: str) -> tuple[int, int, int]:
    m = _SEMVER_RE.match(version.strip())
    if not m:
        raise ValueError(f"Invalid SemVer string: {version!r}")
    return int(m.group(1)), int(m.group(2)), int(m.group(3))


def bump_semver(current: str, level: str) -> str:
    prefix = "v" if current.strip().startswith("v") else ""
    major, minor, patch = parse_semver(current)
    if level == "major":
        return f"{prefix}{major + 1}.0.0"
    if level == "minor":
        return f"{prefix}{major}.{minor + 1}.0"
    if level == "patch":
        return f"{prefix}{major}.{minor}.{patch + 1}"
    raise ValueError(f"Unknown bump level: {level!r}")


def infer_bump_from_commits(commits: Sequence[ParsedCommit]) -> str:
    if any(c.valid and c.breaking for c in commits):
        return "major"
    if any(c.valid and c.commit_type == "feat" for c in commits):
        return "minor"
    return "patch"


def _read_commits(from_file: str | None) -> list[str]:
    if from_file:
        text = Path(from_file).read_text(encoding="utf-8-sig")
        return [ln.strip() for ln in text.splitlines() if ln.strip() and not ln.strip().startswith("#")]
    if not sys.stdin.isatty():
        text = sys.stdin.read()
        if text.strip():
            return [ln.strip() for ln in text.splitlines() if ln.strip()]
    # Fallback to git log if git is installed and inside a repository.
    try:
        proc = subprocess.run(
            ["git", "log", "--pretty=format:%s", "-n", "50"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )
        if proc.returncode == 0 and proc.stdout.strip():
            return [ln.strip() for ln in proc.stdout.splitlines() if ln.strip()]
    except OSError:
        pass
    return []


def render_changelog(
    commit_lines: Sequence[str],
    *,
    version: str = "Unreleased",
    release_date: str | None = None,
) -> str:
    parsed = [parse_commit(ln) for ln in commit_lines]
    sections: dict[str, list[str]] = defaultdict(list)

    label_map = {
        "feat": "Features",
        "fix": "Bug Fixes",
        "perf": "Performance",
        "refactor": "Refactoring",
        "docs": "Documentation",
    }

    for c in parsed:
        if not c.valid:
            sections["Other"].append(f"- {c.raw}")
            continue
        scope_prefix = f"**{c.scope}**: " if c.scope else ""
        item = f"- {scope_prefix}{c.description}"
        if c.breaking:
            sections["Breaking Changes"].append(item)
        else:
            sec = label_map.get(c.commit_type, "Other")
            sections[sec].append(item)

    dt = release_date or date.today().isoformat()
    out = [f"## {version} ({dt})", ""]
    order = ["Breaking Changes", "Features", "Bug Fixes", "Performance", "Refactoring", "Documentation", "Other"]
    emitted = False
    for sec in order:
        items = sections.get(sec)
        if not items:
            continue
        emitted = True
        out.append(f"### {sec}")
        out.append("")
        out.extend(items)
        out.append("")
    if not emitted:
        out.extend(["No changes recorded.", ""])
    return "\n".join(out).rstrip() + "\n"


def read_version_from_file(path: Path) -> str:
    text = path.read_text(encoding="utf-8")
    name = path.name.lower()
    if name == "package.json":
        obj = json.loads(text)
        if "version" not in obj:
            raise ValueError(f"No 'version' field in {path}")
        return str(obj["version"])
    if name == "pyproject.toml":
        m = re.search(r'(?m)^version\s*=\s*["\']([^"\']+)["\']', text)
        if not m:
            raise ValueError(f"No version field found in {path}")
        return m.group(1)
    m = re.search(r'(?m)^__version__\s*=\s*["\']([^"\']+)["\']', text)
    if not m:
        raise ValueError(f"No __version__ assignment found in {path}")
    return m.group(1)


def write_version_to_file(path: Path, new_version: str) -> None:
    text = path.read_text(encoding="utf-8")
    name = path.name.lower()
    if name == "package.json":
        obj = json.loads(text)
        obj["version"] = new_version
        path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        return
    if name == "pyproject.toml":
        updated, count = re.subn(
            r'(?m)^(version\s*=\s*)(["\'])([^"\']+)(\2)',
            lambda m: f"{m.group(1)}{m.group(2)}{new_version}{m.group(4)}",
            text,
            count=1,
        )
        if count == 0:
            raise ValueError(f"Could not update version in {path}")
        path.write_text(updated, encoding="utf-8")
        return
    updated, count = re.subn(
        r'(?m)^(__version__\s*=\s*)(["\'])([^"\']+)(\2)',
        lambda m: f"{m.group(1)}{m.group(2)}{new_version}{m.group(4)}",
        text,
        count=1,
    )
    if count == 0:
        raise ValueError(f"Could not update __version__ in {path}")
    path.write_text(updated, encoding="utf-8")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="release-kit",
        description="Zero-dependency Conventional Commits linter, changelog generator, and SemVer bumper.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_lint = sub.add_parser("lint-msg", help="Validate commit message(s) against Conventional Commits")
    p_lint.add_argument("target", help="Commit message string, or file path when --file is set")
    p_lint.add_argument("--file", action="store_true", help="Treat target as a file containing commit messages")

    p_cl = sub.add_parser("changelog", help="Generate grouped Markdown release notes from commit subjects")
    p_cl.add_argument("--from-file", help="Read commit subject lines from file")
    p_cl.add_argument("--version", default="Unreleased")
    p_cl.add_argument("--date", dest="release_date", default=None)
    p_cl.add_argument("-o", "--output")

    p_bump = sub.add_parser("bump", help="Compute or apply the next SemVer version")
    group = p_bump.add_mutually_exclusive_group(required=True)
    group.add_argument("--current", help="Current SemVer string (e.g. 1.0.0 or v1.0.0)")
    group.add_argument("--file", help="Version file (pyproject.toml, package.json, or __init__.py)")
    p_bump.add_argument("--level", choices=("major", "minor", "patch", "auto"), default="auto")
    p_bump.add_argument("--commits", help="Commit list file used when --level auto")
    p_bump.add_argument("--apply", action="store_true", help="Write updated version back to --file")

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    _configure_utf8_stdio()
    args = build_parser().parse_args(argv)

    if args.command == "lint-msg":
        if args.file:
            lines = [
                ln.strip()
                for ln in Path(args.target).read_text(encoding="utf-8-sig").splitlines()
                if ln.strip() and not ln.strip().startswith("#")
            ]
        else:
            lines = [args.target]
        errors = 0
        for idx, ln in enumerate(lines, start=1):
            parsed = parse_commit(ln)
            if parsed.valid:
                tag = f"{parsed.commit_type}" + (f"({parsed.scope})" if parsed.scope else "") + ("!" if parsed.breaking else "")
                print(f"OK [{idx}] {tag}: {parsed.description}")
            else:
                errors += 1
                print(f"FAIL [{idx}] {parsed.raw!r} — {parsed.error}", file=sys.stderr)
        return 1 if errors else 0

    if args.command == "changelog":
        commits = _read_commits(args.from_file)
        md = render_changelog(commits, version=args.version, release_date=args.release_date)
        if args.output:
            out = Path(args.output)
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(md, encoding="utf-8")
        else:
            sys.stdout.write(md)
        return 0

    if args.command == "bump":
        current = read_version_from_file(Path(args.file)) if args.file else args.current
        level = args.level
        if level == "auto":
            commit_lines = _read_commits(args.commits)
            parsed = [parse_commit(ln) for ln in commit_lines]
            level = infer_bump_from_commits(parsed)
        nxt = bump_semver(current, level)
        if args.apply and args.file:
            write_version_to_file(Path(args.file), nxt)
            print(f"Updated {args.file}: {current} -> {nxt} ({level})")
        else:
            print(f"{current} -> {nxt} ({level})")
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())

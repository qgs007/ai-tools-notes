#!/usr/bin/env python3
"""Zero-dependency config & .env toolkit: diff, env-template, env-check, convert, format.

Supports JSON, .env, INI/CFG, and TOML (uses stdlib `tomllib` on Python 3.11+
with a built-in pure-Python fallback parser for Python 3.10).
"""

from __future__ import annotations

import argparse
import configparser
import json
from pathlib import Path
import re
import sys
from typing import Any, Sequence

try:
    import tomllib  # type: ignore[attr-defined]
except ImportError:  # Python 3.10 fallback
    tomllib = None  # type: ignore[assignment]

_SENSITIVE_KEY_RE = re.compile(
    r"(KEY|SECRET|TOKEN|PASS|PWD|CREDENTIAL|AUTH|PRIVATE|DSN)", re.IGNORECASE
)
_SAFE_VAL_RE = re.compile(r"^(true|false|yes|no|on|off|development|staging|production|prod|dev|test|local|\d+)$", re.IGNORECASE)


def _configure_utf8_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if callable(reconfigure):
            try:
                reconfigure(encoding="utf-8", errors="replace")
            except (OSError, ValueError):
                pass


def _strip_inline_comment(line: str) -> str:
    in_single = False
    in_double = False
    escaped = False
    for idx, ch in enumerate(line):
        if escaped:
            escaped = False
            continue
        if ch == "\\" and in_double:
            escaped = True
            continue
        if ch == "'" and not in_double:
            in_single = not in_single
        elif ch == '"' and not in_single:
            in_double = not in_double
        elif ch == "#" and not in_single and not in_double:
            return line[:idx].rstrip()
    return line.rstrip()


def _parse_toml_scalar(raw: str) -> Any:
    val = raw.strip()
    if not val:
        return ""
    if (val.startswith('"') and val.endswith('"')) or (val.startswith("'") and val.endswith("'")):
        if val.startswith('"'):
            return json.loads(val)
        return val[1:-1]
    if val.lower() == "true":
        return True
    if val.lower() == "false":
        return False
    if val.startswith("[") and val.endswith("]"):
        inner = val[1:-1].strip()
        if not inner:
            return []
        items: list[Any] = []
        buf = ""
        in_q: str | None = None
        escaped = False
        for ch in inner:
            if escaped:
                buf += ch
                escaped = False
                continue
            if ch == "\\" and in_q == '"':
                buf += ch
                escaped = True
                continue
            if ch in ('"', "'"):
                if in_q == ch:
                    in_q = None
                elif in_q is None:
                    in_q = ch
                buf += ch
            elif ch == "," and in_q is None:
                if buf.strip():
                    items.append(_parse_toml_scalar(buf))
                buf = ""
            else:
                buf += ch
        if buf.strip():
            items.append(_parse_toml_scalar(buf))
        return items
    try:
        return int(val.replace("_", ""))
    except ValueError:
        pass
    try:
        return float(val.replace("_", ""))
    except ValueError:
        pass
    return val


def _parse_toml_fallback(text: str) -> dict[str, Any]:
    """Pure-Python subset TOML parser for Python 3.10 compatibility."""
    root: dict[str, Any] = {}
    cursor = root
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        cleaned = _strip_inline_comment(lines[i]).strip()
        i += 1
        if not cleaned:
            continue
        if cleaned.startswith("[") and cleaned.endswith("]"):
            header = cleaned[1:-1].strip()
            parts = [p.strip().strip('"').strip("'") for p in header.split(".") if p.strip()]
            cursor = root
            for part in parts:
                nxt = cursor.get(part)
                if not isinstance(nxt, dict):
                    nxt = {}
                    cursor[part] = nxt
                cursor = nxt
            continue
        if "=" not in cleaned:
            continue
        key, raw_val = cleaned.split("=", 1)
        key = key.strip().strip('"').strip("'")
        val_buf = raw_val.strip()
        # Handle multiline basic arrays.
        if val_buf.startswith("[") and not val_buf.endswith("]"):
            while i < len(lines) and "]" not in val_buf:
                nxt_line = _strip_inline_comment(lines[i]).strip()
                i += 1
                if nxt_line:
                    val_buf += " " + nxt_line
        cursor[key] = _parse_toml_scalar(val_buf)
    return root


def parse_toml(text: str) -> dict[str, Any]:
    if tomllib is not None:
        return tomllib.loads(text)
    return _parse_toml_fallback(text)


def parse_env(text: str) -> dict[str, str]:
    data: dict[str, str] = {}
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line[7:].strip()
        if "=" not in line:
            continue
        key, val = line.split("=", 1)
        key = key.strip()
        val = val.strip()
        if (val.startswith('"') and val.endswith('"')) or (val.startswith("'") and val.endswith("'")):
            if len(val) >= 2:
                val = val[1:-1]
        data[key] = val
    return data


def parse_ini(text: str) -> dict[str, Any]:
    cp = configparser.ConfigParser(interpolation=None)
    cp.optionxform = str  # preserve case
    cp.read_string(text)
    out: dict[str, Any] = {}
    if cp.defaults():
        out["DEFAULT"] = dict(cp.defaults())
    for section in cp.sections():
        out[section] = dict(cp.items(section))
    return out


def detect_format(path: str | Path, explicit: str | None = None) -> str:
    if explicit:
        fmt = explicit.lower().lstrip(".")
        if fmt not in ("json", "env", "ini", "toml"):
            raise ValueError(f"Unsupported format: {explicit}")
        return fmt
    p = Path(path)
    name = p.name.lower()
    if name == ".env" or name.startswith(".env.") or name.endswith(".env") or name.endswith(".env.example"):
        return "env"
    ext = p.suffix.lower().lstrip(".")
    if ext in ("json", "toml"):
        return ext
    if ext in ("ini", "cfg"):
        return "ini"
    return "json"


def load_config(path: str | Path, fmt: str | None = None) -> dict[str, Any]:
    p = Path(path)
    text = p.read_text(encoding="utf-8-sig")
    actual = detect_format(p, fmt)
    if actual == "json":
        obj = json.loads(text)
        return obj if isinstance(obj, dict) else {"_value": obj}
    if actual == "env":
        return parse_env(text)
    if actual == "toml":
        return parse_toml(text)
    return parse_ini(text)


def flatten_dict(data: dict[str, Any], prefix: str = "") -> dict[str, Any]:
    flat: dict[str, Any] = {}
    for k, v in data.items():
        full_key = f"{prefix}.{k}" if prefix else str(k)
        if isinstance(v, dict):
            flat.update(flatten_dict(v, full_key))
        else:
            flat[full_key] = v
    return flat


def diff_configs(a: dict[str, Any], b: dict[str, Any]) -> dict[str, Any]:
    fa = flatten_dict(a)
    fb = flatten_dict(b)
    added = {k: fb[k] for k in sorted(fb.keys() - fa.keys())}
    removed = {k: fa[k] for k in sorted(fa.keys() - fb.keys())}
    changed = {
        k: {"from": fa[k], "to": fb[k]}
        for k in sorted(fa.keys() & fb.keys())
        if fa[k] != fb[k]
    }
    return {"added": added, "removed": removed, "changed": changed}


def generate_env_template(text: str) -> str:
    out_lines: list[str] = []
    for raw in text.splitlines():
        stripped = raw.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            out_lines.append(raw)
            continue
        prefix = ""
        body = raw
        if stripped.startswith("export "):
            lead = raw[: raw.index("export ")]
            prefix = lead + "export "
            body = raw[len(prefix) :]
        key_part, val_part = body.split("=", 1)
        key = key_part.strip()
        val_clean = val_part.strip().strip('"').strip("'")

        is_sensitive = bool(_SENSITIVE_KEY_RE.search(key))
        has_url_creds = "://" in val_clean and "@" in val_clean.split("://", 1)[1].split("/", 1)[0]
        if is_sensitive or has_url_creds:
            new_val = f"<YOUR_{key.upper()}>"
        elif _SAFE_VAL_RE.match(val_clean) or (val_clean.startswith(("http://", "https://")) and not has_url_creds):
            new_val = val_clean
        else:
            new_val = f"<YOUR_{key.upper()}>"
        out_lines.append(f"{prefix}{key}={new_val}")
    return "\n".join(out_lines) + ("\n" if out_lines else "")


def check_env_against_example(env_map: dict[str, str], example_map: dict[str, str]) -> dict[str, list[str]]:
    missing = sorted(k for k in example_map if k not in env_map)
    empty = sorted(k for k in example_map if k in env_map and not str(env_map[k]).strip())
    extra = sorted(k for k in env_map if k not in example_map)
    return {"missing": missing, "empty": empty, "extra": extra}


def _toml_value(val: Any) -> str:
    if isinstance(val, bool):
        return "true" if val else "false"
    if isinstance(val, (int, float)):
        return str(val)
    if isinstance(val, list):
        return "[" + ", ".join(_toml_value(x) for x in val) + "]"
    return json.dumps(str(val), ensure_ascii=False)


def dump_config(data: dict[str, Any], fmt: str, *, indent: int = 2, sort_keys: bool = False) -> str:
    fmt = fmt.lower().lstrip(".")
    if fmt == "json":
        return json.dumps(data, ensure_ascii=False, indent=indent, sort_keys=sort_keys) + "\n"
    if fmt == "env":
        flat = flatten_dict(data)
        keys = sorted(flat) if sort_keys else list(flat)
        lines = []
        for k in keys:
            env_key = re.sub(r"[^A-Za-z0-9_]", "_", k).upper()
            val = "" if flat[k] is None else str(flat[k])
            if any(c in val for c in (" ", "#", "=")):
                val = json.dumps(val, ensure_ascii=False)
            lines.append(f"{env_key}={val}")
        return "\n".join(lines) + ("\n" if lines else "")
    if fmt == "ini":
        cp = configparser.ConfigParser(interpolation=None)
        cp.optionxform = str
        general: dict[str, str] = {}
        for k, v in data.items():
            if isinstance(v, dict):
                cp[k] = {str(sk): json.dumps(sv, ensure_ascii=False) if isinstance(sv, (list, dict)) else str(sv) for sk, sv in v.items()}
            else:
                general[str(k)] = json.dumps(v, ensure_ascii=False) if isinstance(v, (list, dict)) else str(v)
        if general:
            cp["DEFAULT"] = general
        from io import StringIO

        buf = StringIO()
        cp.write(buf)
        return buf.getvalue()
    if fmt == "toml":
        top_lines: list[str] = []
        sections: list[tuple[str, dict[str, Any]]] = []
        for k, v in data.items():
            if isinstance(v, dict):
                sections.append((str(k), v))
            else:
                top_lines.append(f"{k} = {_toml_value(v)}")
        out = list(top_lines)
        for sec_name, sec_dict in sections:
            if out:
                out.append("")
            out.append(f"[{sec_name}]")
            for sk, sv in flatten_dict(sec_dict).items():
                out.append(f"{sk} = {_toml_value(sv)}")
        return "\n".join(out) + ("\n" if out else "")
    raise ValueError(f"Unsupported output format: {fmt}")


def _write_output(content: str, output_path: str | None) -> None:
    if output_path:
        p = Path(output_path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")
    else:
        sys.stdout.write(content)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="cfgkit",
        description="Zero-dependency config & .env toolkit: diff, env-template, env-check, convert, format.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_diff = sub.add_parser("diff", help="Deep structural diff between two config files")
    p_diff.add_argument("file_a")
    p_diff.add_argument("file_b")
    p_diff.add_argument("--json", action="store_true")

    p_tmpl = sub.add_parser("env-template", help="Generate a safe .env.example template from a .env file")
    p_tmpl.add_argument("env_file")
    p_tmpl.add_argument("-o", "--output")

    p_chk = sub.add_parser("env-check", help="Check a .env file against a .env.example template")
    p_chk.add_argument("env_file")
    p_chk.add_argument("--example", required=True)
    p_chk.add_argument("--json", action="store_true")
    p_chk.add_argument("--strict", action="store_true", help="Exit 1 if any required keys are missing or empty")

    p_conv = sub.add_parser("convert", help="Convert between JSON, .env, INI, and TOML")
    p_conv.add_argument("input")
    p_conv.add_argument("-o", "--output")
    p_conv.add_argument("--from", dest="from_fmt", choices=("json", "env", "ini", "toml"))
    p_conv.add_argument("--to", dest="to_fmt", choices=("json", "env", "ini", "toml"))

    p_fmt = sub.add_parser("format", help="Validate and pretty-print a JSON file")
    p_fmt.add_argument("input")
    p_fmt.add_argument("--indent", type=int, default=2)
    p_fmt.add_argument("--sort-keys", action="store_true")
    p_fmt.add_argument("--in-place", action="store_true")
    p_fmt.add_argument("-o", "--output")

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    _configure_utf8_stdio()
    args = build_parser().parse_args(argv)

    if args.command == "diff":
        d = diff_configs(load_config(args.file_a), load_config(args.file_b))
        if args.json:
            print(json.dumps(d, ensure_ascii=False, indent=2))
        else:
            if not (d["added"] or d["removed"] or d["changed"]):
                print("No differences found.")
                return 0
            for k, v in d["added"].items():
                print(f"+ {k} = {v!r}")
            for k, v in d["removed"].items():
                print(f"- {k} = {v!r}")
            for k, pair in d["changed"].items():
                print(f"~ {k}: {pair['from']!r} -> {pair['to']!r}")
        return 0

    if args.command == "env-template":
        raw = Path(args.env_file).read_text(encoding="utf-8-sig")
        _write_output(generate_env_template(raw), args.output)
        return 0

    if args.command == "env-check":
        env_map = parse_env(Path(args.env_file).read_text(encoding="utf-8-sig"))
        ex_map = parse_env(Path(args.example).read_text(encoding="utf-8-sig"))
        report = check_env_against_example(env_map, ex_map)
        if args.json:
            print(json.dumps(report, ensure_ascii=False, indent=2))
        else:
            if not any(report.values()):
                print(f"OK — {len(ex_map)} key(s) matched.")
            else:
                for label, keys in (("Missing", report["missing"]), ("Empty", report["empty"]), ("Extra", report["extra"])):
                    if keys:
                        print(f"{label} ({len(keys)}): {', '.join(keys)}")
        if args.strict and (report["missing"] or report["empty"]):
            return 1
        return 0

    if args.command == "convert":
        data = load_config(args.input, args.from_fmt)
        target_fmt = detect_format(args.output or args.input, args.to_fmt)
        _write_output(dump_config(data, target_fmt), args.output)
        return 0

    if args.command == "format":
        p = Path(args.input)
        raw = p.read_text(encoding="utf-8-sig")
        try:
            parsed = json.loads(raw)
        except json.JSONDecodeError as exc:
            print(f"Invalid JSON in {p}: {exc.msg} (line {exc.lineno}, col {exc.colno})", file=sys.stderr)
            return 1
        formatted = json.dumps(parsed, ensure_ascii=False, indent=args.indent, sort_keys=args.sort_keys) + "\n"
        out_dest = str(p) if args.in_place else args.output
        _write_output(formatted, out_dest)
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())

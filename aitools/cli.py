#!/usr/bin/env python3
"""Simple CLI entry for ai-tools-notes."""

from __future__ import annotations

import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import importlib.util
import json
from pathlib import Path
import sys
from typing import Sequence
import webbrowser

from . import __version__

REPO_ROOT = Path(__file__).resolve().parent.parent
CTXPACK_PATH = REPO_ROOT / "tools" / "ctxpack" / "ctxpack.py"
CARD_DIR = REPO_ROOT / "tools" / "card-studio"
SRT_STUDIO_PATH = REPO_ROOT / "tools" / "srt-tool" / "srt_studio.py"
CODE_STATS_PATH = REPO_ROOT / "tools" / "code-stats" / "code_stats.py"
CFGKIT_PATH = REPO_ROOT / "tools" / "env-kit" / "cfgkit.py"
RELEASE_KIT_PATH = REPO_ROOT / "tools" / "release-helper" / "release_kit.py"
WORKFLOWS_DIR = REPO_ROOT / "workflows"


def _configure_utf8_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if callable(reconfigure):
            try:
                reconfigure(encoding="utf-8", errors="replace")
            except (OSError, ValueError):
                pass


def _load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Unable to load module {name} from {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def _cmd_list() -> int:
    print(f"ai-tools-notes {__version__}")
    print()
    print("AI & everyday tools:")
    print("  ctx    pack repo for LLMs, rough token count, mask keys  (tools/ctxpack/ctxpack.py)")
    print("  card   open local code / chat card maker in browser      (tools/card-studio/)")
    print("  srt    convert / split / shift / merge / check subtitles (tools/srt-tool/srt_studio.py)")
    print()
    print("Code helpers:")
    print("  stats  LOC count, Python AST complexity, TODO finder     (tools/code-stats/code_stats.py)")
    print("  cfg    JSON/.env/INI/TOML diff, template, check, convert (tools/env-kit/cfgkit.py)")
    print("  rel    commit lint, changelog markdown, SemVer bump      (tools/release-helper/release_kit.py)")
    print()
    print("ComfyUI workflows:")
    print("  wf     list all workflow JSONs in workflows/ and repo root")
    return 0


def _cmd_workflows() -> int:
    root_wf = REPO_ROOT / "workflow.json"
    items: list[tuple[str, str, int, int]] = []
    if root_wf.is_file():
        data = json.loads(root_wf.read_text(encoding="utf-8"))
        items.append(("root", "workflow.json", len(data.get("nodes", [])), len(data.get("links", []))))
    if WORKFLOWS_DIR.is_dir():
        for wf_path in sorted(WORKFLOWS_DIR.rglob("*.json")):
            rel = wf_path.relative_to(WORKFLOWS_DIR)
            cat = rel.parts[0] if len(rel.parts) > 1 else "general"
            data = json.loads(wf_path.read_text(encoding="utf-8"))
            items.append((cat, f"workflows/{rel.as_posix()}", len(data.get("nodes", [])), len(data.get("links", []))))
    if not items:
        print("No workflow JSON files found.")
        return 0
    for cat, rel_str, n_nodes, n_links in items:
        print(f"[{cat:<15}] {n_nodes:>2} nodes / {n_links:>2} links  {rel_str}")
    print(f"\n{len(items)} workflow files total. Drag any file into ComfyUI to open it.")
    return 0


def _cmd_card(argv: Sequence[str]) -> int:
    parser = argparse.ArgumentParser(prog="aitools card", description="Serve the local card maker page.")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--open", action="store_true")
    args = parser.parse_args(argv)

    if not CARD_DIR.is_dir():
        print(f"Directory not found: {CARD_DIR}", file=sys.stderr)
        return 1

    handler = partial(SimpleHTTPRequestHandler, directory=str(CARD_DIR))
    server = ThreadingHTTPServer((args.host, args.port), handler)
    url = f"http://{args.host}:{args.port}/"
    print(f"Serving at {url} (Ctrl+C to stop)")
    if args.open:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    _configure_utf8_stdio()
    args = list(sys.argv[1:] if argv is None else argv)
    if not args or args[0] in ("-h", "--help"):
        print("usage: aitools {list,ctx,card,srt,stats,cfg,rel,wf} [args...]")
        return 0

    cmd, rest = args[0], args[1:]
    if cmd in ("-V", "--version"):
        print(f"ai-tools-notes {__version__}")
        return 0
    if cmd == "list":
        return _cmd_list()
    if cmd in ("wf", "workflows"):
        return _cmd_workflows()
    if cmd == "ctx":
        return _load_module("aitools_ctxpack", CTXPACK_PATH).main(rest)
    if cmd == "card":
        return _cmd_card(rest)
    if cmd == "srt":
        return _load_module("aitools_srt_studio", SRT_STUDIO_PATH).main(rest)
    if cmd == "stats":
        return _load_module("aitools_code_stats", CODE_STATS_PATH).main(rest)
    if cmd == "cfg":
        return _load_module("aitools_cfgkit", CFGKIT_PATH).main(rest)
    if cmd == "rel":
        return _load_module("aitools_release_kit", RELEASE_KIT_PATH).main(rest)

    print(f"Unknown command: {cmd!r}. Try `python -m aitools list`.", file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())

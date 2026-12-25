#!/usr/bin/env python3
"""Unified CLI dispatcher for ai-tools-notes.

Usage:
  aitools list
  aitools ctx [ctxpack options...]
  aitools card [--host 127.0.0.1] [--port 8765] [--open]
  aitools srt [srt-studio command & options...]
"""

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
CTXPACK_PATH = REPO_ROOT / "tools" / "01-ai-context" / "ctxpack.py"
CARD_DIR = REPO_ROOT / "tools" / "02-visual-cards"
SRT_STUDIO_PATH = REPO_ROOT / "tools" / "03-subtitle-studio" / "srt_studio.py"
CODE_STATS_PATH = REPO_ROOT / "tools" / "04-code-metrics" / "code_stats.py"
CFGKIT_PATH = REPO_ROOT / "tools" / "05-config-toolkit" / "cfgkit.py"
RELEASE_KIT_PATH = REPO_ROOT / "tools" / "06-git-release-kit" / "release_kit.py"
WORKFLOWS_DIR = REPO_ROOT / "workflows"


def _load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Unable to load module {name} from {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def _cmd_list() -> int:
    print(f"ai-tools-notes v{__version__} — Categorized Zero-Dependency AI & Developer Toolkit")
    print("=" * 76)
    print("AI & Creator Tools:")
    print("  [01] ctx    AI Context Packer & Secret Redactor")
    print("              Path: tools/01-ai-context/ctxpack.py")
    print("              Run : python -m aitools ctx . --stats-only --budget 128000")
    print()
    print("  [02] card   Visual Cards Studio (Code / AI Chat / Markdown, Web)")
    print("              Path: tools/02-visual-cards/index.html")
    print("              Run : python -m aitools card --open")
    print()
    print("  [03] srt    Smart Subtitle Studio (SRT / VTT / ASS)")
    print("              Path: tools/03-subtitle-studio/srt_studio.py")
    print("              Run : python -m aitools srt check examples/sample_en.srt")
    print()
    print("Code & Developer Tools:")
    print("  [04] stats  Code Metrics, Python AST Complexity & TODO Scanner")
    print("              Path: tools/04-code-metrics/code_stats.py")
    print("              Run : python -m aitools stats . --complexity --todos")
    print()
    print("  [05] cfg    Config & .env Toolkit (diff, template, check, convert, format)")
    print("              Path: tools/05-config-toolkit/cfgkit.py")
    print("              Run : python -m aitools cfg env-template .env -o .env.example")
    print()
    print("  [06] rel    Git & Release Kit (lint-msg, changelog, bump)")
    print("              Path: tools/06-git-release-kit/release_kit.py")
    print("              Run : python -m aitools rel changelog --from-file examples/sample_commits.txt")
    print()
    print("ComfyUI Workflows:")
    print("  [WF] wf     ComfyUI Workflows Library (12+ categorized workflows + workflow.json)")
    print("              Path: workflows/ (docs: workflows/README.md)")
    print("              Run : python -m aitools wf")
    return 0


def _cmd_workflows() -> int:
    print(f"ComfyUI Workflows Library — {WORKFLOWS_DIR.name}/")
    print("=" * 76)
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
    print(f"{'CATEGORY':<22} {'NODES':>5} {'LINKS':>5}  FILE")
    print("-" * 76)
    for cat, rel_str, n_nodes, n_links in items:
        print(f"{cat:<22} {n_nodes:>5} {n_links:>5}  {rel_str}")
    print("-" * 76)
    print(f"Total: {len(items)} workflow JSON file(s). Drag and drop any file into ComfyUI.")
    return 0


def _cmd_card(argv: Sequence[str]) -> int:
    parser = argparse.ArgumentParser(
        prog="aitools card",
        description="Serve the local Visual Cards Studio web app (zero CDN, offline-ready).",
    )
    parser.add_argument("--host", default="127.0.0.1", help="Bind host (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=8765, help="Bind port (default: 8765)")
    parser.add_argument("--open", action="store_true", help="Open in default browser")
    args = parser.parse_args(argv)

    if not CARD_DIR.is_dir():
        print(f"error: web studio directory not found: {CARD_DIR}", file=sys.stderr)
        return 1

    handler = partial(SimpleHTTPRequestHandler, directory=str(CARD_DIR))
    server = ThreadingHTTPServer((args.host, args.port), handler)
    url = f"http://{args.host}:{args.port}/"
    print(f"Visual Cards Studio running at {url} (Ctrl+C to stop)")
    if args.open:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        server.server_close()
    return 0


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
    args = list(sys.argv[1:] if argv is None else argv)
    if not args or args[0] in ("-h", "--help"):
        print("usage: aitools {list,ctx,card,srt,stats,cfg,rel,wf} [options...]")
        print()
        print("commands:")
        print("  list     Show all categorized tools and quick commands")
        print("  ctx      Run 01-ai-context/ctxpack.py")
        print("  card     Launch 02-visual-cards local web server")
        print("  srt      Run 03-subtitle-studio/srt_studio.py")
        print("  stats    Run 04-code-metrics/code_stats.py")
        print("  cfg      Run 05-config-toolkit/cfgkit.py")
        print("  rel      Run 06-git-release-kit/release_kit.py")
        print("  wf       List all categorized ComfyUI workflow JSONs")
        print("  --version  Show version")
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
        mod = _load_module("aitools_ctxpack", CTXPACK_PATH)
        return mod.main(rest)
    if cmd == "card":
        return _cmd_card(rest)
    if cmd == "srt":
        mod = _load_module("aitools_srt_studio", SRT_STUDIO_PATH)
        return mod.main(rest)
    if cmd == "stats":
        mod = _load_module("aitools_code_stats", CODE_STATS_PATH)
        return mod.main(rest)
    if cmd == "cfg":
        mod = _load_module("aitools_cfgkit", CFGKIT_PATH)
        return mod.main(rest)
    if cmd == "rel":
        mod = _load_module("aitools_release_kit", RELEASE_KIT_PATH)
        return mod.main(rest)

    print(f"error: unknown command {cmd!r}. Run `aitools list` to see available tools.", file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())

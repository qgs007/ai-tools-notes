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
    print("常用 / AI 工具:")
    print("  ctx    打包代码给大模型 + 粗略算 token + 打码密钥  (tools/ctxpack/ctxpack.py)")
    print("  card   本地打开代码/对话卡片网页                  (tools/card-studio/)")
    print("  srt    字幕转格式 / 断句 / 对齐 / 双语合并 / 检查 (tools/srt-tool/srt_studio.py)")
    print()
    print("代码小工具:")
    print("  stats  数代码行 + Python 复杂度 + 捞 TODO/FIXME   (tools/code-stats/code_stats.py)")
    print("  cfg    JSON/.env/INI/TOML 对比、脱敏、校验、互转  (tools/env-kit/cfgkit.py)")
    print("  rel    提交格式检查 / 生成更新日志 / 改版本号     (tools/release-helper/release_kit.py)")
    print()
    print("ComfyUI 工作流:")
    print("  wf     列出 workflows/ 和根目录里的所有工作流 json")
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
        print("没找到工作流 json 文件")
        return 0
    for cat, rel_str, n_nodes, n_links in items:
        print(f"[{cat:<15}] {n_nodes:>2} 节点 / {n_links:>2} 连线  {rel_str}")
    print(f"\n共 {len(items)} 个工作流文件，拖进 ComfyUI 就能打开。")
    return 0


def _cmd_card(argv: Sequence[str]) -> int:
    parser = argparse.ArgumentParser(prog="aitools card", description="本地起一个静态服务打开卡片工具")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--open", action="store_true")
    args = parser.parse_args(argv)

    if not CARD_DIR.is_dir():
        print(f"找不到目录: {CARD_DIR}", file=sys.stderr)
        return 1

    handler = partial(SimpleHTTPRequestHandler, directory=str(CARD_DIR))
    server = ThreadingHTTPServer((args.host, args.port), handler)
    url = f"http://{args.host}:{args.port}/"
    print(f"已启动: {url} (Ctrl+C 退出)")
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
        print("用法: aitools {list,ctx,card,srt,stats,cfg,rel,wf} [参数...]")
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

    print(f"未知子命令: {cmd!r}，跑一下 `python -m aitools list` 看看", file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())

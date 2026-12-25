# ai-tools-notes

A bunch of ComfyUI workflows and small Python/browser scripts I keep putting together for AI and coding stuff. Mainly threw them on GitHub so I don't lose them when I reinstall Windows, and figured I'd leave the repo public in case someone else finds them useful.

All the Python tools use the standard library only (nothing to `pip install`), and the card maker runs completely locally in the browser with no external CDNs.

## What's in here

### AI & everyday tools

- **`tools/ctxpack/` (`aitools ctx`)** — Packs a project folder into Markdown, XML, or JSON so it's easier to paste into an LLM. Skips `.gitignore` entries, gives a rough token count, masks obvious-looking keys/tokens, and can dump a quick HTML breakdown page.
- **`tools/card-studio/` (`aitools card`)** — Offline code, AI chat, and Markdown card generator. Renders pure SVG and exports 2x PNG locally so you don't have to paste snippets into random web apps.
  - Live page: https://qgs007.github.io/ai-tools-notes/
- **`tools/srt-tool/` (`aitools srt`)** — Subtitle helper for SRT / VTT / ASS. Convert formats, split long lines on punctuation, shift or rescale timing, merge bilingual tracks, run quick checks (overlaps, fast reading speed, long lines), and export an HTML proofreading page.

### Code & dev helpers

- **`tools/code-stats/` (`aitools stats`)** — Counts code/comment/blank lines across common languages, uses Python's `ast` to spot long or deeply nested functions, and greps `TODO` / `FIXME` / `HACK` / `XXX` comments.
- **`tools/env-kit/` (`aitools cfg`)** — Small helper for JSON / `.env` / INI / TOML files: structural diff, generating a masked `.env.example`, checking for missing or empty env keys, converting between formats, and formatting JSON.
- **`tools/release-helper/` (`aitools rel`)** — Checks Conventional Commit messages, groups commit lines into a plain Markdown changelog, and bumps SemVer strings in `pyproject.toml`, `package.json`, or `__init__.py`.

### ComfyUI workflows

The original SDXL portrait workflow ([`workflow.json`](workflow.json)) is still right at the root untouched. I added 12 more under [`workflows/`](workflows/) grouped by what they do:

- `workflows/video/` — Qwen-style prompt + Wan2.1 T2V, Wan2.1 I2V (480p), first/last frame (FLF2V), and LTX-Video
- `workflows/t2i/` — Qwen-Image (good with text/posters), Flux.1-dev, and SDXL Base + Refiner
- `workflows/i2i/` — Qwen-Image-Edit instruction editing, SDXL img2img restyle, and SDXL inpaint
- `workflows/upscale-control/` — 4x-UltraSharp upscale + low-denoise polish, and ControlNet Canny for product shots

Check [`workflows/README.md`](workflows/README.md) for the exact model filenames and which `ComfyUI/models/...` folders they go into.

## Running things

Clone it and run through `python -m aitools` (or just copy out whichever single script you want):

```bash
git clone https://github.com/qgs007/ai-tools-notes.git
cd ai-tools-notes

# see all tools
python -m aitools list

# rough token check for a repo (redacts common secret patterns by default)
python -m aitools ctx . --stats-only --budget 128000

# open the card maker locally
python -m aitools card --open

# subtitle check & bilingual merge
python -m aitools srt check examples/sample_en.srt
python -m aitools srt merge examples/sample_en.srt examples/sample_es.srt -o out.ass --format ass

# line counts & python complexity check
python -m aitools stats . --complexity

# list all comfyui workflow json files
python -m aitools wf
```

If you want `aitools` on your PATH: `pip install -e .` (still zero external dependencies).

Tests:

```bash
python -m unittest discover -s tests -v
```

## Notes & rough edges

- Mostly written and tested on Windows with Python 3.12 (GitHub Actions also runs the tests on Ubuntu).
- Token counting in `ctxpack` is just a rough heuristic (chars / 4 for ASCII, chars / 1.5 for CJK) — fine for ballpark checks, not exact billing.
- Secret redaction is regex-based, so still glance over output before sharing anything sensitive.
- `card-studio` only has 8 themes right now and just one light theme (`Paper`). Good enough for my own posts for now.
- Model weights aren't stored in this repo, only the workflow JSONs.

## Stuff I might add later

- [ ] A couple more light themes and background image drag-and-drop in `card-studio`
- [ ] FPS-based offset helper in `srt-tool`
- [ ] Background removal / outpainting workflows in ComfyUI
- [ ] Direct clipboard copy option in `ctxpack`

## License

MIT

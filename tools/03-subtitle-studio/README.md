# 03 — Smart Subtitle Studio (`srt_studio.py`)

Zero-dependency Python CLI for subtitle conversion, smart splitting, timeline syncing, bilingual track merging, QA checks, and offline HTML proofreading previews.

零依赖字幕智能处理工具：支持 SRT / VTT / ASS 互转、长句按标点自然切分、时间轴平移与变速、中英双语合并、阅读速度/重叠/敏感词质检，以及离线交互式 HTML 校对页。

## Quick Start / 快速上手

```bash
# Convert SRT -> VTT or ASS
python tools/03-subtitle-studio/srt_studio.py convert examples/sample_en.srt -o out.vtt --format vtt

# Smart split long lines with proportional timing
python tools/03-subtitle-studio/srt_studio.py split examples/sample_en.srt --max-chars 38 -o split.srt

# Shift timeline (+1.5s) and scale speed (1.02x)
python tools/03-subtitle-studio/srt_studio.py shift examples/sample_en.srt --offset-ms 1500 --speed 1.02 -o synced.srt

# Merge bilingual EN + ZH tracks into styled dual-style ASS
python tools/03-subtitle-studio/srt_studio.py merge examples/sample_en.srt examples/sample_zh.srt -o bilingual.ass --format ass

# QA check (overlap, CPS, duration, line length, optional blocklist)
python tools/03-subtitle-studio/srt_studio.py check examples/sample_en.srt

# Generate offline interactive HTML proofreading preview
python tools/03-subtitle-studio/srt_studio.py preview examples/sample_en.srt -o preview.html

# Or via the unified CLI:
python -m aitools srt check examples/sample_en.srt
```

## Subcommands / 子命令

| Command | Purpose |
| ------- | ------- |
| `convert` | Convert between `.srt`, `.vtt`, and `.ass` |
| `split` | Break long cues at natural punctuation with proportional timing |
| `shift` | Shift start/end timestamps (`--offset-ms`) and/or rescale speed (`--speed`) |
| `merge` | Pair primary + secondary tracks by overlap / nearest gap |
| `check` | Flag `negative_duration`, `overlap`, `too_short`, `too_long`, `high_cps`, `line_too_long`, and `blocklist_match` |
| `preview` | Build a self-contained dark-mode HTML proofreading dashboard |

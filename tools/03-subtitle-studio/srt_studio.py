#!/usr/bin/env python3
"""Zero-dependency smart subtitle studio for SRT, VTT, and ASS files.

Supports format conversion, natural-punctuation smart line splitting,
timeline shifting/speed scaling, bilingual track merging, QA checks
(overlap, CPS, duration, line length, blocklist), and an offline HTML viewer.
"""

from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass
import html
import json
from pathlib import Path
import re
import sys
from typing import Sequence

_SRT_TIME_RE = re.compile(r"(\d{1,2}):(\d{2}):(\d{2})[,.](\d{3})")
_VTT_TIME_RE = re.compile(r"(?:(\d{1,2}):)?(\d{2}):(\d{2})\.(\d{3})")
_ASS_TIME_RE = re.compile(r"(\d+):(\d{2}):(\d{2})\.(\d{2})")
_TAG_RE = re.compile(r"<[^>]+>|\{[^}]*\}")
_SPLIT_PUNCT = "。！？.!?;；,，、:："


@dataclass
class Cue:
    index: int
    start_ms: int
    end_ms: int
    text: str


@dataclass
class QAIssue:
    cue_index: int
    severity: str  # "error" | "warning"
    code: str
    message: str


def _parse_hms_ms(h: str | None, m: str, s: str, ms: str) -> int:
    hours = int(h) if h else 0
    return ((hours * 3600) + (int(m) * 60) + int(s)) * 1000 + int(ms)


def format_srt_time(ms: int) -> str:
    ms = max(0, int(ms))
    hours, rem = divmod(ms, 3_600_000)
    minutes, rem = divmod(rem, 60_000)
    seconds, millis = divmod(rem, 1_000)
    return f"{hours:02d}:{minutes:02d}:{seconds:02d},{millis:03d}"


def format_vtt_time(ms: int) -> str:
    return format_srt_time(ms).replace(",", ".")


def format_ass_time(ms: int) -> str:
    ms = max(0, int(ms))
    hours, rem = divmod(ms, 3_600_000)
    minutes, rem = divmod(rem, 60_000)
    seconds, millis = divmod(rem, 1_000)
    centis = millis // 10
    return f"{hours}:{minutes:02d}:{seconds:02d}.{centis:02d}"


def detect_format(path: str | Path, explicit: str | None = None) -> str:
    if explicit:
        fmt = explicit.lower().lstrip(".")
        if fmt not in ("srt", "vtt", "ass"):
            raise ValueError(f"Unsupported subtitle format: {explicit}")
        return fmt
    ext = Path(path).suffix.lower().lstrip(".")
    if ext in ("srt", "vtt", "ass", "ssa"):
        return "ass" if ext == "ssa" else ext
    return "srt"


def _normalize_text(raw: str) -> str:
    return raw.replace("\ufeff", "").replace("\r\n", "\n").replace("\r", "\n")


def parse_srt(content: str) -> list[Cue]:
    text = _normalize_text(content).strip()
    if not text:
        return []
    blocks = re.split(r"\n{2,}", text)
    cues: list[Cue] = []
    for block in blocks:
        lines = [ln for ln in block.split("\n") if ln.strip() != ""]
        if not lines:
            continue
        time_idx = -1
        for i, ln in enumerate(lines[:2]):
            if "-->" in ln:
                time_idx = i
                break
        if time_idx == -1:
            continue
        time_line = lines[time_idx]
        left, right = time_line.split("-->", 1)
        m1 = _SRT_TIME_RE.search(left)
        m2 = _SRT_TIME_RE.search(right)
        if not (m1 and m2):
            continue
        start_ms = _parse_hms_ms(*m1.groups())
        end_ms = _parse_hms_ms(*m2.groups())
        cue_text = "\n".join(lines[time_idx + 1 :]).strip()
        cues.append(Cue(index=len(cues) + 1, start_ms=start_ms, end_ms=end_ms, text=cue_text))
    return cues


def parse_vtt(content: str) -> list[Cue]:
    text = _normalize_text(content).strip()
    if not text:
        return []
    # Strip optional WEBVTT header block.
    blocks = re.split(r"\n{2,}", text)
    cues: list[Cue] = []
    for block in blocks:
        lines = [ln for ln in block.split("\n") if ln.strip() != ""]
        if not lines:
            continue
        first = lines[0].strip()
        if first.startswith("WEBVTT") or first.startswith("NOTE") or first.startswith("STYLE"):
            continue
        time_idx = -1
        for i, ln in enumerate(lines[:2]):
            if "-->" in ln:
                time_idx = i
                break
        if time_idx == -1:
            continue
        left, right = lines[time_idx].split("-->", 1)
        m1 = _VTT_TIME_RE.search(left)
        m2 = _VTT_TIME_RE.search(right)
        if not (m1 and m2):
            continue
        start_ms = _parse_hms_ms(*m1.groups())
        end_ms = _parse_hms_ms(*m2.groups())
        cue_text = "\n".join(lines[time_idx + 1 :]).strip()
        cues.append(Cue(index=len(cues) + 1, start_ms=start_ms, end_ms=end_ms, text=cue_text))
    return cues


def parse_ass(content: str) -> list[Cue]:
    text = _normalize_text(content)
    cues: list[Cue] = []
    in_events = False
    format_fields: list[str] = []
    for raw_line in text.split("\n"):
        line = raw_line.strip()
        if line.startswith("[") and line.endswith("]"):
            in_events = line.lower() == "[events]"
            continue
        if not in_events or not line:
            continue
        if line.startswith("Format:"):
            format_fields = [f.strip().lower() for f in line[7:].split(",")]
            continue
        if line.startswith("Dialogue:"):
            payload = line[9:].lstrip()
            parts = payload.split(",", len(format_fields) - 1) if format_fields else payload.split(",", 9)
            if len(parts) < 3:
                continue
            start_idx = format_fields.index("start") if "start" in format_fields else 1
            end_idx = format_fields.index("end") if "end" in format_fields else 2
            text_idx = format_fields.index("text") if "text" in format_fields else len(parts) - 1
            m1 = _ASS_TIME_RE.search(parts[start_idx])
            m2 = _ASS_TIME_RE.search(parts[end_idx])
            if not (m1 and m2):
                continue
            s_ms = ((int(m1.group(1)) * 3600) + (int(m1.group(2)) * 60) + int(m1.group(3))) * 1000 + int(m1.group(4)) * 10
            e_ms = ((int(m2.group(1)) * 3600) + (int(m2.group(2)) * 60) + int(m2.group(3))) * 1000 + int(m2.group(4)) * 10
            raw_t = parts[text_idx].replace("\\N", "\n").replace("\\n", "\n")
            cues.append(Cue(index=len(cues) + 1, start_ms=s_ms, end_ms=e_ms, text=raw_t.strip()))
    return cues


def load_subtitles(path: str | Path, fmt: str | None = None) -> list[Cue]:
    p = Path(path)
    actual_fmt = detect_format(p, fmt)
    content = p.read_text(encoding="utf-8-sig", errors="replace")
    if actual_fmt == "vtt":
        return parse_vtt(content)
    if actual_fmt == "ass":
        return parse_ass(content)
    return parse_srt(content)


def format_srt(cues: Sequence[Cue]) -> str:
    blocks = []
    for idx, cue in enumerate(cues, start=1):
        blocks.append(f"{idx}\n{format_srt_time(cue.start_ms)} --> {format_srt_time(cue.end_ms)}\n{cue.text}")
    return "\n\n".join(blocks) + ("\n" if blocks else "")


def format_vtt(cues: Sequence[Cue]) -> str:
    lines = ["WEBVTT", ""]
    for cue in cues:
        lines.append(f"{format_vtt_time(cue.start_ms)} --> {format_vtt_time(cue.end_ms)}")
        lines.append(cue.text)
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def format_ass(cues: Sequence[Cue], *, bilingual: bool = False) -> str:
    header = [
        "[Script Info]",
        "Title: Generated by srt_studio",
        "ScriptType: v4.00+",
        "WrapStyle: 0",
        "ScaledBorderAndShadow: yes",
        "PlayResX: 1920",
        "PlayResY: 1080",
        "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        "Style: Default,Arial,54,&H00FFFFFF,&H000000FF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,2.5,1,2,40,40,48,1",
        "Style: Secondary,Arial,40,&H00A8E6FF,&H000000FF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,2.0,1,2,40,40,18,1",
        "",
        "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    ]
    events: list[str] = []
    for cue in cues:
        s = format_ass_time(cue.start_ms)
        e = format_ass_time(cue.end_ms)
        if bilingual and "\n" in cue.text:
            top, bottom = cue.text.split("\n", 1)
            top_ass = top.replace("\n", "\\N")
            bot_ass = bottom.replace("\n", "\\N")
            events.append(f"Dialogue: 0,{s},{e},Default,,0,0,0,,{top_ass}{{\\rSecondary}}\\N{bot_ass}")
        else:
            txt = cue.text.replace("\n", "\\N")
            events.append(f"Dialogue: 0,{s},{e},Default,,0,0,0,,{txt}")
    return "\n".join(header + events) + "\n"


def dump_subtitles(cues: Sequence[Cue], fmt: str, *, bilingual: bool = False) -> str:
    fmt = fmt.lower().lstrip(".")
    if fmt == "vtt":
        return format_vtt(cues)
    if fmt == "ass":
        return format_ass(cues, bilingual=bilingual)
    return format_srt(cues)


def _split_text_natural(text: str, max_chars: int) -> list[str]:
    clean = " ".join(ln.strip() for ln in text.splitlines() if ln.strip())
    if len(clean) <= max_chars:
        return [clean] if clean else [""]

    chunks: list[str] = []
    remaining = clean
    while len(remaining) > max_chars:
        window = remaining[: max_chars + 1]
        cut = -1
        # 1. Prefer natural punctuation closest to end of window (past 35% of max_chars).
        min_pos = max(1, int(max_chars * 0.35))
        for i in range(len(window) - 1, min_pos - 1, -1):
            if window[i] in _SPLIT_PUNCT:
                cut = i + 1
                break
        # 2. Fall back to whitespace boundary.
        if cut == -1:
            space_idx = window.rfind(" ", min_pos)
            if space_idx != -1:
                cut = space_idx
        # 3. Hard split at max_chars.
        if cut == -1:
            cut = max_chars
        part = remaining[:cut].strip()
        if part:
            chunks.append(part)
        remaining = remaining[cut:].strip()
    if remaining:
        chunks.append(remaining)
    return chunks or [clean]


def split_long_cues(cues: Sequence[Cue], max_chars: int = 42) -> list[Cue]:
    """Split cues longer than max_chars proportionally across time."""
    if max_chars <= 0:
        raise ValueError("max_chars must be positive")
    output: list[Cue] = []
    for cue in cues:
        parts = _split_text_natural(cue.text, max_chars)
        if len(parts) <= 1:
            output.append(Cue(index=len(output) + 1, start_ms=cue.start_ms, end_ms=cue.end_ms, text=parts[0]))
            continue
        total_len = sum(max(1, len(p)) for p in parts)
        total_dur = max(len(parts), cue.end_ms - cue.start_ms)
        cursor = cue.start_ms
        for idx, part in enumerate(parts):
            if idx == len(parts) - 1:
                end_ms = max(cursor + 1, cue.end_ms)
            else:
                share = max(1, int(round(total_dur * (max(1, len(part)) / total_len))))
                end_ms = min(cue.end_ms - (len(parts) - idx - 1), cursor + share)
                end_ms = max(cursor + 1, end_ms)
            output.append(Cue(index=len(output) + 1, start_ms=cursor, end_ms=end_ms, text=part))
            cursor = end_ms
    return output


def shift_cues(cues: Sequence[Cue], offset_ms: int = 0, speed: float = 1.0) -> list[Cue]:
    """Shift timestamps by offset_ms and scale by speed factor (>0)."""
    if speed <= 0:
        raise ValueError("speed must be greater than 0")
    output: list[Cue] = []
    for cue in cues:
        new_start = max(0, int(round(cue.start_ms * speed + offset_ms)))
        new_end = max(new_start + 1, int(round(cue.end_ms * speed + offset_ms)))
        output.append(Cue(index=len(output) + 1, start_ms=new_start, end_ms=new_end, text=cue.text))
    return output


def _overlap_ms(a: Cue, b: Cue) -> int:
    return max(0, min(a.end_ms, b.end_ms) - max(a.start_ms, b.start_ms))


def _edge_gap_ms(a: Cue, b: Cue) -> int:
    if a.end_ms < b.start_ms:
        return b.start_ms - a.end_ms
    if b.end_ms < a.start_ms:
        return a.start_ms - b.end_ms
    return 0


def merge_bilingual(
    primary: Sequence[Cue],
    secondary: Sequence[Cue],
    *,
    order: str = "primary-top",
    max_gap_ms: int = 500,
) -> list[Cue]:
    """Merge primary and secondary subtitle tracks by overlap or nearest timing."""
    used_secondary: set[int] = set()
    merged: list[Cue] = []

    for p in primary:
        best_idx = -1
        best_score = (-1, float("inf"))  # (overlap_ms, -gap_ms)
        for j, s in enumerate(secondary):
            if j in used_secondary:
                continue
            ov = _overlap_ms(p, s)
            gap = _edge_gap_ms(p, s)
            if ov == 0 and gap > max_gap_ms:
                continue
            score = (ov, -gap)
            if score > best_score:
                best_score = score
                best_idx = j

        if best_idx != -1:
            used_secondary.add(best_idx)
            s_text = secondary[best_idx].text.strip()
            p_text = p.text.strip()
            combined = f"{p_text}\n{s_text}" if order == "primary-top" else f"{s_text}\n{p_text}"
        else:
            combined = p.text.strip()
        merged.append(Cue(index=len(merged) + 1, start_ms=p.start_ms, end_ms=p.end_ms, text=combined))
    return merged


def _visible_text(text: str) -> str:
    return _TAG_RE.sub("", text).strip()


def check_cues(
    cues: Sequence[Cue],
    *,
    max_cps: float = 20.0,
    max_line_chars: int = 42,
    min_duration_ms: int = 400,
    max_duration_ms: int = 7000,
    blocklist: Sequence[str] | None = None,
) -> list[QAIssue]:
    """Run timing, readability, overlap, and optional blocklist QA checks."""
    issues: list[QAIssue] = []
    terms = [t.strip().lower() for t in (blocklist or []) if t.strip()]
    prev_end = -1

    for cue in cues:
        dur_ms = cue.end_ms - cue.start_ms
        if dur_ms <= 0:
            issues.append(QAIssue(cue.index, "error", "negative_duration", f"Duration is {dur_ms}ms (end <= start)."))
        else:
            if dur_ms < min_duration_ms:
                issues.append(QAIssue(cue.index, "warning", "too_short", f"Duration {dur_ms}ms < {min_duration_ms}ms."))
            if dur_ms > max_duration_ms:
                issues.append(QAIssue(cue.index, "warning", "too_long", f"Duration {dur_ms}ms > {max_duration_ms}ms."))

        if prev_end > cue.start_ms:
            issues.append(
                QAIssue(
                    cue.index,
                    "error",
                    "overlap",
                    f"Overlaps previous cue by {prev_end - cue.start_ms}ms.",
                )
            )
        prev_end = max(prev_end, cue.end_ms)

        visible = _visible_text(cue.text)
        flat_len = len(visible.replace("\n", ""))
        if dur_ms > 0:
            cps = flat_len / (dur_ms / 1000.0)
            if cps > max_cps:
                issues.append(QAIssue(cue.index, "warning", "high_cps", f"Reading speed {cps:.1f} CPS > {max_cps:.1f}."))

        for line in visible.split("\n"):
            if len(line.strip()) > max_line_chars:
                issues.append(
                    QAIssue(
                        cue.index,
                        "warning",
                        "line_too_long",
                        f"Line length {len(line.strip())} > {max_line_chars} chars.",
                    )
                )

        if terms:
            low = visible.lower()
            for term in terms:
                if term in low:
                    issues.append(QAIssue(cue.index, "warning", "blocklist_match", f"Contains blocked term: {term!r}."))

    return issues


def render_preview_html(cues: Sequence[Cue], issues: Sequence[QAIssue], title: str = "Subtitle Preview") -> str:
    esc = html.escape
    by_cue: dict[int, list[QAIssue]] = {}
    for iss in issues:
        by_cue.setdefault(iss.cue_index, []).append(iss)

    total_dur_s = max((c.end_ms for c in cues), default=0) / 1000.0
    error_count = sum(1 for i in issues if i.severity == "error")
    warn_count = sum(1 for i in issues if i.severity == "warning")

    cue_payload = []
    for c in cues:
        dur_ms = max(0, c.end_ms - c.start_ms)
        vis_len = len(_visible_text(c.text).replace("\n", ""))
        cps = (vis_len / (dur_ms / 1000.0)) if dur_ms > 0 else 0.0
        cue_issues = by_cue.get(c.index, [])
        badge_html = "".join(
            f'<span class="tag {esc(i.severity)}" title="{esc(i.message)}">{esc(i.code)}</span>'
            for i in cue_issues
        )
        cls = "cue has-issue" if cue_issues else "cue"
        search_txt = esc((c.text + " " + " ".join(i.code + " " + i.message for i in cue_issues)).lower())
        cue_payload.append(
            f'<article class="{cls}" data-issue="{1 if cue_issues else 0}" data-search="{search_txt}">'
            f'<div class="cue-head">'
            f'<span class="idx">#{c.index}</span>'
            f'<span class="time">{format_srt_time(c.start_ms)} &rarr; {format_srt_time(c.end_ms)}</span>'
            f'<span class="meta">{dur_ms}ms &middot; {cps:.1f} CPS</span>'
            f"</div>"
            f'<div class="cue-text">{esc(c.text).replace(chr(10), "<br>")}</div>'
            f'{f"<div class=tags>{badge_html}</div>" if badge_html else ""}'
            f"</article>"
        )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title>
<style>
  :root {{
    color-scheme: dark;
    --bg: #0b1020;
    --card: #121a30;
    --border: #243252;
    --text: #e6ecff;
    --muted: #93a4cc;
    --accent: #60a5fa;
    --warn: #fbbf24;
    --err: #fb7185;
  }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; padding: 28px 18px; background: var(--bg); color: var(--text); font-family: ui-sans-serif, system-ui, -apple-system, sans-serif; }}
  .wrap {{ max-width: 960px; margin: 0 auto; }}
  h1 {{ margin: 0 0 18px; font-size: 22px; }}
  .kpis {{ display: grid; grid-template-columns: repeat(auto-fit,minmax(160px,1fr)); gap: 12px; margin-bottom: 18px; }}
  .kpi {{ background: var(--card); border: 1px solid var(--border); border-radius: 12px; padding: 14px 16px; }}
  .kpi .label {{ font-size: 11.5px; color: var(--muted); text-transform: uppercase; letter-spacing: .04em; }}
  .kpi .val {{ font-size: 24px; font-weight: 700; margin-top: 4px; }}
  .toolbar {{ display: flex; flex-wrap: wrap; gap: 10px; margin-bottom: 16px; }}
  input[type=search] {{ flex: 1; min-width: 200px; background: var(--card); color: var(--text); border: 1px solid var(--border); border-radius: 8px; padding: 9px 12px; font-size: 13.5px; }}
  button {{ background: var(--card); color: var(--text); border: 1px solid var(--border); border-radius: 8px; padding: 8px 14px; font-size: 13px; cursor: pointer; }}
  button.active {{ background: #1d4ed8; border-color: #3b82f6; }}
  .list {{ display: flex; flex-direction: column; gap: 10px; }}
  .cue {{ background: var(--card); border: 1px solid var(--border); border-radius: 10px; padding: 12px 14px; }}
  .cue.has-issue {{ border-color: rgba(251,191,36,.5); }}
  .cue-head {{ display: flex; flex-wrap: wrap; gap: 12px; align-items: center; font-size: 12px; color: var(--muted); margin-bottom: 6px; }}
  .idx {{ color: var(--accent); font-weight: 700; }}
  .time {{ font-family: ui-monospace, monospace; }}
  .cue-text {{ font-size: 15px; line-height: 1.5; }}
  .tags {{ margin-top: 8px; display: flex; flex-wrap: wrap; gap: 6px; }}
  .tag {{ font-size: 11px; padding: 2px 8px; border-radius: 999px; font-weight: 600; }}
  .tag.warning {{ background: rgba(251,191,36,.15); color: var(--warn); }}
  .tag.error {{ background: rgba(251,113,133,.18); color: var(--err); }}
  .hidden {{ display: none !important; }}
</style>
</head>
<body>
<div class="wrap">
  <h1>{esc(title)}</h1>
  <div class="kpis">
    <div class="kpi"><div class="label">Total Cues</div><div class="val">{len(cues)}</div></div>
    <div class="kpi"><div class="label">Duration</div><div class="val">{total_dur_s:.1f}s</div></div>
    <div class="kpi"><div class="label">Errors</div><div class="val" style="color:var(--err)">{error_count}</div></div>
    <div class="kpi"><div class="label">Warnings</div><div class="val" style="color:var(--warn)">{warn_count}</div></div>
  </div>
  <div class="toolbar">
    <input id="q" type="search" placeholder="Search subtitle text or issue code...">
    <button id="btnAll" class="active" type="button">All ({len(cues)})</button>
    <button id="btnIssues" type="button">Issues ({len(by_cue)})</button>
  </div>
  <section class="list" id="cueList">
    {"".join(cue_payload)}
  </section>
</div>
<script>
(function() {{
  var mode = 'all';
  var q = document.getElementById('q');
  var btnAll = document.getElementById('btnAll');
  var btnIssues = document.getElementById('btnIssues');
  var items = Array.prototype.slice.call(document.querySelectorAll('.cue'));
  function apply() {{
    var term = q.value.trim().toLowerCase();
    items.forEach(function(el) {{
      var issueOk = mode === 'all' || el.dataset.issue === '1';
      var textOk = !term || el.dataset.search.indexOf(term) !== -1;
      el.classList.toggle('hidden', !(issueOk && textOk));
    }});
  }}
  btnAll.onclick = function() {{ mode = 'all'; btnAll.classList.add('active'); btnIssues.classList.remove('active'); apply(); }};
  btnIssues.onclick = function() {{ mode = 'issues'; btnIssues.classList.add('active'); btnAll.classList.remove('active'); apply(); }};
  q.oninput = apply;
}})();
</script>
</body>
</html>
"""


def _write_output(content: str, output_path: str | None) -> None:
    if output_path:
        p = Path(output_path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")
    else:
        sys.stdout.write(content)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="srt-studio",
        description="Zero-dependency subtitle toolkit: convert, split, shift, merge, check, and preview SRT/VTT/ASS.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_conv = sub.add_parser("convert", help="Convert between SRT, VTT, and ASS")
    p_conv.add_argument("input")
    p_conv.add_argument("-o", "--output")
    p_conv.add_argument("--format", choices=("srt", "vtt", "ass"), help="Target output format")

    p_split = sub.add_parser("split", help="Smart-split long subtitle cues at natural punctuation")
    p_split.add_argument("input")
    p_split.add_argument("-o", "--output")
    p_split.add_argument("--max-chars", type=int, default=42)
    p_split.add_argument("--format", choices=("srt", "vtt", "ass"))

    p_shift = sub.add_parser("shift", help="Shift and/or scale subtitle timestamps")
    p_shift.add_argument("input")
    p_shift.add_argument("-o", "--output")
    p_shift.add_argument("--offset-ms", type=int, default=0)
    p_shift.add_argument("--speed", type=float, default=1.0)
    p_shift.add_argument("--format", choices=("srt", "vtt", "ass"))

    p_merge = sub.add_parser("merge", help="Merge two subtitle tracks into bilingual subtitles")
    p_merge.add_argument("primary")
    p_merge.add_argument("secondary")
    p_merge.add_argument("-o", "--output")
    p_merge.add_argument("--order", choices=("primary-top", "secondary-top"), default="primary-top")
    p_merge.add_argument("--max-gap-ms", type=int, default=500)
    p_merge.add_argument("--format", choices=("srt", "vtt", "ass"))

    p_check = sub.add_parser("check", help="Run timing, overlap, CPS, line-length, and blocklist QA")
    p_check.add_argument("input")
    p_check.add_argument("--max-cps", type=float, default=20.0)
    p_check.add_argument("--max-line-chars", type=int, default=42)
    p_check.add_argument("--min-duration-ms", type=int, default=400)
    p_check.add_argument("--max-duration-ms", type=int, default=7000)
    p_check.add_argument("--blocklist", help="Optional newline-separated blocklist file")
    p_check.add_argument("--json", action="store_true", help="Emit JSON report")

    p_prev = sub.add_parser("preview", help="Generate an offline HTML proofreading viewer")
    p_prev.add_argument("input")
    p_prev.add_argument("-o", "--output", required=True)
    p_prev.add_argument("--max-cps", type=float, default=20.0)
    p_prev.add_argument("--max-line-chars", type=int, default=42)
    p_prev.add_argument("--blocklist")

    return parser


def _load_blocklist(path: str | None) -> list[str]:
    if not path:
        return []
    p = Path(path)
    if not p.is_file():
        return []
    return [ln.strip() for ln in p.read_text(encoding="utf-8", errors="replace").splitlines() if ln.strip() and not ln.startswith("#")]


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

    if args.command == "convert":
        cues = load_subtitles(args.input)
        target_fmt = detect_format(args.output or args.input, args.format)
        _write_output(dump_subtitles(cues, target_fmt), args.output)
        return 0

    if args.command == "split":
        cues = split_long_cues(load_subtitles(args.input), max_chars=args.max_chars)
        target_fmt = detect_format(args.output or args.input, args.format)
        _write_output(dump_subtitles(cues, target_fmt), args.output)
        return 0

    if args.command == "shift":
        cues = shift_cues(load_subtitles(args.input), offset_ms=args.offset_ms, speed=args.speed)
        target_fmt = detect_format(args.output or args.input, args.format)
        _write_output(dump_subtitles(cues, target_fmt), args.output)
        return 0

    if args.command == "merge":
        primary = load_subtitles(args.primary)
        secondary = load_subtitles(args.secondary)
        merged = merge_bilingual(primary, secondary, order=args.order, max_gap_ms=args.max_gap_ms)
        target_fmt = detect_format(args.output or args.primary, args.format)
        _write_output(dump_subtitles(merged, target_fmt, bilingual=True), args.output)
        return 0

    if args.command == "check":
        cues = load_subtitles(args.input)
        blocklist = _load_blocklist(args.blocklist)
        issues = check_cues(
            cues,
            max_cps=args.max_cps,
            max_line_chars=args.max_line_chars,
            min_duration_ms=args.min_duration_ms,
            max_duration_ms=args.max_duration_ms,
            blocklist=blocklist,
        )
        if args.json:
            print(json.dumps({"cues": len(cues), "issues": [asdict(i) for i in issues]}, ensure_ascii=False, indent=2))
        else:
            if not issues:
                print(f"OK — {len(cues)} cues checked, 0 issues found.")
            else:
                print(f"Checked {len(cues)} cues — {len(issues)} issue(s) found:")
                for i in issues:
                    print(f"  [{i.severity.upper()}] Cue #{i.cue_index} ({i.code}): {i.message}")
        return 0

    if args.command == "preview":
        cues = load_subtitles(args.input)
        blocklist = _load_blocklist(args.blocklist)
        issues = check_cues(cues, max_cps=args.max_cps, max_line_chars=args.max_line_chars, blocklist=blocklist)
        html_out = render_preview_html(cues, issues, title=f"Subtitle Preview — {Path(args.input).name}")
        _write_output(html_out, args.output)
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())

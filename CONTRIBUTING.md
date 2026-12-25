# Contributing to ai-tools-notes

Thank you for helping improve `ai-tools-notes`!

## Guiding Principles

1. **Zero external runtime dependencies**: Python tools must use only the Python 3.10+ standard library. The Web studio (`tools/02-visual-cards/`) must run 100% locally with no CDN links or build step.
2. **Privacy-first**: Never phone home, never send user code/text/subtitles to external servers.
3. **Clear categorization**: Keep each tool self-contained under its numbered folder in `tools/`:
   - `tools/01-ai-context/` — Context packing, token budgeting, and secret redaction
   - `tools/02-visual-cards/` — Local web card generator for code, AI chats, and markdown
   - `tools/03-subtitle-studio/` — Subtitle conversion, splitting, syncing, merging, QA, and preview
   - `workflows/` — AI workflow documentation and references (root `workflow.json` is preserved for existing links)

## Local Setup & Testing

```bash
git clone https://github.com/qgs007/ai-tools-notes.git
cd ai-tools-notes
python -m unittest discover -s tests -v
python -m aitools list
```

## Pull Request Checklist

- [ ] No external runtime dependencies or CDN URLs introduced.
- [ ] Unit tests added or updated for new behavior.
- [ ] All tests pass (`python -m unittest discover -s tests -v`).
- [ ] Documentation updated (`README.md` / `README.zh-CN.md` / category `README.md`).
- [ ] No real credentials or API keys included anywhere (construct synthetic test secrets dynamically).

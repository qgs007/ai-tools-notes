# Security Policy

## Privacy-First Design

All tools in `ai-tools-notes` execute strictly on your local machine or inside your own browser:

- **`ctxpack` (`tools/01-ai-context/ctxpack.py`)**: Scans local files only. Redacts common credential patterns by default (`--no-redact` explicitly opts out).
- **Visual Cards Studio (`tools/02-visual-cards/`)**: Pure HTML/CSS/JS running client-side with zero external network calls, zero trackers, and pure SVG/Canvas export.
- **Subtitle Studio (`tools/03-subtitle-studio/srt_studio.py`)**: Processes local subtitle files offline only.

## Reporting a Vulnerability

If you discover a security issue (for example, a secret redaction bypass or HTML escaping issue in generated reports/previews), please open a private security advisory on GitHub or open an issue describing the reproduction steps without including real credentials.

## Supported Versions

| Version | Supported |
| ------- | --------- |
| 1.x     | Yes       |

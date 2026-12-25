(function () {
  "use strict";

  const I18N = {
    en: {
      appTitle: "Visual Cards Studio",
      appSubtitle: "100% local & privacy-first — zero uploads, zero CDN",
      copySvg: "Copy SVG",
      downloadSvg: "Export SVG",
      downloadPng: "Export PNG (2x)",
      modeLabel: "Card Mode",
      modeCode: "Code",
      modeChat: "AI Chat",
      modeMarkdown: "Markdown",
      contentLabel: "Content",
      loadSample: "Load sample",
      syntaxLabel: "Syntax Language",
      themeLabel: "Theme (8)",
      aspectLabel: "Aspect Ratio",
      chromeLabel: "Window Style",
      titleLabel: "Window Title",
      watermarkLabel: "Watermark",
      paddingLabel: "Padding",
      fontSizeLabel: "Font Size",
      radiusLabel: "Corner Radius",
      lineNumbersLabel: "Show line numbers",
      privacyNote: "Rendered as pure SVG locally in your browser. PNG export uses 2x Canvas with zero network requests.",
      hintCode: "Paste any code snippet. Highlighting runs completely locally.",
      hintChat: "Use prefixes like 'User:' / 'AI:' (or '用户:' / '助手:') on each message block.",
      hintMarkdown: "Supports # Heading, ## Subheading, - bullet, > quote, **bold**, and `inline code`.",
      copied: "SVG copied to clipboard!",
      exportedSvg: "Exported card.svg",
      exportedPng: "Exported card.png (2x)",
      copyFallback: "Clipboard unavailable — please use Export SVG.",
    },
    zh: {
      appTitle: "视觉卡片工坊",
      appSubtitle: "100% 本地运行、隐私优先 — 零上传、零 CDN",
      copySvg: "复制 SVG",
      downloadSvg: "导出 SVG",
      downloadPng: "导出高清 PNG (2x)",
      modeLabel: "卡片模式",
      modeCode: "代码卡片",
      modeChat: "AI 对话",
      modeMarkdown: "Markdown",
      contentLabel: "内容编辑",
      loadSample: "载入示例",
      syntaxLabel: "代码语言",
      themeLabel: "精选主题 (8)",
      aspectLabel: "画幅比例",
      chromeLabel: "窗口样式",
      titleLabel: "窗口标题",
      watermarkLabel: "右下角水印",
      paddingLabel: "外边距",
      fontSizeLabel: "字号",
      radiusLabel: "圆角",
      lineNumbersLabel: "显示行号",
      privacyNote: "全部通过纯 SVG 在浏览器本地渲染，PNG 导出采用 2 倍 Canvas 绘制，不联网、不上传。",
      hintCode: "粘贴任意代码片段，内置轻量级语法高亮。",
      hintChat: "每条消息以 'User:' / 'AI:'（或 '用户:' / '助手:'）开头即可自动分气泡。",
      hintMarkdown: "支持 # 标题、## 二级标题、- 列表、> 引用、**加粗** 与 `行内代码`。",
      copied: "已复制 SVG 到剪贴板！",
      exportedSvg: "已导出 card.svg",
      exportedPng: "已导出高清 card.png (2x)",
      copyFallback: "无法访问剪贴板，请直接点击导出 SVG。",
    },
  };

  const THEMES = [
    {
      id: "midnight-aurora",
      name: "Aurora",
      bg1: "#0f172a",
      bg2: "#1e3a8a",
      bg3: "#4c1d95",
      surface: "rgba(15, 23, 42, 0.90)",
      surfaceSolid: "#0f172a",
      border: "rgba(148, 163, 184, 0.24)",
      text: "#e2e8f0",
      muted: "#94a3b8",
      accent: "#60a5fa",
      kw: "#c084fc",
      str: "#86efac",
      num: "#fbbf24",
      com: "#64748b",
      fn: "#60a5fa",
      userBg: "#2563eb",
      userText: "#ffffff",
      aiBg: "#1e293b",
      aiText: "#e2e8f0",
      isLight: false,
    },
    {
      id: "sunset-coral",
      name: "Sunset",
      bg1: "#ff7e5f",
      bg2: "#feb47b",
      bg3: "#9333ea",
      surface: "rgba(24, 24, 37, 0.92)",
      surfaceSolid: "#181825",
      border: "rgba(255, 255, 255, 0.16)",
      text: "#f8fafc",
      muted: "#a6adc8",
      accent: "#fb923c",
      kw: "#f472b6",
      str: "#a3e635",
      num: "#fbbf24",
      com: "#6c7086",
      fn: "#38bdf8",
      userBg: "#ea580c",
      userText: "#ffffff",
      aiBg: "#262638",
      aiText: "#f8fafc",
      isLight: false,
    },
    {
      id: "emerald-glass",
      name: "Emerald",
      bg1: "#064e3b",
      bg2: "#0d9488",
      bg3: "#1d4ed8",
      surface: "rgba(7, 22, 24, 0.91)",
      surfaceSolid: "#071618",
      border: "rgba(94, 234, 212, 0.25)",
      text: "#e6fffb",
      muted: "#87b5b0",
      accent: "#2dd4bf",
      kw: "#5eead4",
      str: "#bef264",
      num: "#fcd34d",
      com: "#4f7a76",
      fn: "#38bdf8",
      userBg: "#0f766e",
      userText: "#ffffff",
      aiBg: "#122b2e",
      aiText: "#e6fffb",
      isLight: false,
    },
    {
      id: "obsidian-minimal",
      name: "Obsidian",
      bg1: "#111827",
      bg2: "#1f2937",
      bg3: "#09090b",
      surface: "rgba(18, 18, 20, 0.96)",
      surfaceSolid: "#121214",
      border: "rgba(255, 255, 255, 0.14)",
      text: "#f4f4f5",
      muted: "#a1a1aa",
      accent: "#a1a1aa",
      kw: "#e879f9",
      str: "#4ade80",
      num: "#fb923c",
      com: "#71717a",
      fn: "#93c5fd",
      userBg: "#3f3f46",
      userText: "#ffffff",
      aiBg: "#1f1f23",
      aiText: "#f4f4f5",
      isLight: false,
    },
    {
      id: "ocean-breeze",
      name: "Ocean",
      bg1: "#0284c7",
      bg2: "#06b6d4",
      bg3: "#1e40af",
      surface: "rgba(10, 20, 38, 0.91)",
      surfaceSolid: "#0a1426",
      border: "rgba(125, 211, 252, 0.25)",
      text: "#e0f2fe",
      muted: "#7fa6c7",
      accent: "#38bdf8",
      kw: "#818cf8",
      str: "#6ee7b7",
      num: "#fcd34d",
      com: "#5b7999",
      fn: "#38bdf8",
      userBg: "#0284c7",
      userText: "#ffffff",
      aiBg: "#132645",
      aiText: "#e0f2fe",
      isLight: false,
    },
    {
      id: "warm-paper",
      name: "Paper",
      bg1: "#fef3c7",
      bg2: "#fde68a",
      bg3: "#fed7aa",
      surface: "rgba(255, 253, 247, 0.96)",
      surfaceSolid: "#fffdf7",
      border: "rgba(120, 53, 15, 0.16)",
      text: "#292524",
      muted: "#78716c",
      accent: "#b45309",
      kw: "#9333ea",
      str: "#15803d",
      num: "#c2410c",
      com: "#a8a29e",
      fn: "#1d4ed8",
      userBg: "#b45309",
      userText: "#ffffff",
      aiBg: "#f5f0e6",
      aiText: "#292524",
      isLight: true,
    },
    {
      id: "cyber-indigo",
      name: "Cyber",
      bg1: "#312e81",
      bg2: "#701a75",
      bg3: "#0f172a",
      surface: "rgba(17, 13, 38, 0.92)",
      surfaceSolid: "#110d26",
      border: "rgba(192, 132, 252, 0.28)",
      text: "#f3e8ff",
      muted: "#b79ed4",
      accent: "#e879f9",
      kw: "#f472b6",
      str: "#2dd4bf",
      num: "#fbbf24",
      com: "#6d5b87",
      fn: "#60a5fa",
      userBg: "#9333ea",
      userText: "#ffffff",
      aiBg: "#24194a",
      aiText: "#f3e8ff",
      isLight: false,
    },
    {
      id: "rose-dusk",
      name: "Rose",
      bg1: "#881337",
      bg2: "#be123c",
      bg3: "#312e81",
      surface: "rgba(28, 13, 24, 0.92)",
      surfaceSolid: "#1c0d18",
      border: "rgba(253, 164, 175, 0.24)",
      text: "#fff1f2",
      muted: "#c99aa6",
      accent: "#fb7185",
      kw: "#fda4af",
      str: "#a7f3d0",
      num: "#fde68a",
      com: "#8a606c",
      fn: "#93c5fd",
      userBg: "#e11d48",
      userText: "#ffffff",
      aiBg: "#311829",
      aiText: "#fff1f2",
      isLight: false,
    },
  ];

  const SAMPLES = {
    code: {
      title: "ctxpack.py",
      lang: "python",
      content: [
        "def estimate_tokens(text: str) -> int:",
        '    """CJK-aware LLM token estimator."""',
        "    if not text:",
        "        return 0",
        "    cjk = sum(1 for ch in text if '\\u4e00' <= ch <= '\\u9fff')",
        "    other = len(text) - cjk",
        "    return max(1, round(cjk / 1.5 + other / 4.0))",
        "",
        "print(estimate_tokens('Hello 开源工具箱'))",
      ].join("\n"),
    },
    chat: {
      title: "ai-workflow.chat",
      lang: "python",
      content: [
        "User: How do I safely share a repo with an LLM?",
        "AI: Use ctxpack to respect .gitignore, estimate tokens with a budget check, and redact secrets locally before pasting.",
        "用户: 支持离线生成高清卡片吗？",
        "助手: 完全支持！纯 SVG 渲染 + 2 倍 Canvas 导出 PNG，零上传、零 CDN。",
      ].join("\n"),
    },
    markdown: {
      title: "README.md",
      lang: "python",
      content: [
        "# Zero-Dependency AI Toolkit",
        "## Why developers love it",
        "- `01-ai-context`: Pack codebases & redact secrets",
        "- `02-visual-cards`: Local SVG / 2x PNG card studio",
        "- `03-subtitle-studio`: SRT / VTT / ASS converter & QA",
        "> **Privacy first**: everything runs locally on your machine.",
      ].join("\n"),
    },
  };

  const KEYWORDS = {
    python: new Set(["def", "class", "return", "import", "from", "as", "if", "elif", "else", "for", "while", "in", "not", "and", "or", "try", "except", "finally", "with", "True", "False", "None", "lambda", "pass", "break", "continue", "yield", "async", "await"]),
    javascript: new Set(["function", "const", "let", "var", "return", "if", "else", "for", "while", "import", "export", "from", "class", "new", "async", "await", "try", "catch", "true", "false", "null", "undefined", "typeof", "interface", "type"]),
    go: new Set(["package", "import", "func", "return", "if", "else", "for", "range", "type", "struct", "interface", "var", "const", "map", "chan", "go", "defer", "true", "false", "nil"]),
    rust: new Set(["fn", "let", "mut", "pub", "struct", "enum", "impl", "match", "if", "else", "for", "in", "return", "use", "mod", "where", "true", "false", "Some", "None", "Ok", "Err"]),
    bash: new Set(["if", "then", "else", "fi", "for", "do", "done", "case", "esac", "export", "local", "echo", "exit", "function", "true", "false"]),
    json: new Set(["true", "false", "null"]),
    sql: new Set(["SELECT", "FROM", "WHERE", "INSERT", "INTO", "VALUES", "UPDATE", "SET", "DELETE", "CREATE", "TABLE", "JOIN", "LEFT", "INNER", "ON", "GROUP", "BY", "ORDER", "LIMIT", "AS", "AND", "OR", "NOT", "NULL", "select", "from", "where", "join", "on", "as", "and", "or"]),
    html: new Set(["html", "head", "body", "div", "span", "section", "button", "class", "id", "style", "color", "display", "padding", "margin"]),
  };

  const state = {
    uiLang: "en",
    mode: "code",
    codeLang: "python",
    themeId: "midnight-aurora",
    aspect: "auto",
    chrome: "macos",
    title: SAMPLES.code.title,
    watermark: "ai-tools-notes",
    padding: 48,
    fontSize: 15,
    radius: 16,
    lineNumbers: true,
    content: SAMPLES.code.content,
  };

  const els = {
    modeSwitch: document.getElementById("modeSwitch"),
    contentInput: document.getElementById("contentInput"),
    modeHint: document.getElementById("modeHint"),
    langGroup: document.getElementById("langGroup"),
    codeLangSelect: document.getElementById("codeLangSelect"),
    themeGrid: document.getElementById("themeGrid"),
    aspectSelect: document.getElementById("aspectSelect"),
    chromeSelect: document.getElementById("chromeSelect"),
    titleInput: document.getElementById("titleInput"),
    watermarkInput: document.getElementById("watermarkInput"),
    paddingRange: document.getElementById("paddingRange"),
    paddingVal: document.getElementById("paddingVal"),
    fontSizeRange: document.getElementById("fontSizeRange"),
    fontSizeVal: document.getElementById("fontSizeVal"),
    radiusRange: document.getElementById("radiusRange"),
    radiusVal: document.getElementById("radiusVal"),
    lineNumGroup: document.getElementById("lineNumGroup"),
    lineNumbersToggle: document.getElementById("lineNumbersToggle"),
    previewMount: document.getElementById("previewMount"),
    dimensionBadge: document.getElementById("dimensionBadge"),
    statusToast: document.getElementById("statusToast"),
    btnLoadSample: document.getElementById("btnLoadSample"),
    btnCopySvg: document.getElementById("btnCopySvg"),
    btnDownloadSvg: document.getElementById("btnDownloadSvg"),
    btnDownloadPng: document.getElementById("btnDownloadPng"),
  };

  let lastSvgString = "";
  let lastWidth = 800;
  let lastHeight = 450;
  let toastTimer = null;

  function escapeXml(str) {
    return String(str)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&apos;");
  }

  function isWideChar(ch) {
    const code = ch.codePointAt(0);
    return (
      (code >= 0x2e80 && code <= 0xa4cf) ||
      (code >= 0xac00 && code <= 0xd7af) ||
      (code >= 0xf900 && code <= 0xfaff) ||
      (code >= 0xff00 && code <= 0xff60) ||
      (code >= 0xffe0 && code <= 0xffe6)
    );
  }

  function visualWidth(str, fontSize, mono) {
    const baseFactor = mono ? 0.61 : 0.56;
    let units = 0;
    for (const ch of str) {
      units += isWideChar(ch) ? 1.05 : baseFactor;
    }
    return units * fontSize;
  }

  function wrapText(text, maxWidthPx, fontSize, mono) {
    if (!text) return [""];
    const lines = [];
    for (const rawLine of text.split("\n")) {
      if (!rawLine) {
        lines.push("");
        continue;
      }
      let current = "";
      let currentW = 0;
      for (const ch of rawLine) {
        const chW = (isWideChar(ch) ? 1.05 : mono ? 0.61 : 0.56) * fontSize;
        if (current && currentW + chW > maxWidthPx) {
          // Prefer breaking on spaces for ASCII prose.
          const lastSpace = current.lastIndexOf(" ");
          if (!mono && lastSpace > 4 && current.length - lastSpace < 18) {
            lines.push(current.slice(0, lastSpace));
            current = current.slice(lastSpace + 1) + ch;
            currentW = visualWidth(current, fontSize, mono);
          } else {
            lines.push(current);
            current = ch;
            currentW = chW;
          }
        } else {
          current += ch;
          currentW += chW;
        }
      }
      if (current) lines.push(current);
    }
    return lines;
  }

  function getTheme() {
    return THEMES.find((t) => t.id === state.themeId) || THEMES[0];
  }

  function tokenizeLine(line, lang, theme) {
    const tokens = [];
    const kwSet = KEYWORDS[lang] || KEYWORDS.python;
    const isHashComment = lang === "python" || lang === "bash";
    const isSlashComment = lang === "javascript" || lang === "go" || lang === "rust";
    const isSqlComment = lang === "sql";

    let i = 0;
    while (i < line.length) {
      const rest = line.slice(i);
      // Comments
      if (
        (isHashComment && rest.startsWith("#")) ||
        (isSlashComment && rest.startsWith("//")) ||
        (isSqlComment && rest.startsWith("--"))
      ) {
        tokens.push({ text: rest, color: theme.com });
        break;
      }
      // Strings
      const ch = line[i];
      if (ch === '"' || ch === "'" || ch === "`") {
        let j = i + 1;
        while (j < line.length) {
          if (line[j] === "\\") {
            j += 2;
            continue;
          }
          if (line[j] === ch) {
            j += 1;
            break;
          }
          j += 1;
        }
        tokens.push({ text: line.slice(i, j), color: theme.str });
        i = j;
        continue;
      }
      // Numbers
      if (/[0-9]/.test(ch) && (i === 0 || !/[A-Za-z_]/.test(line[i - 1]))) {
        const m = rest.match(/^[0-9]+(?:\.[0-9]+)?/);
        if (m) {
          tokens.push({ text: m[0], color: theme.num });
          i += m[0].length;
          continue;
        }
      }
      // Identifiers / keywords / function calls
      if (/[A-Za-z_]/.test(ch)) {
        const m = rest.match(/^[A-Za-z_][A-Za-z0-9_]*/);
        if (m) {
          const word = m[0];
          const nextCh = line[i + word.length];
          let color = theme.text;
          if (kwSet.has(word)) {
            color = theme.kw;
          } else if (nextCh === "(") {
            color = theme.fn;
          }
          tokens.push({ text: word, color });
          i += word.length;
          continue;
        }
      }
      // Whitespace or punctuation
      tokens.push({ text: ch, color: theme.text });
      i += 1;
    }

    // Merge consecutive tokens with same color to keep SVG compact.
    const merged = [];
    for (const tok of tokens) {
      const prev = merged[merged.length - 1];
      if (prev && prev.color === tok.color) {
        prev.text += tok.text;
      } else {
        merged.push({ ...tok });
      }
    }
    return merged;
  }

  function parseChatMessages(raw) {
    const messages = [];
    const lines = raw.split("\n");
    const roleRe = /^(user|ai|assistant|system|用户|助手|系统)\s*[:：]\s*(.*)$/i;
    for (const line of lines) {
      const m = line.match(roleRe);
      if (m) {
        const rawRole = m[1].toLowerCase();
        const isUser = rawRole === "user" || rawRole === "用户";
        messages.push({ role: isUser ? "user" : "ai", label: m[1], text: m[2] });
      } else if (line.trim()) {
        if (messages.length === 0) {
          messages.push({ role: "user", label: "User", text: line });
        } else {
          messages[messages.length - 1].text += "\n" + line;
        }
      }
    }
    return messages.length ? messages : [{ role: "ai", label: "AI", text: "" }];
  }

  function renderInlineMarkdownTspans(text, fontSize, theme) {
    const parts = [];
    const pattern = /(\*\*[^*]+\*\*|`[^`]+`)/g;
    let last = 0;
    let m;
    while ((m = pattern.exec(text)) !== null) {
      if (m.index > last) {
        parts.push(`<tspan fill="${theme.text}">${escapeXml(text.slice(last, m.index))}</tspan>`);
      }
      const token = m[0];
      if (token.startsWith("**")) {
        parts.push(`<tspan font-weight="700" fill="${theme.text}">${escapeXml(token.slice(2, -2))}</tspan>`);
      } else {
        parts.push(
          `<tspan font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="${Math.max(11, fontSize - 1)}" fill="${theme.accent}">${escapeXml(token.slice(1, -1))}</tspan>`
        );
      }
      last = m.index + token.length;
    }
    if (last < text.length) {
      parts.push(`<tspan fill="${theme.text}">${escapeXml(text.slice(last))}</tspan>`);
    }
    return parts.join("");
  }

  function renderWindowHeader(cardX, cardY, cardW, chrome, title, theme) {
    if (chrome === "none") return { headerH: 14, markup: "" };
    const headerH = 42;
    let markup = "";
    if (chrome === "macos") {
      const cy = cardY + 21;
      markup += `<circle cx="${cardX + 22}" cy="${cy}" r="6" fill="#ff5f56"/>`;
      markup += `<circle cx="${cardX + 42}" cy="${cy}" r="6" fill="#ffbd2e"/>`;
      markup += `<circle cx="${cardX + 62}" cy="${cy}" r="6" fill="#27c93f"/>`;
    } else if (chrome === "minimal") {
      markup += `<line x1="${cardX}" y1="${cardY + headerH}" x2="${cardX + cardW}" y2="${cardY + headerH}" stroke="${theme.border}" stroke-width="1"/>`;
    }
    if (title) {
      markup += `<text x="${cardX + cardW / 2}" y="${cardY + 25}" text-anchor="middle" font-family="ui-sans-serif, system-ui, sans-serif" font-size="13" font-weight="600" fill="${theme.muted}">${escapeXml(title)}</text>`;
    }
    return { headerH, markup };
  }

  function renderCardSVG(cfg) {
    const theme = getTheme();
    const pad = Number(cfg.padding);
    const fontSize = Number(cfg.fontSize);
    const radius = Number(cfg.radius);
    const lineH = Math.round(fontSize * 1.62);
    const monoFont = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace";
    const sansFont = 'ui-sans-serif, system-ui, -apple-system, "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif';

    let bodyMarkup = "";
    let contentW = 600;
    let contentH = 180;
    const innerPadX = 28;
    const innerPadBottom = 28;

    if (cfg.mode === "code") {
      const lines = (cfg.content || "").split("\n");
      const gutterW = cfg.lineNumbers ? Math.max(36, String(lines.length).length * fontSize * 0.72 + 18) : 0;
      let maxLineW = 460;
      for (const ln of lines) {
        maxLineW = Math.max(maxLineW, visualWidth(ln, fontSize, true) + gutterW);
      }
      contentW = Math.min(1040, Math.max(540, Math.ceil(maxLineW + innerPadX * 2)));
      contentH = Math.max(lineH * 3, lines.length * lineH);

      const parts = [];
      lines.forEach((ln, idx) => {
        const yOffset = idx * lineH + fontSize;
        if (cfg.lineNumbers) {
          parts.push(
            `<text x="${innerPadX}" y="${yOffset}" font-family="${monoFont}" font-size="${fontSize - 1}" fill="${theme.com}" opacity="0.85">${idx + 1}</text>`
          );
        }
        const toks = tokenizeLine(ln, cfg.codeLang, theme);
        const tspans = toks
          .map((t) => `<tspan fill="${t.color}">${escapeXml(t.text)}</tspan>`)
          .join("");
        parts.push(
          `<text xml:space="preserve" x="${innerPadX + gutterW}" y="${yOffset}" font-family="${monoFont}" font-size="${fontSize}">${tspans || " "}</text>`
        );
      });
      bodyMarkup = parts.join("\n");
    } else if (cfg.mode === "chat") {
      const msgs = parseChatMessages(cfg.content || "");
      contentW = 700;
      const bubbleMaxW = contentW - innerPadX * 2 - 72;
      const bubblePadX = 18;
      const bubblePadY = 14;
      let y = 6;
      const parts = [];

      for (const msg of msgs) {
        const wrapped = wrapText(msg.text, bubbleMaxW - bubblePadX * 2, fontSize, false);
        let maxW = 120;
        for (const ln of wrapped) {
          maxW = Math.max(maxW, visualWidth(ln, fontSize, false));
        }
        const bW = Math.min(bubbleMaxW, Math.max(140, Math.ceil(maxW + bubblePadX * 2)));
        const bH = wrapped.length * lineH + bubblePadY * 2;
        const isUser = msg.role === "user";
        const bX = isUser ? contentW - innerPadX - bW : innerPadX;
        const bg = isUser ? theme.userBg : theme.aiBg;
        const fg = isUser ? theme.userText : theme.aiText;

        parts.push(
          `<text x="${isUser ? contentW - innerPadX : innerPadX}" y="${y + 12}" text-anchor="${isUser ? "end" : "start"}" font-family="${sansFont}" font-size="11.5" font-weight="700" fill="${theme.muted}">${escapeXml(msg.label.toUpperCase())}</text>`
        );
        y += 18;
        parts.push(
          `<rect x="${bX}" y="${y}" width="${bW}" height="${bH}" rx="14" ry="14" fill="${bg}" stroke="${isUser ? "none" : theme.border}" stroke-width="1"/>`
        );
        wrapped.forEach((ln, idx) => {
          parts.push(
            `<text xml:space="preserve" x="${bX + bubblePadX}" y="${y + bubblePadY + idx * lineH + fontSize}" font-family="${sansFont}" font-size="${fontSize}" fill="${fg}">${escapeXml(ln)}</text>`
          );
        });
        y += bH + 16;
      }
      contentH = Math.max(160, y);
      bodyMarkup = parts.join("\n");
    } else {
      // Markdown mode
      const rawLines = (cfg.content || "").split("\n");
      contentW = 720;
      const maxTextW = contentW - innerPadX * 2 - 20;
      let y = 8;
      const parts = [];

      for (const rawLine of rawLines) {
        if (!rawLine.trim()) {
          y += Math.round(lineH * 0.55);
          continue;
        }
        if (rawLine.startsWith("# ")) {
          const headingText = rawLine.slice(2).trim();
          const hSize = Math.round(fontSize * 1.65);
          const hLineH = Math.round(hSize * 1.32);
          const wrapped = wrapText(headingText, maxTextW, hSize, false);
          wrapped.forEach((ln) => {
            parts.push(
              `<text x="${innerPadX}" y="${y + hSize}" font-family="${sansFont}" font-size="${hSize}" font-weight="800" fill="${theme.text}">${escapeXml(ln)}</text>`
            );
            y += hLineH;
          });
          y += 8;
        } else if (rawLine.startsWith("## ")) {
          const headingText = rawLine.slice(3).trim();
          const hSize = Math.round(fontSize * 1.25);
          const hLineH = Math.round(hSize * 1.38);
          const wrapped = wrapText(headingText, maxTextW, hSize, false);
          wrapped.forEach((ln) => {
            parts.push(
              `<text x="${innerPadX}" y="${y + hSize}" font-family="${sansFont}" font-size="${hSize}" font-weight="700" fill="${theme.accent}">${escapeXml(ln)}</text>`
            );
            y += hLineH;
          });
          y += 6;
        } else if (rawLine.startsWith("> ")) {
          const quoteText = rawLine.slice(2).trim();
          const wrapped = wrapText(quoteText, maxTextW - 18, fontSize, false);
          const blockH = wrapped.length * lineH + 12;
          parts.push(
            `<rect x="${innerPadX}" y="${y}" width="4" height="${blockH}" rx="2" fill="${theme.accent}"/>`
          );
          parts.push(
            `<rect x="${innerPadX + 4}" y="${y}" width="${contentW - innerPadX * 2 - 4}" height="${blockH}" rx="6" fill="${theme.isLight ? "rgba(0,0,0,0.04)" : "rgba(255,255,255,0.05)"}"/>`
          );
          wrapped.forEach((ln, idx) => {
            parts.push(
              `<text xml:space="preserve" x="${innerPadX + 18}" y="${y + 6 + idx * lineH + fontSize}" font-family="${sansFont}" font-size="${fontSize}">${renderInlineMarkdownTspans(ln, fontSize, theme)}</text>`
            );
          });
          y += blockH + 10;
        } else if (/^[-*]\s+/.test(rawLine)) {
          const bulletText = rawLine.replace(/^[-*]\s+/, "");
          const wrapped = wrapText(bulletText, maxTextW - 20, fontSize, false);
          parts.push(
            `<circle cx="${innerPadX + 7}" cy="${y + Math.round(fontSize * 0.72)}" r="3.5" fill="${theme.accent}"/>`
          );
          wrapped.forEach((ln, idx) => {
            parts.push(
              `<text xml:space="preserve" x="${innerPadX + 22}" y="${y + idx * lineH + fontSize}" font-family="${sansFont}" font-size="${fontSize}">${renderInlineMarkdownTspans(ln, fontSize, theme)}</text>`
            );
          });
          y += wrapped.length * lineH + 4;
        } else {
          const wrapped = wrapText(rawLine, maxTextW, fontSize, false);
          wrapped.forEach((ln) => {
            parts.push(
              `<text xml:space="preserve" x="${innerPadX}" y="${y + fontSize}" font-family="${sansFont}" font-size="${fontSize}">${renderInlineMarkdownTspans(ln, fontSize, theme)}</text>`
            );
            y += lineH;
          });
          y += 4;
        }
      }
      contentH = Math.max(150, y);
      bodyMarkup = parts.join("\n");
    }

    const headerProbeH = cfg.chrome === "none" ? 14 : 42;
    const cardW = contentW;
    const cardH = headerProbeH + contentH + innerPadBottom;
    let totalW = cardW + pad * 2;
    let totalH = cardH + pad * 2;

    if (cfg.aspect === "1:1") {
      const side = Math.max(totalW, totalH);
      totalW = side;
      totalH = side;
    } else if (cfg.aspect === "3:4") {
      const targetRatio = 3 / 4;
      if (totalW / totalH > targetRatio) {
        totalH = Math.ceil(totalW / targetRatio);
      } else {
        totalW = Math.ceil(totalH * targetRatio);
      }
    } else if (cfg.aspect === "16:9") {
      const targetRatio = 16 / 9;
      if (totalW / totalH > targetRatio) {
        totalH = Math.ceil(totalW / targetRatio);
      } else {
        totalW = Math.ceil(totalH * targetRatio);
      }
    }

    const cardX = Math.round((totalW - cardW) / 2);
    const cardY = Math.round((totalH - cardH) / 2);
    const header = renderWindowHeader(cardX, cardY, cardW, cfg.chrome, cfg.title, theme);
    const watermarkText = (cfg.watermark || "").trim();
    const watermarkMarkup = watermarkText
      ? `<text x="${totalW - Math.max(18, Math.round(pad * 0.45))}" y="${totalH - 14}" text-anchor="end" font-family="${sansFont}" font-size="12" font-weight="600" fill="${theme.isLight ? "rgba(41,37,36,0.55)" : "rgba(255,255,255,0.68)"}">${escapeXml(watermarkText)}</text>`
      : "";

    const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${totalW}" height="${totalH}" viewBox="0 0 ${totalW} ${totalH}">
  <defs>
    <linearGradient id="bgGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="${theme.bg1}"/>
      <stop offset="52%" stop-color="${theme.bg2}"/>
      <stop offset="100%" stop-color="${theme.bg3}"/>
    </linearGradient>
    <filter id="cardShadow" x="-15%" y="-15%" width="130%" height="140%">
      <feDropShadow dx="0" dy="18" stdDeviation="18" flood-color="#000000" flood-opacity="0.38"/>
    </filter>
  </defs>
  <rect width="${totalW}" height="${totalH}" fill="url(#bgGrad)"/>
  <g filter="url(#cardShadow)">
    <rect x="${cardX}" y="${cardY}" width="${cardW}" height="${cardH}" rx="${radius}" ry="${radius}" fill="${theme.surfaceSolid}" stroke="${theme.border}" stroke-width="1.25"/>
  </g>
  ${header.markup}
  <g transform="translate(${cardX}, ${cardY + header.headerH})">
${bodyMarkup}
  </g>
  ${watermarkMarkup}
</svg>`;

    return { svg, width: totalW, height: totalH };
  }

  function showToast(msg) {
    els.statusToast.textContent = msg;
    if (toastTimer) clearTimeout(toastTimer);
    toastTimer = setTimeout(() => {
      els.statusToast.textContent = "";
    }, 2800);
  }

  function applyI18n() {
    const dict = I18N[state.uiLang];
    document.querySelectorAll("[data-i18n]").forEach((node) => {
      const key = node.getAttribute("data-i18n");
      if (dict[key]) node.textContent = dict[key];
    });
    updateHint();
  }

  function updateHint() {
    const dict = I18N[state.uiLang];
    if (state.mode === "code") els.modeHint.textContent = dict.hintCode;
    else if (state.mode === "chat") els.modeHint.textContent = dict.hintChat;
    else els.modeHint.textContent = dict.hintMarkdown;

    els.langGroup.classList.toggle("hidden", state.mode !== "code");
    els.lineNumGroup.classList.toggle("hidden", state.mode !== "code");
  }

  function buildThemeGrid() {
    els.themeGrid.innerHTML = "";
    for (const t of THEMES) {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "theme-chip" + (t.id === state.themeId ? " active" : "");
      btn.style.background = `linear-gradient(135deg, ${t.bg1}, ${t.bg2}, ${t.bg3})`;
      btn.title = t.name;
      btn.dataset.themeId = t.id;
      const span = document.createElement("span");
      span.textContent = t.name;
      btn.appendChild(span);
      btn.addEventListener("click", () => {
        state.themeId = t.id;
        els.themeGrid.querySelectorAll(".theme-chip").forEach((c) => {
          c.classList.toggle("active", c.dataset.themeId === t.id);
        });
        render();
      });
      els.themeGrid.appendChild(btn);
    }
  }

  function render() {
    const { svg, width, height } = renderCardSVG(state);
    lastSvgString = svg;
    lastWidth = width;
    lastHeight = height;
    els.previewMount.innerHTML = svg;
    els.dimensionBadge.textContent = `${width} × ${height} px`;
  }

  function downloadBlob(blob, filename) {
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }

  function exportSvg() {
    const blob = new Blob([lastSvgString], { type: "image/svg+xml;charset=utf-8" });
    downloadBlob(blob, "visual-card.svg");
    showToast(I18N[state.uiLang].exportedSvg);
  }

  function exportPng() {
    const scale = 2;
    const svgBlob = new Blob([lastSvgString], { type: "image/svg+xml;charset=utf-8" });
    const url = URL.createObjectURL(svgBlob);
    const img = new Image();
    img.onload = function () {
      const canvas = document.createElement("canvas");
      canvas.width = lastWidth * scale;
      canvas.height = lastHeight * scale;
      const ctx = canvas.getContext("2d");
      ctx.scale(scale, scale);
      ctx.drawImage(img, 0, 0, lastWidth, lastHeight);
      URL.revokeObjectURL(url);
      canvas.toBlob(function (pngBlob) {
        if (pngBlob) {
          downloadBlob(pngBlob, "visual-card.png");
          showToast(I18N[state.uiLang].exportedPng);
        }
      }, "image/png");
    };
    img.onerror = function () {
      URL.revokeObjectURL(url);
      showToast(I18N[state.uiLang].copyFallback);
    };
    img.src = url;
  }

  function copySvg() {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard
        .writeText(lastSvgString)
        .then(() => showToast(I18N[state.uiLang].copied))
        .catch(() => showToast(I18N[state.uiLang].copyFallback));
    } else {
      showToast(I18N[state.uiLang].copyFallback);
    }
  }

  function setMode(mode, loadSampleText) {
    state.mode = mode;
    els.modeSwitch.querySelectorAll(".seg-btn").forEach((b) => {
      b.classList.toggle("active", b.dataset.mode === mode);
    });
    if (loadSampleText) {
      const sample = SAMPLES[mode];
      state.content = sample.content;
      state.title = sample.title;
      state.codeLang = sample.lang;
      els.contentInput.value = state.content;
      els.titleInput.value = state.title;
      els.codeLangSelect.value = state.codeLang;
    }
    updateHint();
    render();
  }

  function bindEvents() {
    document.querySelectorAll("[data-lang]").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.uiLang = btn.dataset.lang;
        document.querySelectorAll("[data-lang]").forEach((b) => {
          b.classList.toggle("active", b.dataset.lang === state.uiLang);
        });
        applyI18n();
      });
    });

    els.modeSwitch.querySelectorAll(".seg-btn").forEach((btn) => {
      btn.addEventListener("click", () => setMode(btn.dataset.mode, true));
    });

    els.btnLoadSample.addEventListener("click", () => setMode(state.mode, true));
    els.contentInput.addEventListener("input", () => {
      state.content = els.contentInput.value;
      render();
    });
    els.codeLangSelect.addEventListener("change", () => {
      state.codeLang = els.codeLangSelect.value;
      render();
    });
    els.aspectSelect.addEventListener("change", () => {
      state.aspect = els.aspectSelect.value;
      render();
    });
    els.chromeSelect.addEventListener("change", () => {
      state.chrome = els.chromeSelect.value;
      render();
    });
    els.titleInput.addEventListener("input", () => {
      state.title = els.titleInput.value;
      render();
    });
    els.watermarkInput.addEventListener("input", () => {
      state.watermark = els.watermarkInput.value;
      render();
    });
    els.paddingRange.addEventListener("input", () => {
      state.padding = Number(els.paddingRange.value);
      els.paddingVal.textContent = state.padding + "px";
      render();
    });
    els.fontSizeRange.addEventListener("input", () => {
      state.fontSize = Number(els.fontSizeRange.value);
      els.fontSizeVal.textContent = state.fontSize + "px";
      render();
    });
    els.radiusRange.addEventListener("input", () => {
      state.radius = Number(els.radiusRange.value);
      els.radiusVal.textContent = state.radius + "px";
      render();
    });
    els.lineNumbersToggle.addEventListener("change", () => {
      state.lineNumbers = els.lineNumbersToggle.checked;
      render();
    });

    els.btnCopySvg.addEventListener("click", copySvg);
    els.btnDownloadSvg.addEventListener("click", exportSvg);
    els.btnDownloadPng.addEventListener("click", exportPng);
  }

  // Expose pure renderer for testing/embedding if desired.
  window.VisualCardsStudio = { renderCardSVG, THEMES };

  // Initialize
  els.contentInput.value = state.content;
  els.titleInput.value = state.title;
  els.codeLangSelect.value = state.codeLang;
  buildThemeGrid();
  bindEvents();
  applyI18n();
  render();
})();

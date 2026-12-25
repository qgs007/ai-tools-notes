# ai-tools-notes

[![CI](https://github.com/qgs007/ai-tools-notes/actions/workflows/ci.yml/badge.svg)](https://github.com/qgs007/ai-tools-notes/actions/workflows/ci.yml)
[![Pages](https://github.com/qgs007/ai-tools-notes/actions/workflows/pages.yml/badge.svg)](https://qgs007.github.io/ai-tools-notes/)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/downloads/)
[![Zero Dependencies](https://img.shields.io/badge/dependencies-0-brightgreen.svg)](#)
[![License: MIT](https://img.shields.io/badge/license-MIT-yellow.svg)](LICENSE)

[English](README.md) | **简体中文**

一个**零依赖、隐私优先**的 AI 与创作者实用工具箱。按功能分好类，全部在本地或浏览器内离线运行——无需安装第三方包、不上传任何数据、不依赖外部 CDN。

---

## 工具分类总览

### AI 与创作工具

| 编号 | 分类名称 | 解决什么痛点 | 快速入口 | 详细文档 |
| ---- | -------- | ------------ | -------- | -------- |
| **01** | **AI 上下文打包与脱敏 (`ctxpack`)** | 一键按 `.gitignore` 扫描项目、估算中英文 Token 占用、自动脱敏常见密钥，导出 Markdown / XML / JSON 及可视化报告 | `python -m aitools ctx` | [查看文档](tools/01-ai-context/README.md) |
| **02** | **视觉卡片工坊 (Web)** | 纯本地把代码片段、AI 对话、Markdown 笔记生成高颜值卡片，支持 8 套主题、纯 SVG 与 2 倍高清 PNG 导出 | [在线体验](https://qgs007.github.io/ai-tools-notes/) / `aitools card` | [查看文档](tools/02-visual-cards/README.md) |
| **03** | **智能字幕工坊 (`srt_studio`)** | SRT / VTT / ASS 互转、长句自然断句、时间轴平移/变速、中英双语合并、阅读速度/重叠/敏感词质检与离线校对页 | `python -m aitools srt` | [查看文档](tools/03-subtitle-studio/README.md) |

### 代码与工程工具

| 编号 | 分类名称 | 解决什么痛点 | 快速入口 | 详细文档 |
| ---- | -------- | ------------ | -------- | -------- |
| **04** | **代码统计与复杂度分析 (`code_stats`)** | 多语言代码/注释/空行统计、基于 Python `ast` 的圈复杂度/行数/参数检查、`TODO`/`FIXME` 技术债扫描 | `python -m aitools stats` | [查看文档](tools/04-code-metrics/README.md) |
| **05** | **配置与 `.env` 工具箱 (`cfgkit`)** | JSON/`.env`/INI/TOML 深度对比、脱敏生成 `.env.example`、校验缺失环境变量、格式互转及 JSON 美化 | `python -m aitools cfg` | [查看文档](tools/05-config-toolkit/README.md) |
| **06** | **Git 与发版助手 (`release_kit`)** | Conventional Commits 规范校验、自动分组生成 Markdown 更新日志、一键计算/回写 SemVer 版本号 | `python -m aitools rel` | [查看文档](tools/06-git-release-kit/README.md) |

### ComfyUI 工作流存档

| 编号 | 分类名称 | 解决什么痛点 | 快速入口 | 详细文档 |
| ---- | -------- | ------------ | -------- | -------- |
| **WF** | **ComfyUI 工作流大全（12+ 套）** | 覆盖**视频**（Qwen 提示词 + Wan2.1 文生/图生/首尾帧、LTX-Video）、**文生图**（Qwen-Image 中文排版、Flux.1、SDXL Refiner）、**图生图**（Qwen-Image-Edit 指令改图、风格迁移、局部重绘）、**超分放大与 ControlNet 控图**，另原样保留 `workflow.json` | `python -m aitools wf` | [查看目录](workflows/README.md) |

---

## 30 秒快速上手

```bash
git clone https://github.com/qgs007/ai-tools-notes.git
cd ai-tools-notes

# 查看所有分类工具
python -m aitools list

# 01 — 分析项目 Token 占用（默认自动脱敏密钥）
python -m aitools ctx . --stats-only --budget 128000
python -m aitools ctx . -f markdown -o context.md --html-report report.html

# 02 — 本地启动视觉卡片工坊网页版
python -m aitools card --open

# 03 — 双语字幕质检、合并与生成交互式校对网页
python -m aitools srt check examples/sample_en.srt
python -m aitools srt merge examples/sample_en.srt examples/sample_zh.srt -o bilingual.ass --format ass
python -m aitools srt preview examples/sample_en.srt -o preview.html

# 04 — 代码统计、Python 复杂度分析与 TODO/FIXME 扫描
python -m aitools stats . --complexity --todos

# 05 — 配置对比、.env 脱敏模板与格式转换
python -m aitools cfg env-template .env -o .env.example
python -m aitools cfg convert pyproject.toml --to json

# 06 — 提交规范校验、生成更新日志与计算 SemVer
python -m aitools rel lint-msg examples/sample_commits.txt --file
python -m aitools rel changelog --from-file examples/sample_commits.txt --version v1.1.0

# WF — 列出所有分类 ComfyUI 工作流
python -m aitools wf
```

> 如需全局直接使用 `aitools` 命令，可运行：`pip install -e .`（零额外依赖）。

---

## 目录结构

```text
ai-tools-notes/
├── aitools/                     # 统一命令行入口 (`python -m aitools`)
├── tools/
│   ├── 01-ai-context/           # AI 上下文打包、Token 统计与密钥脱敏
│   ├── 02-visual-cards/         # 零 CDN 代码/对话/Markdown 卡片网页工具（GitHub Pages）
│   ├── 03-subtitle-studio/      # SRT / VTT / ASS 转换、断句、对齐、双语合并与质检
│   ├── 04-code-metrics/         # 多语言代码统计、Python 复杂度分析与 TODO 扫描
│   ├── 05-config-toolkit/       # JSON / .env / INI / TOML 对比、脱敏、校验与转换
│   └── 06-git-release-kit/      # 提交规范校验、Changelog 生成与 SemVer 升级
├── workflows/                   # 12 套分类 ComfyUI 工作流（视频/文生图/图生图/超分控图）
├── examples/                    # 示例脚本与中英双语字幕样例
├── tests/                       # 标准库单元测试（CI 覆盖 Linux 与 Windows）
├── workflow.json                # 原有 ComfyUI SDXL 人像生成工作流
└── .github/workflows/           # 自动测试 CI 与 GitHub Pages 自动部署
```

---

## 为什么好用？

- **零依赖**：Python 工具全部只用标准库，网页版不引任何外部 CDN，下载或打开就能用。
- **隐私安全**：代码、对话、字幕全部本地处理；`ctxpack` 默认开启密钥脱敏保护。
- **清晰分类**：每个工具独立放在对应编号目录下，既能统一调用，也能单独拷走脚本使用。
- **工程完整**：自带中英双语 README、MIT 协议、Issue/PR 模板、自动化测试与 GitHub Actions 绿标 CI。

## 运行测试

```bash
python -m unittest discover -s tests -v
```

## 开源协议

[MIT License](LICENSE) © 2026 qgs007

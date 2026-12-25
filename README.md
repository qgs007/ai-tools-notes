# ai-tools-notes

平时自己折腾 AI 和写代码攒下来的一些 ComfyUI 工作流和日常小脚本，放 GitHub 上方便换电脑或者重装系统后直接拉下来用，顺手整理了一下分类，觉得有用的话自取。

Python 工具只用了标准库，没装第三方包；网页卡片工具也不依赖外部 CDN，下载下来双点打开就能用。

## 里面有什么

### 常用 / AI 小工具

- **`tools/ctxpack/`（`aitools ctx`）** — 把项目代码打包喂给大模型时用的。会自动跳过 `.gitignore` 里的东西、粗略算下 token 数、顺手把看起来像密钥的值打码，支持导出 Markdown / XML / JSON 或者生成一个简单的 HTML 统计页。
- **`tools/card-studio/`（`aitools card`）** — 纯前端的代码 / AI 对话 / Markdown 转图片卡片工具，纯 SVG 渲染，能导出 2 倍 PNG，不用担心代码贴到别人网站上。
  - 在线地址：https://qgs007.github.io/ai-tools-notes/
- **`tools/srt-tool/`（`aitools srt`）** — 处理字幕用的。SRT / VTT / ASS 互转、长句按标点切开、整体平移或变速、双语字幕合并、顺便查一下重叠/太快/超长行，还能导一个本地 HTML 页面方便校对。

### 代码小工具

- **`tools/code-stats/`（`aitools stats`）** — 数代码行、注释行、空行；顺便用 Python 自带的 `ast` 查一下哪些函数写太长、嵌套太深或者参数太多，还能把代码里的 `TODO`/`FIXME` 捞出来。
- **`tools/env-kit/`（`aitools cfg`）** — 折腾配置文件用的。支持 JSON / `.env` / INI / TOML 对比差异、把 `.env` 脱敏成 `.env.example`、检查有没有漏填变量、格式互转，以及校验美化 JSON。
- **`tools/release-helper/`（`aitools rel`）** — 校验一下 Conventional Commits 格式、按类型自动拼一份简单的 Markdown 更新日志，或者改一下 `pyproject.toml` / `package.json` / `__init__.py` 的版本号。

### ComfyUI 工作流

除了根目录最初传的那个 SDXL 人像工作流 [`workflow.json`](workflow.json)（没动它），后面又按场景补了 12 个常用的，放在 [`workflows/`](workflows/) 下面：

- `workflows/video/` — Qwen 提示词 + Wan2.1 文生视频、Wan2.1 图生视频、首尾帧过渡（FLF2V）、LTX-Video 轻量文生视频
- `workflows/t2i/` — Qwen-Image 文生图（中文排版不错）、Flux.1-dev、SDXL Base + Refiner
- `workflows/i2i/` — Qwen-Image-Edit 指令改图、SDXL 图生图风格迁移、SDXL 局部重绘（Inpaint）
- `workflows/upscale-control/` — 4x-UltraSharp 超分放大 + 低重绘细节抛光、ControlNet Canny 电商产品换背景

每个工作流需要的模型名字、存放路径和显存参考都写在 [`workflows/README.md`](workflows/README.md) 里了，画布里也塞了 `Note` 节点。

## 怎么用

最简单直接克隆下来用 `python -m aitools` 调，也可以单个脚本拷走单独跑：

```bash
git clone https://github.com/qgs007/ai-tools-notes.git
cd ai-tools-notes

# 看一下有哪些工具
python -m aitools list

# 看个项目的 token 大概多少（默认会脱敏）
python -m aitools ctx . --stats-only --budget 128000

# 本地起一个网页卡片工具
python -m aitools card --open

# 字幕检查 / 双语合并
python -m aitools srt check examples/sample_en.srt
python -m aitools srt merge examples/sample_en.srt examples/sample_zh.srt -o out.ass --format ass

# 统计代码行数 & 查 Python 复杂函数
python -m aitools stats . --complexity

# 列出所有 ComfyUI 工作流
python -m aitools wf
```

如果想直接敲 `aitools` 命令，可以 `pip install -e .` 装一下（没外部依赖）。

跑测试：

```bash
python -m unittest discover -s tests -v
```

## 说明 & 一些小问题

- 主要是在 Windows + Python 3.12 上自己边写边试的，CI 里顺便挂了 Linux 跑一遍，不过有些边界情况肯定还没踩完。
- `ctxpack` 的 token 估算就是个经验公式（中文按 1.5 字/token、英文按 4 字符/token），拿来看个大概够用，别当精准计费算。
- 密钥脱敏也是正则匹配，肯定不能保证 100% 拦住所有写法，往外面发代码之前自己还是扫一眼比较稳。
- 卡片工具目前只有 8 套主题，浅色主题就一个 `Paper`，以后用到了再加。
- 仓库里只放工作流 json，模型权重太大了就不往 GitHub 传了。

## 后面想到再补的

- [ ] 卡片工具再加几套浅色主题，加个背景图拖拽
- [ ] 字幕工具支持直接按视频 fps 算时间偏移
- [ ] 再补几个常用 ComfyUI 抠图 / 扩图工作流
- [ ] `ctxpack` 支持直接写剪贴板（省得再重定向文件）

## License

MIT

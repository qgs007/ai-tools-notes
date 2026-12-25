# AI Workflows / 工作流存档

This repository keeps the original root-level [`workflow.json`](../workflow.json) verbatim so existing bookmarks and raw links remain unbroken.

## Included Workflow

| File | Engine | Model | Purpose |
| ---- | ------ | ----- | ------- |
| [`../workflow.json`](../workflow.json) | ComfyUI (v0.4) | `sd_xl_base_1.0.safetensors` | Photorealistic portrait generation (1024×1024, `dpmpp_2m` + `karras`, 25 steps, CFG 7.0) |

## Usage / 使用方法

1. Open ComfyUI in your browser.
2. Drag and drop `workflow.json` onto the ComfyUI canvas (or click **Load**).
3. Ensure `sd_xl_base_1.0.safetensors` is installed in `ComfyUI/models/checkpoints/`.
4. Adjust the positive/negative `CLIPTextEncode` prompts as needed and queue the prompt.

---

### Adding New Workflows

When adding more workflows in the future, place them inside this `workflows/` directory (e.g., `workflows/comfyui/`, `workflows/n8n/`) with a short Markdown note describing required models or nodes.

# ComfyUI 工作流整理

按平时用到的场景分了 4 个目录，共 12 个工作流，外加根目录原来那个 [`../workflow.json`](../workflow.json) 没动。

> 终端里可以用 `python -m aitools wf` 一眼看完所有工作流。

用法很简单：把对应的 `.json` 直接拖进 ComfyUI 画布就行，每个工作流里面都放了个 `Note` 节点写了模型文件名和大概参数。下面按分类列一下，方便查模型放哪个文件夹。

## 视频生成（`workflows/video/`）

| 文件 | 说明 | 用到的模型 | 大概显存 |
| ---- | ---- | ---------- | -------- |
| [`qwen-prompt-wan21-t2v.json`](video/qwen-prompt-wan21-t2v.json) | Qwen 扩写提示词 + Wan2.1 文生视频（832×480, 81 帧） | `wan2.1_t2v_1.3B_bf16.safetensors`、`umt5_xxl_fp8_e4m3fn_scaled.safetensors`、`wan_2.1_vae.safetensors` | 8–12 GB |
| [`qwen-wan21-i2v-480p.json`](video/qwen-wan21-i2v-480p.json) | Wan2.1 图生视频（480P） | `wan2.1_i2v_480p_14B_fp8_e4m3fn.safetensors`、`umt5_xxl_fp8_e4m3fn_scaled.safetensors`、`clip_vision_h.safetensors`、`wan_2.1_vae.safetensors` | 16–24 GB |
| [`wan22-flf2v-first-last-frame.json`](video/wan22-flf2v-first-last-frame.json) | 首尾帧过渡视频（FLF2V） | `wan2.1_flf2v_720p_14B_fp8_e4m3fn.safetensors`、`umt5_xxl_fp8_e4m3fn_scaled.safetensors`、`clip_vision_h.safetensors`、`wan_2.1_vae.safetensors` | 16–24 GB |
| [`ltx-video-fast-t2v.json`](video/ltx-video-fast-t2v.json) | LTX-Video 轻量文生视频，出片快一点 | `ltx-video-2b-v0.9.5.safetensors`、`t5xxl_fp8_e4m3fn.safetensors` | 6–10 GB |

## 文生图（`workflows/t2i/`）

| 文件 | 说明 | 用到的模型 | 大概显存 |
| ---- | ---- | ---------- | -------- |
| [`qwen-image-t2i.json`](t2i/qwen-image-t2i.json) | Qwen-Image 文生图（中文字渲染比 Flux 稳很多） | `qwen_image_fp8_e4m3fn.safetensors`、`qwen_2.5_vl_7b_fp8_scaled.safetensors`、`qwen_image_vae.safetensors` | 12–16 GB |
| [`flux1-dev-t2i.json`](t2i/flux1-dev-t2i.json) | Flux.1-dev 基础文生图 | `flux1-dev-fp8.safetensors`、`clip_l.safetensors`、`t5xxl_fp8_e4m3fn.safetensors`、`ae.safetensors` | 12–16 GB |
| [`sdxl-t2i-refiner.json`](t2i/sdxl-t2i-refiner.json) | SDXL Base + Refiner 两阶段出图 | `sd_xl_base_1.0.safetensors`、`sd_xl_refiner_1.0.safetensors` | 8–12 GB |

## 图生图 / 改图（`workflows/i2i/`）

| 文件 | 说明 | 用到的模型 | 大概显存 |
| ---- | ---- | ---------- | -------- |
| [`qwen-image-edit-i2i.json`](i2i/qwen-image-edit-i2i.json) | Qwen-Image-Edit 指令改图，一句话换背景/换衣服 | `qwen_image_edit_fp8_e4m3fn.safetensors`、`qwen_2.5_vl_7b_fp8_scaled.safetensors`、`qwen_image_vae.safetensors` | 12–16 GB |
| [`sdxl-img2img-restyle.json`](i2i/sdxl-img2img-restyle.json) | SDXL 图生图 / 风格迁移（默认 denoise 0.55） | `sd_xl_base_1.0.safetensors` | 8 GB |
| [`sdxl-inpaint-object-replace.json`](i2i/sdxl-inpaint-object-replace.json) | SDXL 局部重绘（在 LoadImage 右键 Open in MaskEditor 涂遮罩） | `sd_xl_base_1.0.safetensors` | 8 GB |

## 放大与控图（`workflows/upscale-control/`）

| 文件 | 说明 | 用到的模型 | 大概显存 |
| ---- | ---- | ---------- | -------- |
| [`upscale-4x-detail-enhance.json`](upscale-control/upscale-4x-detail-enhance.json) | 4x-UltraSharp 放大再缩回 0.5×（净 2×），加 0.30 低重绘补细节 | `4x-UltraSharp.pth`、`sd_xl_base_1.0.safetensors` | 8–12 GB |
| [`controlnet-canny-product-shot.json`](upscale-control/controlnet-canny-product-shot.json) | Canny 线稿控图，适合产品换背景 | `sd_xl_base_1.0.safetensors`、`control-lora-canny-rank256.safetensors` | 8–12 GB |

## 根目录旧的那个

- [`../workflow.json`](../workflow.json)：最早上传的 SDXL 人像出图工作流（`sd_xl_base_1.0.safetensors`，1024×1024，25 步），保留在原地没删。

## 模型放哪

| 目录 | 文件 |
| ---- | ---- |
| `ComfyUI/models/checkpoints/` | `sd_xl_base_1.0.safetensors`、`sd_xl_refiner_1.0.safetensors`、`ltx-video-2b-v0.9.5.safetensors` |
| `ComfyUI/models/diffusion_models/` | `wan2.1_t2v_1.3B_bf16.safetensors`、`wan2.1_i2v_480p_14B_fp8_e4m3fn.safetensors`、`wan2.1_flf2v_720p_14B_fp8_e4m3fn.safetensors`、`qwen_image_fp8_e4m3fn.safetensors`、`qwen_image_edit_fp8_e4m3fn.safetensors`、`flux1-dev-fp8.safetensors` |
| `ComfyUI/models/text_encoders/` | `umt5_xxl_fp8_e4m3fn_scaled.safetensors`、`qwen_2.5_vl_7b_fp8_scaled.safetensors`、`t5xxl_fp8_e4m3fn.safetensors`、`clip_l.safetensors` |
| `ComfyUI/models/vae/` | `wan_2.1_vae.safetensors`、`qwen_image_vae.safetensors`、`ae.safetensors` |
| `ComfyUI/models/clip_vision/` | `clip_vision_h.safetensors` |
| `ComfyUI/models/controlnet/` | `control-lora-canny-rank256.safetensors` |
| `ComfyUI/models/upscale_models/` | `4x-UltraSharp.pth` |

> ComfyUI 记得别太老，不然 `WanImageToVideo`、`TextEncodeQwenImageEdit` 这些原生节点可能找不到。另外不同显卡内存差异挺大，爆显存的话可以把分辨率或帧数调小点，或者换量化模型。

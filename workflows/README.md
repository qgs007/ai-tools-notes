# ComfyUI Workflows Library / ComfyUI 工作流大全

A categorized collection of **12 ready-to-load, fully wired ComfyUI (v0.4) workflows** covering **Video (Qwen / Wan2.1 / Wan2.2 FLF2V / LTX-Video)**, **Text-to-Image (Qwen-Image / Flux.1 / SDXL Refiner)**, **Image-to-Image (Qwen-Image-Edit / SDXL Img2Img / Inpaint)**, and **Upscale & ControlNet** — plus your original root-level [`../workflow.json`](../workflow.json) preserved verbatim.

按场景分好类的 **12 套开箱即用、连线完整的 ComfyUI（v0.4）工作流**：涵盖 **视频生成（Qwen 提示词 + Wan2.1 / 首尾帧 / LTX）**、**文生图（Qwen-Image / Flux.1 / SDXL Refiner）**、**图生图与改图（Qwen-Image-Edit / 风格迁移 / 局部重绘）**、**超分放大与 ControlNet 控图**；根目录原有的 [`../workflow.json`](../workflow.json) 保持原样未动。

> Quick inspect from terminal / 命令行一览所有工作流：
> ```bash
> python -m aitools wf
> ```

---

## 1. Video Generation / 视频生成 (`workflows/video/`)

| File | Description | Key Models | Suggested VRAM |
| ---- | ----------- | ---------- | -------------- |
| [`video/qwen-prompt-wan21-t2v.json`](video/qwen-prompt-wan21-t2v.json) | **Qwen Prompt + Wan2.1 文生视频 (T2V)** — 832×480, 81f @ 16fps (~5s) | `wan2.1_t2v_1.3B_bf16.safetensors`, `umt5_xxl_fp8_e4m3fn_scaled.safetensors`, `wan_2.1_vae.safetensors` | 8–12 GB |
| [`video/qwen-wan21-i2v-480p.json`](video/qwen-wan21-i2v-480p.json) | **Wan2.1 图生视频 (I2V 480P)** — 首帧图 + 动作描述生成动态视频 | `wan2.1_i2v_480p_14B_fp8_e4m3fn.safetensors`, `umt5_xxl_fp8_e4m3fn_scaled.safetensors`, `clip_vision_h.safetensors`, `wan_2.1_vae.safetensors` | 16–24 GB |
| [`video/wan22-flf2v-first-last-frame.json`](video/wan22-flf2v-first-last-frame.json) | **Wan 首尾帧过渡视频 (FLF2V)** — 上传首帧与尾帧自动平滑过渡 | `wan2.1_flf2v_720p_14B_fp8_e4m3fn.safetensors`, `umt5_xxl_fp8_e4m3fn_scaled.safetensors`, `clip_vision_h.safetensors`, `wan_2.1_vae.safetensors` | 16–24 GB |
| [`video/ltx-video-fast-t2v.json`](video/ltx-video-fast-t2v.json) | **LTX-Video 轻量高速文生视频** — 低显存快速出片，768×512, 97f @ 24fps | `ltx-video-2b-v0.9.5.safetensors`, `t5xxl_fp8_e4m3fn.safetensors` | 6–10 GB |

## 2. Text-to-Image / 文生图 (`workflows/text-to-image/`)

| File | Description | Key Models | Suggested VRAM |
| ---- | ----------- | ---------- | -------------- |
| [`text-to-image/qwen-image-t2i.json`](text-to-image/qwen-image-t2i.json) | **Qwen-Image 原生文生图** — 超强中英文文字渲染与海报排版（1328×1328） | `qwen_image_fp8_e4m3fn.safetensors`, `qwen_2.5_vl_7b_fp8_scaled.safetensors`, `qwen_image_vae.safetensors` | 12–16 GB |
| [`text-to-image/flux1-dev-t2i.json`](text-to-image/flux1-dev-t2i.json) | **Flux.1-dev 高画质写实文生图** — FluxGuidance 3.5, 20 steps | `flux1-dev-fp8.safetensors`, `clip_l.safetensors`, `t5xxl_fp8_e4m3fn.safetensors`, `ae.safetensors` | 12–16 GB |
| [`text-to-image/sdxl-t2i-refiner.json`](text-to-image/sdxl-t2i-refiner.json) | **SDXL Base + Refiner 两阶段文生图** — Base 0→20 步 + Refiner 20→25 步 | `sd_xl_base_1.0.safetensors`, `sd_xl_refiner_1.0.safetensors` | 8–12 GB |

## 3. Image-to-Image & Editing / 图生图与改图 (`workflows/image-to-image/`)

| File | Description | Key Models | Suggested VRAM |
| ---- | ----------- | ---------- | -------------- |
| [`image-to-image/qwen-image-edit-i2i.json`](image-to-image/qwen-image-edit-i2i.json) | **Qwen-Image-Edit 指令式图生图 / 改图** — 一句话换背景、换装、调光 | `qwen_image_edit_fp8_e4m3fn.safetensors`, `qwen_2.5_vl_7b_fp8_scaled.safetensors`, `qwen_image_vae.safetensors` | 12–16 GB |
| [`image-to-image/sdxl-img2img-restyle.json`](image-to-image/sdxl-img2img-restyle.json) | **SDXL 通用图生图 / 风格迁移** — 默认 denoise `0.55` | `sd_xl_base_1.0.safetensors` | 8 GB |
| [`image-to-image/sdxl-inpaint-object-replace.json`](image-to-image/sdxl-inpaint-object-replace.json) | **SDXL 局部重绘 (Inpainting)** — 涂抹遮罩即可换装/换物体/换背景 | `sd_xl_base_1.0.safetensors` | 8 GB |

## 4. Upscale & ControlNet / 超分放大与控图 (`workflows/upscale-and-control/`)

| File | Description | Key Models | Suggested VRAM |
| ---- | ----------- | ---------- | -------------- |
| [`upscale-and-control/upscale-4x-detail-enhance.json`](upscale-and-control/upscale-4x-detail-enhance.json) | **4x-UltraSharp 超分放大 + 细节重绘** — 放大 4× 后缩回 0.5×（净 2×）+ 0.30 低重绘抛光 | `4x-UltraSharp.pth`, `sd_xl_base_1.0.safetensors` | 8–12 GB |
| [`upscale-and-control/controlnet-canny-product-shot.json`](upscale-and-control/controlnet-canny-product-shot.json) | **ControlNet Canny 线稿控图（电商产品换场景）** — 内置 Canny 边缘提取锁定产品轮廓 | `sd_xl_base_1.0.safetensors`, `control-lora-canny-rank256.safetensors` | 8–12 GB |

## 5. Preserved Original Workflow / 原有工作流存档

| File | Engine | Model | Purpose |
| ---- | ------ | ----- | ------- |
| [`../workflow.json`](../workflow.json) | ComfyUI (v0.4) | `sd_xl_base_1.0.safetensors` | Original SDXL photorealistic portrait workflow (1024×1024, `dpmpp_2m` + `karras`, 25 steps, CFG 7.0) |

---

## Model Folder Placement / 模型存放路径对照

| ComfyUI Folder | Files |
| -------------- | ----- |
| `ComfyUI/models/checkpoints/` | `sd_xl_base_1.0.safetensors`, `sd_xl_refiner_1.0.safetensors`, `ltx-video-2b-v0.9.5.safetensors` |
| `ComfyUI/models/diffusion_models/` | `wan2.1_t2v_1.3B_bf16.safetensors`, `wan2.1_i2v_480p_14B_fp8_e4m3fn.safetensors`, `wan2.1_flf2v_720p_14B_fp8_e4m3fn.safetensors`, `qwen_image_fp8_e4m3fn.safetensors`, `qwen_image_edit_fp8_e4m3fn.safetensors`, `flux1-dev-fp8.safetensors` |
| `ComfyUI/models/text_encoders/` | `umt5_xxl_fp8_e4m3fn_scaled.safetensors`, `qwen_2.5_vl_7b_fp8_scaled.safetensors`, `t5xxl_fp8_e4m3fn.safetensors`, `clip_l.safetensors` |
| `ComfyUI/models/vae/` | `wan_2.1_vae.safetensors`, `qwen_image_vae.safetensors`, `ae.safetensors` |
| `ComfyUI/models/clip_vision/` | `clip_vision_h.safetensors` |
| `ComfyUI/models/controlnet/` | `control-lora-canny-rank256.safetensors` |
| `ComfyUI/models/upscale_models/` | `4x-UltraSharp.pth` |

## How to Use / 使用方法

1. Download any `.json` file from the tables above (or clone this repository).
2. Open ComfyUI in your browser and drag-and-drop the `.json` file directly onto the canvas (or click **Workflow → Open**).
3. Read the embedded **Workflow Guide / 使用说明** `Note` node on each canvas for model filenames and recommended parameters.
4. Put the corresponding weights into the `ComfyUI/models/...` folders listed above, update any `LoadImage` input, and click **Queue Prompt**.

> **Note**: Keep ComfyUI updated to a recent version so native nodes (`WanImageToVideo`, `WanFirstLastFrameToVideo`, `TextEncodeQwenImageEdit`, `ModelSamplingAuraFlow`, `LTXVConditioning`, etc.) are available without needing extra custom nodes.

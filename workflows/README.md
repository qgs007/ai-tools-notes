# ComfyUI Workflows

12 wired workflows grouped by use case, plus the original [`../workflow.json`](../workflow.json) left at the repo root.

> Tip: run `python -m aitools wf` to list all workflow JSONs from the terminal.

Drag and drop any `.json` file onto the ComfyUI canvas to open it. Each file also has a `Note` node inside with the model filenames and suggested settings.

## Video (`workflows/video/`)

| File | What it does | Models needed | Approx VRAM |
| ---- | ------------ | ------------- | ----------- |
| [`qwen-prompt-wan21-t2v.json`](video/qwen-prompt-wan21-t2v.json) | Qwen-expanded prompt + Wan2.1 text-to-video (832×480, 81 frames) | `wan2.1_t2v_1.3B_bf16.safetensors`, `umt5_xxl_fp8_e4m3fn_scaled.safetensors`, `wan_2.1_vae.safetensors` | 8–12 GB |
| [`qwen-wan21-i2v-480p.json`](video/qwen-wan21-i2v-480p.json) | Wan2.1 image-to-video (480p) | `wan2.1_i2v_480p_14B_fp8_e4m3fn.safetensors`, `umt5_xxl_fp8_e4m3fn_scaled.safetensors`, `clip_vision_h.safetensors`, `wan_2.1_vae.safetensors` | 16–24 GB |
| [`wan22-flf2v-first-last-frame.json`](video/wan22-flf2v-first-last-frame.json) | First-last-frame video transition (FLF2V) | `wan2.1_flf2v_720p_14B_fp8_e4m3fn.safetensors`, `umt5_xxl_fp8_e4m3fn_scaled.safetensors`, `clip_vision_h.safetensors`, `wan_2.1_vae.safetensors` | 16–24 GB |
| [`ltx-video-fast-t2v.json`](video/ltx-video-fast-t2v.json) | Faster lightweight LTX-Video T2V | `ltx-video-2b-v0.9.5.safetensors`, `t5xxl_fp8_e4m3fn.safetensors` | 6–10 GB |

## Text-to-image (`workflows/t2i/`)

| File | What it does | Models needed | Approx VRAM |
| ---- | ------------ | ------------- | ----------- |
| [`qwen-image-t2i.json`](t2i/qwen-image-t2i.json) | Qwen-Image T2V/T2I poster generation (great at text rendering) | `qwen_image_fp8_e4m3fn.safetensors`, `qwen_2.5_vl_7b_fp8_scaled.safetensors`, `qwen_image_vae.safetensors` | 12–16 GB |
| [`flux1-dev-t2i.json`](t2i/flux1-dev-t2i.json) | Basic Flux.1-dev text-to-image | `flux1-dev-fp8.safetensors`, `clip_l.safetensors`, `t5xxl_fp8_e4m3fn.safetensors`, `ae.safetensors` | 12–16 GB |
| [`sdxl-t2i-refiner.json`](t2i/sdxl-t2i-refiner.json) | Two-stage SDXL Base + Refiner | `sd_xl_base_1.0.safetensors`, `sd_xl_refiner_1.0.safetensors` | 8–12 GB |

## Image-to-image & editing (`workflows/i2i/`)

| File | What it does | Models needed | Approx VRAM |
| ---- | ------------ | ------------- | ----------- |
| [`qwen-image-edit-i2i.json`](i2i/qwen-image-edit-i2i.json) | Instruction-based editing with Qwen-Image-Edit | `qwen_image_edit_fp8_e4m3fn.safetensors`, `qwen_2.5_vl_7b_fp8_scaled.safetensors`, `qwen_image_vae.safetensors` | 12–16 GB |
| [`sdxl-img2img-restyle.json`](i2i/sdxl-img2img-restyle.json) | Standard SDXL img2img / restyle (default denoise `0.55`) | `sd_xl_base_1.0.safetensors` | 8 GB |
| [`sdxl-inpaint-object-replace.json`](i2i/sdxl-inpaint-object-replace.json) | SDXL inpainting (right-click `LoadImage` -> Open in MaskEditor) | `sd_xl_base_1.0.safetensors` | 8 GB |

## Upscale & control (`workflows/upscale-control/`)

| File | What it does | Models needed | Approx VRAM |
| ---- | ------------ | ------------- | ----------- |
| [`upscale-4x-detail-enhance.json`](upscale-control/upscale-4x-detail-enhance.json) | 4x-UltraSharp scaled back 0.5x (net 2x) + `0.30` denoise pass | `4x-UltraSharp.pth`, `sd_xl_base_1.0.safetensors` | 8–12 GB |
| [`controlnet-canny-product-shot.json`](upscale-control/controlnet-canny-product-shot.json) | Canny edge control for product background swaps | `sd_xl_base_1.0.safetensors`, `control-lora-canny-rank256.safetensors` | 8–12 GB |

## Original root file

- [`../workflow.json`](../workflow.json): the first SDXL portrait workflow I uploaded (`sd_xl_base_1.0.safetensors`, 1024×1024, 25 steps), kept as-is.

## Where models go

| ComfyUI folder | Files |
| -------------- | ----- |
| `ComfyUI/models/checkpoints/` | `sd_xl_base_1.0.safetensors`, `sd_xl_refiner_1.0.safetensors`, `ltx-video-2b-v0.9.5.safetensors` |
| `ComfyUI/models/diffusion_models/` | `wan2.1_t2v_1.3B_bf16.safetensors`, `wan2.1_i2v_480p_14B_fp8_e4m3fn.safetensors`, `wan2.1_flf2v_720p_14B_fp8_e4m3fn.safetensors`, `qwen_image_fp8_e4m3fn.safetensors`, `qwen_image_edit_fp8_e4m3fn.safetensors`, `flux1-dev-fp8.safetensors` |
| `ComfyUI/models/text_encoders/` | `umt5_xxl_fp8_e4m3fn_scaled.safetensors`, `qwen_2.5_vl_7b_fp8_scaled.safetensors`, `t5xxl_fp8_e4m3fn.safetensors`, `clip_l.safetensors` |
| `ComfyUI/models/vae/` | `wan_2.1_vae.safetensors`, `qwen_image_vae.safetensors`, `ae.safetensors` |
| `ComfyUI/models/clip_vision/` | `clip_vision_h.safetensors` |
| `ComfyUI/models/controlnet/` | `control-lora-canny-rank256.safetensors` |
| `ComfyUI/models/upscale_models/` | `4x-UltraSharp.pth` |

> Keep ComfyUI reasonably up to date so built-in nodes like `WanImageToVideo` and `TextEncodeQwenImageEdit` show up without extra custom nodes. If you run out of VRAM, lower resolution/frame count or use a quantized model.

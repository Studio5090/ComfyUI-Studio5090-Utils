# Studio5090

**Studio5090 is a series of ComfyUI workflows designed by a VFX artist, built the way a film studio works: cast it, create it, render it.**

Designed by Alan Rosenfeld.

[![Watch the Studio5090 demos on Vimeo](https://img.shields.io/badge/%E2%96%B6%20Watch%20the%20demos-Vimeo%20Showcase-1ab7ea?style=for-the-badge&logo=vimeo&logoColor=white)](https://vimeo.com/showcase/12492601)

---

## What's new in v2.0

- **Faster, lighter prompt writing.**  Prompts are written by ComfyUI's built-in **Generate Text** node with qwen3.5 9B int8.  No Ollama and no third-party prompt node.  About 9 seconds on an RTX 5090 and about 23 seconds on an 8 GB card.
- **LTX-2.5 recommended, alongside LTX-2.3.**  Both are supported.  LTX-2.5 behaves much more predictably within the Studio5090 workflow, and its int8 version fits 8 GB cards, with 5-second clips in about 3 minutes on an RTX 3070.  LTX-2.5 renders straight to 10-bit HDR ProRes (HDR10, BT.2020) by default.  LTX-2.3 renders standard video.
- **Lighter to download.**  Roughly 50 GB less with the recommended int8 and fp8 files.
- **Faster images.**  FLUX.2 fp8mixed renders in half the time with the same quality.
- **Runs on 8 GB cards.**  A full Casting run, with character, voice, turntable and audition, works on an RTX 3070 in about 36 minutes.
- **Smarter system prompts, rewritten and tested.**  The LTX prompt engine keeps every beat in order and copies your camera direction word for word.  Rigid Body Dynamics keeps lettering intact.  Creature FX never invents hands on creatures that have none.  The FLUX.2 formatter turns "no" and "without" into what is there.  The Casting Director keeps a voice's age, gender and region.
- **New Studio5090 Render LLM node.**  Three buttons, LTX Prompt, Rigid Body and Creature FX, choose the system prompt for Generate Text in RENDER.
- **Aspect ratios for every format.**  16:9, 9:16 Vertical, 4:3 TV and the classic cinema ratios, with Letterbox mattes.
- **Built for the latest ComfyUI Desktop** and its Modern Node Design.
- **Removed:** the HDR Render Queue and its LTX-2.3 HDR workflow.  For HDR, use LTX-2.5.

---

## Before you begin: download the starter project

**Studio5090 needs its starter project to be in place before you open any workflow.**  The workflows, examples and test files all live inside it.

Go to the **[Releases page](https://github.com/Studio5090/ComfyUI-Studio5090-Utils/releases/latest)** and download these three files:

| File | What it is |
|---|---|
| `STUDIO5090.zip` | The starter project.  Required. |
| `Studio5090.Documentation.pdf` | How every part of Studio5090 works. |
| `Studio5090.Bible.pdf` | Recipes, render style samples and tricks. |

---

## Installation

### 1. Extract the starter project

Extract `STUDIO5090.zip` into your ComfyUI **output** folder.

**On Windows:** right-click `STUDIO5090.zip` and choose **Extract All**.  Windows adds `\STUDIO5090` to the end of the destination path.  **Delete that part**, so the path ends in `\ComfyUI\output`, then click **Extract**.

When you are done, this folder must exist:

```
ComfyUI/output/STUDIO5090/STUDIO5090/
```

If the folder ends up one level too deep (`STUDIO5090/STUDIO5090/STUDIO5090`), Studio5090 tells you when ComfyUI starts.  Move everything inside the inner `STUDIO5090` folder up one level, then delete the empty inner folder.

### 2. Install the Studio5090 nodes

**With git:** open a terminal in `ComfyUI/custom_nodes/` and run

```
git clone https://github.com/Studio5090/ComfyUI-Studio5090-Utils
```

**Without git:** on this page, click the green **Code** button, then **Download ZIP**.  Unzip it, **rename the folder from `ComfyUI-Studio5090-Utils-main` to `ComfyUI-Studio5090-Utils`**, and move it into `ComfyUI/custom_nodes/`.

Keep only one copy of Studio5090 in `custom_nodes`.  If you had an earlier copy, remove it first.

### 3. Restart ComfyUI

Restart ComfyUI completely, not just the browser page.

---

## First run

### STEP 1: Open the Casting template

Open the **Casting** template first.  It contains every model Studio5090 uses, so it is the best way to get everything installed at once.

The templates are in `ComfyUI/custom_nodes/ComfyUI-Studio5090-Utils/templates/product_workflows/`.  Drag `CASTING_TEMPLATE.json` onto ComfyUI to open it.

- Use **ComfyUI Manager > Install Missing Custom Nodes** to install the other node packs the workflow needs, then restart ComfyUI.
- Download any missing models.  ComfyUI lists them when the workflow opens and offers the download.  The **Models** section below lists every file and the folder it goes in, and each template has a MODELS note with the same links.
- The templates open with example images and prompts in place.  Until you load your own images, Load Image nodes may show a red file-not-found box.  That is expected.

### STEP 2: Prompt writing with Generate Text

Studio5090 writes its prompts with ComfyUI's built-in **Generate Text** node.  There is nothing extra to install.

1. Download `qwen3.5_9b_int8_convrot.safetensors` into `ComfyUI/models/text_encoders/` (link in the **Models** section below).
2. The templates already wire it up.  A **Load CLIP** node loads the model, Studio5090 feeds the system prompt (in RENDER, from the **Studio5090 Render LLM** buttons), **Generate Text** writes the prompt, and a **VRAM Debug** node unloads the model before the render so the graphics card has room.
3. Leave Generate Text's settings as they are in the templates (thinking off, temperature 0.6, max length 1024).

The int8 model runs about as well as the full bf16 version and is about 3 times faster on an 8 GB card.

### STEP 3: Two ComfyUI settings

**Modern Node Design.**  Studio5090 v2.0 was built and tested with **Settings > Comfy > Nodes 2.0 > Modern Node Design** turned on, and the current documentation and newest demo video use it.  Older videos show the previous node design.  Switching back to the old design has not been tested.

![Modern Node Design setting](docs/images/modern_node_design.png)

**Video Helper Suite output files.**  In **Settings > 🎥🅥🅗🅢 > Output**, turn **off** both "Keep required intermediate files after successful execution" and "Save png of first frame for metadata".  With them on, every video also leaves behind a silent copy and a PNG, and Studio5090 cannot give the finished file its final name.

![Video Helper Suite output settings](docs/images/vhs_output_settings.png)

### STEP 4: Run Casting

Run the Casting workflow.  If ComfyUI reports a missing model, download it from the popup or from the **Models** section below.

---

## The three tools

**Casting:** create a character, give them a voice and an accent, and audition them on camera.

**Create:** build images and character sheets with FLUX.2 and QWEN, including full sets of multi-angle views.

**RENDER:** turn your images and audio into finished video with LTX-2.3 or LTX-2.5, from first frame to last frame.

Watch each one in action in the **[Studio5090 Vimeo Showcase](https://vimeo.com/showcase/12492601)**.

---

## Models

These are the files the v2.0 templates load.  Folder names are inside `ComfyUI/models/`.  You may have to accept a license on Hugging Face before some downloads.

**Prompt writing (all three templates)**

| File | Folder |
|---|---|
| [qwen3.5_9b_int8_convrot.safetensors](https://huggingface.co/Comfy-Org/MOSS-Image/blob/main/text_encoders/qwen3.5_9b_int8_convrot.safetensors) | text_encoders |

**FLUX.2 (Casting, Create)**

| File | Folder |
|---|---|
| [flux2_dev_fp8mixed.safetensors](https://huggingface.co/Comfy-Org/flux2-dev/blob/main/split_files/diffusion_models/flux2_dev_fp8mixed.safetensors) | diffusion_models |
| [mistral_3_small_flux2_fp8.safetensors](https://huggingface.co/Comfy-Org/flux2-dev/blob/main/split_files/text_encoders/mistral_3_small_flux2_fp8.safetensors) | text_encoders |
| [flux2-vae.safetensors](https://huggingface.co/Comfy-Org/flux2-dev/blob/main/split_files/vae/flux2-vae.safetensors) | vae |
| [Flux_2-Turbo-LoRA_comfyui.safetensors](https://huggingface.co/Comfy-Org/flux2-dev/blob/main/split_files/loras/Flux_2-Turbo-LoRA_comfyui.safetensors) | loras |

**Qwen Image Edit and Multi Angle (Casting, Create)**

| File | Folder |
|---|---|
| [qwen_image_edit_2511_bf16.safetensors](https://huggingface.co/Comfy-Org/Qwen-Image-Edit_ComfyUI/blob/main/split_files/diffusion_models/qwen_image_edit_2511_bf16.safetensors) | diffusion_models |
| [qwen_2.5_vl_7b_fp8_scaled.safetensors](https://huggingface.co/Comfy-Org/Qwen-Image_ComfyUI/blob/main/split_files/text_encoders/qwen_2.5_vl_7b_fp8_scaled.safetensors) | text_encoders |
| [qwen_image_vae.safetensors](https://huggingface.co/Comfy-Org/Qwen-Image_ComfyUI/blob/main/split_files/vae/qwen_image_vae.safetensors) | vae |
| [qwen-image-edit-2511-multiple-angles-lora.safetensors](https://huggingface.co/fal/Qwen-Image-Edit-2511-Multiple-Angles-LoRA/blob/main/qwen-image-edit-2511-multiple-angles-lora.safetensors) | loras |
| [Qwen-Image-Edit-2511-Lightning-8steps-V1.0-bf16.safetensors](https://huggingface.co/lightx2v/Qwen-Image-Edit-2511-Lightning/blob/main/Qwen-Image-Edit-2511-Lightning-8steps-V1.0-bf16.safetensors) | loras |

**LTX-2.5 (Casting, Render), recommended**

| File | Folder |
|---|---|
| [ltx-2.5-22b-distilled-transformer-comfy-int8-convrot.safetensors](https://huggingface.co/Lightricks/LTX-2.5/blob/main/diffusion_models/ltx-2.5-22b-distilled-transformer-comfy-int8-convrot.safetensors) | diffusion_models |
| [gemma4-12b-with-proj-ltx-2.5-comfy-int8-convrot.safetensors](https://huggingface.co/Lightricks/LTX-2.5/blob/main/text_encoders/gemma4-12b-with-proj-ltx-2.5-comfy-int8-convrot.safetensors) | text_encoders |
| [ltx-2.5-video-vae-conv-bf16.safetensors](https://huggingface.co/Lightricks/LTX-2.5/blob/main/vae/ltx-2.5-video-vae-conv-bf16.safetensors) | vae |
| [ltx-2.5-audio-vae-bf16.safetensors](https://huggingface.co/Lightricks/LTX-2.5/blob/main/vae/ltx-2.5-audio-vae-bf16.safetensors) | vae |
| [ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors](https://huggingface.co/Lightricks/LTX-2.5/blob/main/latent_upscale_models/ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors) | latent_upscale_models |

**LTX-2.3 (Casting, Render)**

| File | Folder |
|---|---|
| [ltx-2.3-22b-dev_transformer_only_bf16.safetensors](https://huggingface.co/Kijai/LTX2.3_comfy/blob/main/diffusion_models/ltx-2.3-22b-dev_transformer_only_bf16.safetensors) | checkpoints |
| [gemma_3_12B_it.safetensors](https://huggingface.co/Comfy-Org/ltx-2/blob/main/split_files/text_encoders/gemma_3_12B_it.safetensors) | text_encoders |
| [ltx-2.3_text_projection_bf16.safetensors](https://huggingface.co/Kijai/LTX2.3_comfy/blob/main/text_encoders/ltx-2.3_text_projection_bf16.safetensors) | text_encoders |
| [ltx-2.3-22b-distilled-lora-384-1.1.safetensors](https://huggingface.co/Lightricks/LTX-2.3/blob/main/ltx-2.3-22b-distilled-lora-384-1.1.safetensors) | loras |
| [ltx-2-19b-ic-lora-detailer.safetensors](https://huggingface.co/Lightricks/LTX-2-19b-IC-LoRA-Detailer/blob/main/ltx-2-19b-ic-lora-detailer.safetensors) | loras |
| [pruna_ltx2.3_vae_comfy_bf16.safetensors](https://huggingface.co/Kijai/LTX2.3_comfy/blob/main/vae/pruna_ltx2.3_vae_comfy_bf16.safetensors) | vae |
| [LTX23_audio_vae_bf16.safetensors](https://huggingface.co/Kijai/LTX2.3_comfy/blob/main/vae/LTX23_audio_vae_bf16.safetensors) | checkpoints |
| [ltx-2.3-spatial-upscaler-x2-1.1.safetensors](https://huggingface.co/Lightricks/LTX-2.3/blob/main/ltx-2.3-spatial-upscaler-x2-1.1.safetensors) | latent_upscale_models |
| [ltx-2.3-spatial-upscaler-x1.5-1.0.safetensors](https://huggingface.co/Lightricks/LTX-2.3/blob/main/ltx-2.3-spatial-upscaler-x1.5-1.0.safetensors) | latent_upscale_models |

**Previews and audio (Casting, Render)**

| File | Folder |
|---|---|
| [taeltx2_3.safetensors](https://huggingface.co/Kijai/LTX2.3_comfy/blob/main/vae/taeltx2_3.safetensors) | vae |
| [MelBandRoformer_fp32.safetensors](https://huggingface.co/Kijai/MelBandRoFormer_comfy/blob/main/MelBandRoformer_fp32.safetensors) | diffusion_models |

---

## Writing prompts

- **One beat per sentence.**  Write each action as its own sentence, in the order it happens.  The LLM keeps every beat far more reliably that way.
- **Creatures without hands.**  When a creature without hands places or lifts something, LTX tends to grow fingers.  Add `fingers, hands` to the negative prompt.
- **Underwater shots.**  Say "underwater" for seabed and ocean-floor shots.

---

## Aspect ratios and Letterbox

Pick your delivery ratio in **Studio5090 Aspect Ratio**.  LTX renders the nearest frame it can make, and **Studio5090 Letterbox** adds top and bottom bars to bring it to the exact ratio, much like shooting a little open and framing for the matte.

LTX frame sizes move in fixed steps, so some ratios render slightly open.

| Delivery ratio | LTX renders (P3) | Render ratio |
|---|---|---|
| 1.85:1 Theatrical Flat | 1152 x 640 | 1.80:1 |
| 1.90:1 DCI / Digital IMAX | 1152 x 640 | 1.80:1 |
| 2.00:1 Univisium | 1280 x 640 | 2.00:1 |
| 2.20:1 70mm | 1408 x 640 | 2.20:1 |
| 2.35:1 Classic Scope | 1536 x 640 | 2.40:1 |
| 2.39:1 Scope | 1536 x 640 | 2.40:1 |

1.85 and 1.90 share one render frame, so one render serves both and only the Letterbox matte differs.

2.35 and 2.39 render at 2.40:1, which is already slightly wider than either.  Letterbox only adds top and bottom bars, so it leaves these frames as they are.  For an exact 2.35 or 2.39 delivery, trim a little off the sides in your edit, about 2% for 2.35 and under 1% for 2.39.  The console prints the real render size for every shot, and output files are named by it.

---

## Your own copies of the text files

Accents, render styles and the LLM instructions are plain text files.  To change one, copy it into `ComfyUI/output/STUDIO5090/` and edit the copy.  Your copy is used in place of the toolkit's, and updates never overwrite it.  See `STUDIO5090_TIPS.md`.

---

## License

MIT License.  See `LICENSE` and `THIRD_PARTY_LICENSES.md`.

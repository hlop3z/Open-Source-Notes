# Local media generation studio

**Domain:** content · **Uses:** commercial, internal, personal · **Status:** draft

Generate and finish images, video, voice and music on your own GPU. ComfyUI is the shared engine, but most jobs have their own app and a fallback, so no single tool or model is a point of failure.

## When to use

Creators and small teams with an NVIDIA GPU (24 GB of VRAM is comfortable) who want to replace several media subscriptions. Not for many people generating at once on one GPU, or for machines without a strong graphics card.

## Parameters

- `media_types`: Which of image, video, voice and music you need. Install only those.
- `hardware`: GPU VRAM, system RAM and free SSD space. These decide which models fit.
- `intended_use`: Personal, internal or client work. This decides which model weights are allowed.
- `style_guide`: Look, characters, voices and formats to keep consistent.

## Inputs and outputs

- **In:** creative brief, style guide
- **Out:** finished media, saved recipes

## Roles

| Role | Why | Candidates | Required |
| --- | --- | --- | --- |
| `media-engine` | Runs the open image, video and audio models behind one local API that other apps share. | [ComfyUI](https://github.com/Comfy-Org/ComfyUI), [LocalAI](https://github.com/mudler/LocalAI) | yes |
| `image-generation` | Ready-made image apps for daily use, with raw ComfyUI graphs when an app isn't enough. | [FreeField](https://github.com/neuregex/freefield), [InvokeAI](https://github.com/invoke-ai/InvokeAI), [ComfyUI](https://github.com/Comfy-Org/ComfyUI) | yes |
| `video-generation` | Generated clips, character swaps, stock-based shorts and code-rendered motion graphics are different jobs. | [FreeField](https://github.com/neuregex/freefield), [OpenJutsu](https://github.com/D3voz/openjutsu), [MoneyPrinterTurbo](https://github.com/harry0703/MoneyPrinterTurbo), [Hyperframes](https://github.com/heygen-com/hyperframes) | no |
| `3d-generation` | Turn an approved still into a 3D model for renders, games or printing, or into a turntable video. | [Pixal3D](https://github.com/TencentARC/Pixal3D), [TRELLIS.2](https://github.com/microsoft/TRELLIS.2), [TripoSplat](https://github.com/VAST-AI-Research/TripoSplat) | no |
| `agent-skills` | Optional. Helps a coding agent build, light, animate and check scenes in Blender, which you install separately. | [Blender Skills](https://github.com/EL4CTEO/blender-skills) | no |
| `voice-generation` | Narration, voice cloning and dubbing. | [Voicebox](https://github.com/jamiepine/voicebox), [LuxTTS](https://github.com/ysharma3501/LuxTTS), [VoiceStudio](https://github.com/debpalash/voicestudio), [GPT-SoVITS](https://github.com/bilibili/GPT-SoVITS), [Chatterbox](https://github.com/resemble-ai/chatterbox) | no |
| `music-generation` | Background tracks and songs. ACE-Step is a dedicated tool; the others bundle a music model. | [ACE-Step 1.5](https://github.com/ACE-Music/ACE-Step-1.5), [FreeField](https://github.com/neuregex/freefield), [VoiceStudio](https://github.com/debpalash/voicestudio) | no |
| `speech-to-text` | Subtitles and transcripts from the finished narration. | [whisper.cpp](https://github.com/ggml-org/whisper.cpp), [Whisper](https://github.com/openai/whisper) | no |
| `media-upscaler` | Raise resolution only on the takes you keep. | [Upscayl](https://github.com/upscayl/upscayl), [FreeField](https://github.com/neuregex/freefield) | no |
| `image-editor` | Exact fixes that prompting can't do reliably. PhotoCraft can also run by command, without a person. | [PhotoCraft](https://github.com/storytold/photocraft), [Krita AI Diffusion](https://github.com/Acly/krita-ai-diffusion), [InvokeAI](https://github.com/invoke-ai/InvokeAI) | no |
| `video-editor` | Assemble clips, voice, music and subtitles. In OpenFilm a coding agent and a person edit the same project. | [OpenCut](https://github.com/OpenCut-app/OpenCut), [OpenMontage](https://github.com/openmontageinc/openmontage), [OpenFilm](https://github.com/openfilm/openfilm) | yes |
| `local-llm-runtime` | Write scripts and expand prompts without a cloud API. | [Ollama](https://github.com/ollama/ollama), [llama.cpp](https://github.com/ggml-org/llama.cpp) | no |
| `media-library` | Browse and search what you've made. | [Immich](https://github.com/immich-app/immich) | no |
| `model-finetuning` | Train LoRAs so characters, products and styles stay consistent. | [AI Toolkit](https://github.com/ostris/ai-toolkit) | no |

### License limits

- [FreeField](https://github.com/neuregex/freefield) — commercial: model weights carry their own licenses, some non-commercial
- [FreeField](https://github.com/neuregex/freefield) — internal: model weights carry their own licenses, some non-commercial
- [VoiceStudio](https://github.com/debpalash/voicestudio) — commercial: default OmniVoice weights are non-commercial
- [VoiceStudio](https://github.com/debpalash/voicestudio) — internal: default OmniVoice weights are non-commercial

## Flow

```mermaid
flowchart TD
    s1["Plan shots"]
    s2["Generate stills"]
    s3["Pick and fix stills"]
    s4["Make clips"]
    s5["Make voice and music"]
    s6["Upscale and subtitle"]
    s7["Assemble"]
    s8["Review and archive"]
    s1 --> s2
    s1 --> s4
    s1 --> s5
    s2 --> s3
    s3 --> s4
    s4 --> s6
    s5 --> s6
    s5 --> s7
    s6 --> s7
    s7 --> s8
```

## Steps

1. **Plan shots** · human · `local-llm-runtime`
   Turn the brief into a shot list and script, using a local LLM for drafts. Pick models whose licenses allow the intended use. Unload the LLM before generating, so the GPU is free.
   _creative brief, style guide → shot list, script_

2. **Generate stills** · tool · `media-engine`, `image-generation`
   Generate several cheap, low-resolution options per shot, keeping the seed and workflow of each.
   _shot list, style guide → image options_

3. **Pick and fix stills** · human · `image-editor`
   Choose one still per shot and repair it by hand or by inpainting. Fixing here is much cheaper than after animation.
   _image options → approved stills_

4. **Make clips** · tool · `media-engine`, `video-generation`
   Animate approved stills into short clips. Use a character-swap app for footage you already have, and code rendering for titles and diagrams.
   _approved stills, shot list → raw clips_

5. **Make voice and music** · tool · `voice-generation`, `music-generation`
   Narrate the script and generate music. Run after video, not alongside it, so models don't compete for VRAM.
   _script, style guide → narration, music_

6. **Upscale and subtitle** · tool · `media-upscaler`, `speech-to-text`
   Upscale only the clips being used, and transcribe the narration into timed subtitles.
   _raw clips, narration → enhanced clips, subtitles_

7. **Assemble** · human · `video-editor`
   Cut clips, narration, music and subtitles into the final piece.
   _enhanced clips, narration, music, subtitles → draft edit_

8. **Review and archive** · human · `media-library`
   Check for visual errors, consent for any real face or voice, model license and disclosure rules. Archive the result with its workflow, seed and model names.
   _draft edit → finished media, saved recipes_

## Variants

- **Images only:** Keep the engine, image, editor and upscaler roles. Works on much smaller GPUs.
- **Faceless shorts:** Use MoneyPrinterTurbo with stock footage and local narration instead of generated clips.
- **Client-safe models:** Prefer weights listed as Apache-2.0 on Hugging Face (Z-Image Turbo, Qwen Image Edit 2509, Wan 2.2 5B, SeedVR2 3B, Kokoro, Qwen3-TTS), run through ComfyUI or Voicebox.
- **Rented GPU for heavy apps:** Run Freefield's few apps that exceed 24 GB on a rented GPU and keep everything else local.
- **Docker on Windows:** Run the server-style tools as containers through Docker Desktop and WSL2, one GPU tool at a time, and keep hands-on editors as desktop apps.
- **3D assets:** Feed approved stills to Pixal3D, or to TRELLIS.2 when the back looks wrong, instead of animating them. Use TripoSplat for turntable videos. All three run inside ComfyUI and used at most 15.5 GB of VRAM on an RTX 4090.
- **Blender scenes with an agent:** Use Blender Skills to build or finish a 3D scene, then render it as a clip. Let the agent work on copies of your files, and check the render yourself.
- **Agent-assisted editing:** Use OpenFilm for the assemble step. A person still makes the last cut. Export the timeline too, so you can finish it in another editor.

## Wrapper

**Fit:** none

ComfyUI already exposes an API that Freefield and Openjutsu both build on, and Voicebox has its own REST API and MCP server. Another layer would add upkeep without new ability.

## Risks

- An open-source app does not mean open model weights; LTX-2.x, FLUX 3 Klein, Krea 2 and MiniMax H3 each use their own license, so check per model
- OmniVoice, VoiceStudio's default voice model, is non-commercial; switch engines before business or client work
- Cloned voices and swapped faces need the person's consent
- ComfyUI custom nodes run arbitrary code; install few, from known authors, and keep the API off the public internet
- Running two GPU apps at once can exhaust VRAM; large video models also need plenty of system RAM
- ACE-Step is the preferred music option for client work (its repo is MIT), but confirm the license of the weights you download
- Blender Skills and OpenFilm need a coding agent. With a hosted one, your prompts, scripts and preview frames can leave your computer, so check this before client work
- A coding agent runs commands with your permissions. Give it one project folder with copies, never your only originals or your home folder
- OpenFilm run with npx keeps its service keys as plain text. The desktop app protects them better, though on Windows other programs you run can still read them
- OpenFilm can add workbenches and skills made by strangers, and these can run code on your computer. Install only ones you have read

## Related

- [content-research-to-publish](./content-research-to-publish.md)
- [game-asset-production](./game-asset-production.md)

## Notes

Freefield, Openjutsu and Krita AI Diffusion use ComfyUI, so they add convenience, not independence. Real fallbacks are InvokeAI for images, LocalAI for the engine, and the voice, music and code-rendered video tools. LoRA training and 3D are optional and happen outside the main flow. VibeVoice was left out because its authors advise against commercial or real-world use. Blender Skills and OpenFilm were added on 2026-12-29 from their own documentation and have not been run. Other facts checked 2026-12-27. The local-stacks repo runs Freefield with ComfyUI, llama.cpp, AI Toolkit and Voicebox; the 3D models and LuxTTS were tested there on 2026-12-27. The whole flow has not been run from start to finish.


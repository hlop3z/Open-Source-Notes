# Local media studio stack

The Docker side of the [local-media-studio blueprint](../../dist/blueprints/local-media-studio.md).
Checked with `docker compose config` on 2026-12-27; the services have not been run yet.

## Before you start

- Docker Desktop with WSL2, and an NVIDIA GPU. Freefield needs a CUDA 13 driver (580 or newer).
- Copy `.env.example` to `.env` and replace both `change-me` values with long random text.
- Check free VRAM with `nvidia-smi`. Stop other GPU programs first.
- Images and models are large. Keep Docker's disk on an SSD with plenty of space.

## Use

Run from this folder. Nothing starts unless you name it.

```sh
docker compose up -d freefield      # start one tool (the first run downloads it)
docker compose logs -f freefield    # watch it; Freefield's log shows its link and passcode
docker compose stop freefield       # stop it and free the GPU before starting another
```

| Service | For | Open |
| --- | --- | --- |
| `freefield` | Images, video, effects, music (ComfyUI inside) | link in its log, port 3000 |
| `ace-step` | Music | http://localhost:7860 |
| `invokeai` | Images without ComfyUI | http://localhost:9090 |
| `ai-toolkit` | LoRA training; put images in `datasets/` | http://localhost:8675 |
| `voicestudio` | Voice cloning and dubbing | http://localhost:3900 |
| `moneyprinter` | Short videos from a topic | http://localhost:8501 |
| `localai` | One API for many models | http://localhost:8080 |

Ports are open to this computer only. Start with `freefield`, then `ace-step`.

## Good to know

- **Run one GPU tool at a time.** They share the same VRAM. `moneyprinter` doesn't reserve the GPU.
- **Models live in Docker volumes.** `docker compose down` keeps them; `down -v` deletes them all.
- **Models can be downloaded twice.** Only `ace-step` and `ai-toolkit` share a Hugging Face cache.
- **Out of memory while loading a model?** Docker gets half of your RAM by default. Raise it with
  `memory=` under `[wsl2]` in `%UserProfile%\.wslconfig`, then run `wsl --shutdown`. That stops every
  running container and WSL session.
- **MoneyPrinterTurbo settings** last until its container is recreated or removed, such as by `down` or an image update.
- **VoiceStudio's default voice model is non-commercial.** Pick another engine for business or client work.
- Images use moving tags such as `latest`. Pin a version once a setup works for you.

## Not included

- **Immich:** use its [official compose file](https://github.com/immich-app/immich); it needs its own database.
- **TRELLIS.2 (3D):** no official image. [Pull request 180](https://github.com/microsoft/TRELLIS.2/pull/180)
  adds one and reports checks on an RTX 4090, but it isn't merged. Review it before building.
- **Krita, OpenCut, PhotoCraft, Upscayl and Voicebox:** install these as normal desktop apps.

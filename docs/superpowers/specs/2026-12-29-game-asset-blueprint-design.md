# Game asset production blueprint: design

Date: 2026-12-29. Status: approved.

## Intent

A reusable blueprint that turns a game idea into a complete, consistent set of
visual and sound assets, ready to import into a game engine. It defines each
component and how the components fit together.

## Goals

- Cover characters, world, items, effects and interface, with sound as an optional branch.
- Keep style, scale and camera angle consistent across every asset.
- Catch mismatches in a small test scene before making assets in bulk.
- Record the source, model and license of every asset.

## Not included

- Game code, rules, level design, story writing or engine setup.
- A plan for one particular game or company.
- Building a custom bot or model service, or rounds of prompt tuning.

## Approaches

| Approach | Trade-off |
|---|---|
| **2D first, 3D as a helper (picked)** | Suits the widest range of small games. Keeping characters consistent between frames is the weak spot, so characters with many angles or movements go through 3D. |
| 3D first | Consistent angles, but every moving model needs cleanup and a skeleton. |
| Separate 2D and 3D blueprints | More depth, but the style guide, asset list and reviews are duplicated. |

3D to 2D is the more reliable direction: a finished model can be rendered from
any angle. 2D to 3D has to guess the unseen sides.

## The blueprint

File: `data/blueprints/game-asset-production.yaml`. Title: Game asset production.
Domain: `content`. Uses: commercial, internal, personal. Status: `draft`.

Parameters: art style, camera view, target engine and formats, asset scope,
hardware, intended use.

### Flow

| # | Step | Done by | Result |
|---|---|---|---|
| 1 | Set the style | Human | Style guide: colors, line, shading, camera, scale. Sound guide if sound is wanted |
| 2 | List the assets | Human | Asset list: size, animations, priority, file name, and 2D or 3D route |
| 3 | Make a test scene | Tool | One character, one background and a few items together |
| 4 | Approve the look | Human | Approved scene and reference pictures. Go back to step 1 if it fails |
| 5 | Make the world | Tool | Ground tiles, background layers, buildings, props |
| 6 | Make items, interface and effect art | Tool | Pickups, icons, frames, portraits, hits, magic, weather |
| 7 | Make character pictures | Tool | One picture per character, checked against the references |
| 8 | Approve characters | Human | Approved character pictures |
| 9a | Animate in 2D | Tool | Frames for characters with few movements |
| 9b | Animate through 3D | Human, with tools | Picture, model, cleanup, skeleton, animation, rendered frames |
| 10 | Clean up | Human | Clear backgrounds, matching sizes and anchor points, tiles without seams |
| 11 | Make sound (optional) | Tool | Music, effects timed to finished animations, voices |
| 12 | Check together | Human | Everything seen in one scene at real game size; list of fixes |
| 13 | Export and record | Tool | Engine-ready files, plus source, model and license for each |

Steps 5, 6 and 7 can run in any order after step 4. On one graphics card, run
the heavy jobs one at a time.

### Roles

| Role | Candidates | Required |
|---|---|---|
| `media-engine` | ComfyUI | Yes |
| `image-generation` | FreeField, InvokeAI, ComfyUI | Yes |
| `image-editor` | Krita AI Diffusion, InvokeAI, PhotoCraft | Yes |
| `game-art-editor` (new) | None: gap | Yes |
| `agent-skills` | Agent Sprite Forge, Blender Skills | No |
| `model-finetuning` | AI Toolkit | No |
| `3d-generation` | Pixal3D, TRELLIS.2 | No |
| `3d-editor` (new) | Blender | No, but needed for route 9b |
| `music-generation` | ACE-Step 1.5 | No |
| `sound-effects` (new) | Earshot | No |
| `voice-generation` | Voicebox, LuxTTS, Chatterbox | No |

New roles, because nothing existing fits:

- `game-art-editor`: edits sprites, animation frames and tile maps, and exports them for game engines.
- `3d-editor`: models, rigs, animates and renders 3D scenes by hand or script.
- `sound-effects`: creates short sounds such as hits, steps and interface clicks.

### Variants

- **Pixel art:** fix the character height and color count first. Shrinking a
  normal AI picture blurs its edges and loses small details.
- **Full 3D game:** keep the models and animations, and skip rendering to 2D.
- **No sound:** skip the sound guide and step 11.
- **Small set:** make only the test scene and the first-priority assets.

### Wrapper

`none`. The asset list coordinates the work, and most steps need a person's eye.

### Risks to state

- Model weights have their own licenses, separate from the app's.
- Pixal3D's page is flagged as not for the EU. It and TRELLIS.2 in ComfyUI also
  use DINOv3, which has its own license.
- Naming a living artist or an existing game as the style can copy protected
  work. Stores may also require disclosure of AI-made content.
- Cloned voices need the person's consent.
- Agent Sprite Forge needs Codex, Grok or Antigravity to draw, so prompts and
  pictures leave the computer.
- ComfyUI add-ons run code on your computer.

### What has been tested

Making 3D models from pictures was tested on 2026-12-27 on an RTX 4090. Rigging
them, rendering them back to 2D and the complete flow are untested, and the
blueprint will say so.

## Other changes

- Add the three roles to `data/capabilities.yaml`.
- Tag Blender and Earshot with their new roles.
- Link to and from the local media studio blueprint.
- Name the gaps in the notes: sprite editor, tile map editor, background remover.
- Run `uv run scripts/build.py` with no warnings, then the tests.

## Left to the builder

Exact wording, step ids and input/output names, as long as the steps connect.

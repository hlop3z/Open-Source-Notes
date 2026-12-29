# Game asset production

**Domain:** content · **Uses:** commercial, internal, personal · **Status:** draft

Turn a game idea into a complete, consistent set of characters, worlds, items, effects, interface art and optional sound, ready to import into a game engine. A small test scene is approved before anything is made in bulk.

## When to use

Solo makers and small teams who need original art for a small or medium game and have an NVIDIA GPU. It covers content only, not game code, rules, level design or story. Not for one or two pictures, where the asset list and test scene cost more than they save.

## Parameters

- `art_style`: Look of the game, such as painted, cartoon or pixel art. Describe it in your own words, not by naming an artist or another game.
- `camera_view`: Side, top-down, angled or free 3D. This decides how many directions each character needs.
- `target_engine`: Engine, file formats, tile size and screen size the files must fit.
- `asset_scope`: How many characters, places and items the first playable version really needs.
- `sound_scope`: None, or any of music, effects and voices.
- `hardware`: GPU VRAM and free disk space. These decide which models fit.
- `intended_use`: Personal, internal or commercial. This decides which model weights are allowed.

## Inputs and outputs

- **In:** game idea
- **Out:** game-ready asset pack, asset records

## Roles

| Role | Why | Candidates | Required |
| --- | --- | --- | --- |
| `media-engine` | Runs the open image, 3D and audio models behind one local API. | [ComfyUI](https://github.com/Comfy-Org/ComfyUI) | yes |
| `image-generation` | Makes the pictures for characters, world, items, effects and interface. | [FreeField](https://github.com/neuregex/freefield), [InvokeAI](https://github.com/invoke-ai/InvokeAI), [ComfyUI](https://github.com/Comfy-Org/ComfyUI) | yes |
| `image-editor` | Repairs hands, faces, edges and backgrounds that prompting can't fix reliably. | [Krita AI Diffusion](https://github.com/Acly/krita-ai-diffusion), [InvokeAI](https://github.com/invoke-ai/InvokeAI), [PhotoCraft](https://github.com/storytold/photocraft) | yes |
| `background-removal` | Cuts characters, props and items out in bulk. BiRefNet runs inside ComfyUI; rembg does whole folders from the command line, but its default model is non-commercial. | [BiRefNet](https://github.com/ZhengPeng7/BiRefNet), [rembg](https://github.com/danielgatis/rembg) | yes |
| `game-art-editor` | Lines up animation frames, builds tile sets and maps, and exports them. Choose one sprite editor (Pixelorama or LibreSprite) and, for tile maps, one map editor (Tiled or LDtk). | [Pixelorama](https://github.com/Orama-Interactive/Pixelorama), [LibreSprite](https://github.com/LibreSprite/LibreSprite), [Tiled](https://github.com/mapeditor/tiled), [LDtk](https://github.com/deepnight/ldtk) | yes |
| `agent-skills` | Optional. Sprite Forge guides an agent through sprites, animations and maps; Blender Skills does the same for 3D scenes. | [Agent Sprite Forge](https://github.com/0x0funky/agent-sprite-forge), [Blender Skills](https://github.com/EL4CTEO/blender-skills) | no |
| `model-finetuning` | Optional. Trains a small add-on model (LoRA) on approved art when references alone don't hold the style or a character. | [AI Toolkit](https://github.com/ostris/ai-toolkit) | no |
| `3d-generation` | Turns an approved picture into a 3D model, for the 3D animation route or a full 3D game. | [Pixal3D](https://github.com/TencentARC/Pixal3D), [TRELLIS.2](https://github.com/microsoft/TRELLIS.2) | no |
| `3d-editor` | Cleans up, rigs, animates and renders models. Needed whenever the 3D route is used. | [Blender](https://github.com/blender/blender) | no |
| `music-generation` | Themes and background loops. | [ACE-Step 1.5](https://github.com/ACE-Music/ACE-Step-1.5) | no |
| `sound-effects` | Hits, steps, pickups and interface sounds. | [Earshot](https://github.com/Leonxlnx/earshot) | no |
| `voice-generation` | Character lines and short shouts. | [Voicebox](https://github.com/jamiepine/voicebox), [LuxTTS](https://github.com/ysharma3501/LuxTTS), [Chatterbox](https://github.com/resemble-ai/chatterbox) | no |

### License limits

- [FreeField](https://github.com/neuregex/freefield) — commercial: model weights carry their own licenses, some non-commercial
- [FreeField](https://github.com/neuregex/freefield) — internal: model weights carry their own licenses, some non-commercial
- [rembg](https://github.com/danielgatis/rembg) — commercial: default model is non-commercial; choose another
- [rembg](https://github.com/danielgatis/rembg) — internal: default model is non-commercial; choose another

## Flow

```mermaid
flowchart TD
    s1["Set the style"]
    s2["List the assets"]
    s3["Make a test scene"]
    s4["Approve the look"]
    s5["Make the world"]
    s6["Make items, interface and effects"]
    s7["Make character pictures"]
    s8["Approve characters"]
    s9["Animate in 2D"]
    s10["Animate through 3D"]
    s11["Clean up"]
    s12["Make sound"]
    s13["Check everything together"]
    s14["Export and record"]
    s1 --> s2
    s1 --> s3
    s1 --> s4
    s1 --> s12
    s2 --> s3
    s2 --> s5
    s2 --> s6
    s2 --> s7
    s2 --> s9
    s2 --> s10
    s2 --> s12
    s2 --> s13
    s2 --> s14
    s3 --> s4
    s4 --> s5
    s4 --> s6
    s4 --> s7
    s4 --> s8
    s4 --> s13
    s5 --> s11
    s6 --> s11
    s7 --> s8
    s8 --> s9
    s8 --> s10
    s9 --> s11
    s10 --> s11
    s10 --> s14
    s11 --> s12
    s11 --> s13
    s12 --> s13
    s13 --> s14
```

## Steps

1. **Set the style** · human
   Write one page that fixes the colors, line, shading, light direction, camera angle and the size of everything next to a character. If sound is wanted, add a sound guide with mood, instruments and loudness. Choose models whose licenses allow the intended use.
   _game idea → style guide, sound guide_

2. **List the assets** · human
   List every asset with its file name, size, animations, directions, sounds and priority. Mark each character as 2D when it has few movements, or 3D when it needs many angles or animations. Give each object its own colors, or the style's colors can leak into it. Cut anything the first playable version doesn't need.
   _game idea, style guide → asset list_

3. **Make a test scene** · tool · `media-engine`, `image-generation`
   Make one character, one background and three items from the list, then place them together at real game size. Keep the prompt, seed, model and workflow of each.
   _style guide, asset list → test scene_

4. **Approve the look** · human · `image-editor`, `model-finetuning`
   Check that the pieces look like one game, that the character stands out from the background, and that sizes and camera angles match. If not, change the style guide and make the scene again. Keep the approved pieces as references for everything that follows. Consider training a LoRA only if references don't hold the style.
   _test scene, style guide → approved references_

5. **Make the world** · tool · `media-engine`, `image-generation`, `agent-skills`
   Make ground tiles, background layers, buildings and props as separate pieces. One finished background picture is flat and can't scroll with depth. Keep the ground empty and props on their own, so they can be reused and moved.
   _approved references, asset list → world art_

6. **Make items, interface and effects** · tool · `media-engine`, `image-generation`, `agent-skills`
   Make pickups, weapons, icons, buttons, frames, title art, hits, magic and weather. Make related items in groups so they match. Leave text out of the pictures and let the engine draw it, so it stays sharp and can be translated.
   _approved references, asset list → item art, interface art, effect art_

7. **Make character pictures** · tool · `media-engine`, `image-generation`
   Make a few options per character in a plain standing pose, whole body visible, on a flat background. Make portraits from the chosen picture, not from a new prompt.
   _approved references, asset list → character options_

8. **Approve characters** · human · `image-editor`
   Choose one picture per character and repair it before any animation. Look for gaps in the outline, above all where pale parts meet the background. Compare all characters side by side for size, style and outlines that are easy to tell apart.
   _character options, approved references → approved characters_

9. **Animate in 2D** · tool · `media-engine`, `image-generation`, `agent-skills`
   For characters marked 2D, make the key poses of each movement from the approved picture, then the frames between them. Redo single bad frames, not the whole movement.
   _approved characters, asset list → character frames_

10. **Animate through 3D** · human · `media-engine`, `3d-generation`, `3d-editor`, `agent-skills`
   For characters marked 3D, turn the approved picture into a model. Fix its shape and back, correct its colors against the approved picture, give it a skeleton and animate it. Render each movement from every needed direction with the same camera and light. Skeletons and movement are untested by us.
   _approved characters, asset list → character frames, 3D models_

11. **Clean up** · human · `background-removal`, `image-editor`, `game-art-editor`
   Remove backgrounds in bulk, then check thin parts, glows and see-through areas by eye and repair them by hand. Glass comes out solid, so paint its transparency in. Match sizes, and give every frame of a character the same anchor point at the feet so it doesn't slide. Check that ground tiles repeat without visible seams.
   _world art, item art, interface art, effect art, character frames → clean assets_

12. **Make sound** · tool · `music-generation`, `sound-effects`, `voice-generation`
   Optional. Make music loops, voices and effects from the sound guide. Match each effect to the finished animation, so a hit sounds on the frame where it lands. Make a few versions of sounds that repeat often.
   _sound guide, asset list, clean assets → sound files_

13. **Check everything together** · human · `image-editor`, `game-art-editor`
   Place the assets in one scene at real game size, play the animations and, if used, the sounds. Compare with the asset list for missing pieces and with the references for style. Fix problems, or send the asset back to the step that made it.
   _clean assets, sound files, asset list, approved references → approved assets_

14. **Export and record** · tool · `game-art-editor`, `3d-editor`
   Export in the engine's formats with the names from the asset list. Record the model, its license, the prompt, seed and edits for each asset. Open the files in the engine once to confirm size, timing and transparency.
   _approved assets, asset list, 3D models → game-ready asset pack, asset records_

## Variants

- **Pixel art:** Fix the character height in pixels and the number of colors in the style guide. Redraw on that pixel grid instead of only shrinking a normal picture, which blurs edges and loses small details such as eyes.
- **Full 3D game:** Keep the 3D models with their skeletons and animations, and skip rendering to 2D frames. Make props through 3D too. Interface, icons and backdrops stay 2D.
- **No sound:** Leave out the sound guide, the sound step and the three sound roles.
- **Small set:** Make only the test scene and first-priority assets. Enough for a prototype.
- **2D only:** Mark every character 2D and leave out both 3D roles. Keep the number of directions and movements small.

## Wrapper

**Fit:** none

The asset list already coordinates the work, and most steps need a person's eye. ComfyUI has an API for anyone who wants to run the list in batches.

## Risks

- An open-source app does not mean open model weights; check the license of each model against the intended use
- Pixal3D's Hugging Face page is flagged as not for the EU, and both 3D models also use DINOv3, which has its own license
- Copying a living artist's or another game's look can bring legal trouble; describe the style in your own words and check results for familiar characters or logos
- Purely AI-made art may not get copyright protection in some countries, and some game stores ask you to disclose it; check before selling
- Cloned voices need the person's consent
- Agent Sprite Forge needs Codex, Grok or Antigravity to draw, so prompts and pictures leave your computer and the provider's terms apply
- Agents run commands with your permissions; give them one project folder with copies, never your only originals
- ComfyUI custom nodes run code on your computer; install few, from known authors
- Running two GPU apps at once can run out of VRAM; make the art in turns

## Related

- [local-media-studio](./local-media-studio.md)

## Notes

2D comes first because it suits the widest range of small games. 3D helps where 2D is weakest: a finished model can be rendered from any angle, while keeping a character the same across many separate pictures is hard. World, items and characters can be made in any order after the look is approved. Pixelorama and Tiled are the first choices for sprites and maps; LDtk's last release is from January 2024. Both sprite editors are made for pixel art, so painted frames are better repaired in the image editor. Pixel art may need its background removed by color instead. The Small set variant was tried once on 2026-12-29 with Z-Image Turbo and BiRefNet in ComfyUI on an RTX 4090: one character, four items and a background, two takes each, in 76 seconds. One shared style description kept the pieces matching, and the cut-outs were clean. The faults found are now checks in the steps. Keeping a character the same in new poses, 2D animation, sound and engine export were not tried. The four game art editors were reviewed from their documentation on 2026-12-29 and have not been run. Making 3D models from pictures was tested on 2026-12-27 on an RTX 4090 with two pictures. The local-stacks repo also cuts out products, corrects model colors and renders still models with Blender. Rigging, rendering animations to frames and the whole flow have not been run. The advice on pixel art comes from Agent Sprite Forge's documentation, read 2026-12-29.


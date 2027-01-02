---
name: realistic-b-roll
description: Create short realistic AI video cutaways that blend with live footage using Nano Banana Pro, Gemini Omni 1.2 Flash, and local color matching. Use for cooking inserts, atmospheric shots, or other B-roll via fal by default. Also supports grading an existing generated clip to its starting still offline.
---

# Realistic B-roll

Make a single continuous cutaway per output folder. Resolve scripts relative to this file. Store outputs in the user's project or chosen working folder, outside the installed skill. Requires Python 3.10+, FFmpeg with libx264 and ffprobe.

## Match the surrounding footage

- Use the requested subject, action and length. For a simple cutaway default to 5 seconds at 720p. Match the surrounding orientation (16:9 or 9:16). If the source is another shape, agree on framing before spending.
- When supplied footage, inspect the neighboring edit locally. For example, extract a clean still with `ffmpeg -n -ss 12 -i input.mp4 -frames:v 1 context.png` at the actual cut point. Look for lens height, light direction, warmth, grain, depth of field and camera movement. Describe these in the scene prompt. Keep the source local. If the user wants an image reference sent to Nano Banana Pro, use an approved, provider-readable HTTPS image with `--reference`. Never upload the whole video.
- Write one still prompt with the subject's existing physical state, composition, real textures and lighting. Write a separate motion prompt with a single action, stable object identities, restrained camera motion and natural timing. For steam, specify thin irregular wisps that diffuse above the hot surface. Keep the rim rigid. Request natural location sound that matches the action unless the user wants silence. Avoid unnecessary hands, cuts, text, soundtracks and dialogue.
- For an existing matched pair, skip generation and run `python3 scripts/grade.py first-frame.png generated.mp4 finished.mp4` on local SDR media. Both scripts keep the first audio track when available. Pass `--mute` for a silent export.

## Generate

Default to fal (FAL_KEY) for both generation steps. Use Kie (KIE_API_KEY) or PoYo (POYO_API_KEY) only on request. Keep both steps on the same provider unless the user explicitly requests a split. If a key is missing, explain how to set it. Never put keys in prompts, commands or files. Do not print environment values.

```sh
python3 scripts/broll.py --provider fal --out shots/broth \
  --scene "Close three-quarter shot of a worn steel saucepan of golden broth, parsley, one wisp of steam, soft side light from a kitchen window, dark tile background, documentary detail." \
  --motion "Locked camera. Tiny bubbles break the surface. Thin threads of steam curl upward and disperse. Keep framing, pan, focus and light fixed. Soft bubbling and quiet room tone. No cuts, music or speech." \
  --aspect 16:9 --seconds 4 --resolution 720p
```

1. Run the plan first. Options include 3–15 whole seconds, 360p/720p/1080p and an optional separate `--video-provider`. Explain which providers will receive the prompts, optional reference, and generated first frame. Check current costs for both stages. Only use `--execute` within authorized spending and data sharing.
2. Prefer `--execute --still-only` to inspect frame.png for composition, geometry, anatomy and lighting before animation. Remove only `--still-only` to continue the same job. Running with `--execute` alone runs both stages. The skill sends the generated URL as Omni's first frame. Don't edit the local PNG expecting it to change that input.
3. On interruption rerun with identical settings and folder. Checkpoints contain private media URLs. Keep them out of source control. If a submission is uncertain or a job failed, check the provider dashboard. Never resubmit, switch providers or spend on variants silently. Changing motion before video submission reuses the still. After submission, preserve that job's settings.
4. Check final.mp4 at the beginning, middle and end for flicker, morphing, impossible motion or a sudden cut. Compare it with frame.png and the neighboring real footage. The grade matches the still, so a poorly matched still will carry through. Flag obvious artifacts and recommend a usable trim when possible.
5. Check for unwanted sounds and report missing audio if requested. Deliver the final clip and identify it as AI-generated. Preserve frame.png and raw.mp4 for review. If appropriate suggest a factual disclosure such as “The steam cutaway was AI-generated.” Do not publish anything without permission.

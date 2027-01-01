# Realistic B-roll

Make a short cutaway for a video you're editing. Describe a shot or let your agent look at a nearby frame from your footage. It can pick up details like the direction of the light, the height of the camera, and the texture of the background.

## Example

[![Steam rises from a saucepan of simmering broth in window light](../examples/realistic-b-roll/preview.gif)](https://raw.githubusercontent.com/TryCreatorPro/skills/main/examples/realistic-b-roll/demo.mp4)

[Watch the four-second video with sound](https://raw.githubusercontent.com/TryCreatorPro/skills/main/examples/realistic-b-roll/demo.mp4) · [See the starting still](../examples/realistic-b-roll/frame.jpg)

This AI-generated example uses Nano Banana Pro and Gemini Omni 1.2 Flash on PoYo. The skill keeps generated audio by default. For a silent clip, ask your agent to mute it or use `--mute`.

## Install

With Node.js 22.20 or newer, run the Skills CLI and select your agent.

```sh
npx skills add TryCreatorPro/skills --skill realistic-b-roll
```

You'll need Python 3.10 or newer, FFmpeg with libx264, and ffprobe. There are no Python packages to install.

Set one API key in your agent's environment. Keep keys out of chat and version control.

| Provider | Environment variable |
| --- | --- |
| [fal](https://fal.ai/dashboard/keys) | `FAL_KEY` |
| [Kie](https://kie.ai/api-key) | `KIE_API_KEY` |
| [PoYo](https://poyo.ai/dashboard/api-key) | `POYO_API_KEY` |

The provider bills for a 2K still and a video. You can choose a different provider for each stage. They'll receive the respective prompts and image inputs. Your original footage stays local. If you explicitly supply an HTTPS reference image, the image provider will fetch it. No Creator Pro account is required.

## Try it

> Use realistic-b-roll with PoYo. I need a four-second 720p landscape cutaway of golden broth in a worn stainless steel saucepan. Soft window light from the left, dark blue tile behind it. Keep the camera locked. Tiny bubbles break the surface and thin wisps of steam disperse. Show me the still before you animate it.

## How it works

1. Nano Banana Pro sets the composition and lighting in a still image.
2. Gemini Omni 1.2 Flash animates that exact starting frame for 3–15 seconds at 360p, 720p, or 1080p in landscape or portrait.
3. FFmpeg samples the motion at half a second, compares it with the still, and applies a single bounded color and tone adjustment across the clip. This avoids changes in exposure from grading each frame independently.

[Browse all skills](../README.md)

---

Want to make videos without the command line? Try [Creator Pro](https://trycreatorpro.com/).

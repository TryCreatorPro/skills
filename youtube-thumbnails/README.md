# YouTube Thumbnails

Give your agent a video, screenshot or photo. It picks a moment worth clicking, builds a close-up reaction with Nano Banana 2.1 and writes three short hooks. Try all three for the cost of one generated image.

## Example

Imagine testing a game cartridge after 28 years to see if your childhood save survived. We started with [this original 3D render](../examples/youtube-thumbnails/source.jpg). Nano Banana 2.1 added the fictional gamer. The skill set the type locally.

[![A shocked gamer examining a gold cartridge beside the words My old save?!](../examples/youtube-thumbnails/03.jpg)](../examples/youtube-thumbnails/03.jpg)

| Surprise | Nostalgia |
| --- | --- |
| [![It still works?!](../examples/youtube-thumbnails/02.jpg)](../examples/youtube-thumbnails/02.jpg) | [![28 years later](../examples/youtube-thumbnails/01.jpg)](../examples/youtube-thumbnails/01.jpg) |

## Install

With Node.js 22.20 or newer, run this in your project and choose your agent.

```sh
npx skills add TryCreatorPro/skills --skill youtube-thumbnails
```

Ask your agent to install the [Python dependencies](requirements.txt) in a Python 3.10+ virtual environment. Video input needs FFmpeg and ffprobe. For local speech transcription, install `faster-whisper`. The first run downloads a model. You can also supply your transcript.

## Try it

> Make three very clickbaity YouTube thumbnails from gameplay.mp4 with fal. Find my best reaction and the moment that caused it. Give me a huge face, one obvious clue and two to four words that make people need to know what happened. Show me the frames, hooks and cost first.

To try the example, save the [cartridge image](../examples/youtube-thumbnails/source.jpg) as source.jpg.

> Use source.jpg with fal for a video where I check my childhood save after 28 years. Add a fictional adult gamer on the right staring at the cartridge in disbelief. Give me three different hooks using one image.

## Cost and privacy

Set `FAL_KEY` from [fal](https://fal.ai/dashboard/keys) in your agent's environment. One 2K image is billed at the provider's current rate. Changing the headline is free. The generation script sends the chosen stills and scene description. It keeps the video and audio local.

Optional providers are Kie (`KIE_API_KEY`) and PoYo (`POYO_API_KEY`). Name one in your request to switch. Both upload the selected references to their file services.

**No generation budget?** Ask for local-only mode with a wide screenshot that has room for text. You get the same headline treatments on your own image without an image API key.

[Browse all skills](../README.md)

---

Want to make videos without the command line? Try [Creator Pro](https://trycreatorpro.com/).

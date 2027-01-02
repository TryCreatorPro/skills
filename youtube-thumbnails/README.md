# YouTube Thumbnails

Give your agent a video, screenshot or photo. It plans three ways to get the click, picks one, then uses Nano Banana 2.1 to make the image. Try different headlines, price tags and curved arrows on one image without paying for another generation.

## Example

These four fictional creators and scenarios were generated separately with Nano Banana 2.1. The prices and temperature are illustrative. The skill added the text, labels and arrows locally. Select any thumbnail for the full image.

| Technology | Adventure |
| --- | --- |
| [![Can you tell? Tiny camera compared with a cinema camera](../examples/youtube-thumbnails/camera.jpg)](../examples/youtube-thumbnails/camera.jpg) | [![One night in a snowstorm beside a yellow tent](../examples/youtube-thumbnails/ice.jpg)](../examples/youtube-thumbnails/ice.jpg) |
| **Beauty** | **Science** |
| [![Same shade? Comparing two lipsticks](../examples/youtube-thumbnails/beauty.jpg)](../examples/youtube-thumbnails/beauty.jpg) | [![Crack it open. A geode beside a cut amethyst](../examples/youtube-thumbnails/geode.jpg)](../examples/youtube-thumbnails/geode.jpg) |

### One image, three overlay treatments

Can you feed four people dinner for $3? For this fictional cooking challenge, we started with [a single image of soup](../examples/realistic-b-roll/frame.jpg). We used Nano Banana 2.1 to create the cook and reframe her in the center. The skill added each headline, price and arrow locally.

[![A delighted cook looks into the camera with a bowl, a $3 tag and the hook Feeds Four?!](../examples/youtube-thumbnails/dinner/01.jpg)](../examples/youtube-thumbnails/dinner/01.jpg)

| Cost per serving | Bowl vs. pot |
| --- | --- |
| [![Dinner for $3 with a 75¢ each annotation](../examples/youtube-thumbnails/dinner/02.jpg)](../examples/youtube-thumbnails/dinner/02.jpg) | [![75¢ for a bowl and $3 for the pot](../examples/youtube-thumbnails/dinner/03.jpg)](../examples/youtube-thumbnails/dinner/03.jpg) |

## Choose a direction

- **Reaction** centers the host with eyes on the viewer. A hand or prop shows what caused the reaction.
- **Contrast** puts two states side by side, like a small grocery haul and the finished dinner.
- **Clue** zooms in on a surprising detail and leaves viewers wondering how it fits the story.

Ask for a specific direction, a sideways glance or a faceless shot. Share a few past thumbnails to carry your channel's colors and typography into the design. The skill includes previews at 320 and 120 pixels wide so you can judge the hook at a glance.

## Install

With Node.js 22.20 or newer, run this in your project and choose your agent.

```sh
npx skills add TryCreatorPro/skills --skill youtube-thumbnails
```

Ask your agent to install the [Python dependencies](requirements.txt) in a Python 3.10+ virtual environment. Video input needs FFmpeg and ffprobe. For local speech transcription, install `faster-whisper`. The first run downloads a model. You can also supply your transcript.

## Try it

> Use the YouTube Thumbnails skill with fal to make a very clickbaity thumbnail from my video. Find the moment that makes someone want to click. Show me three visual ideas and the cost, then use the strongest one. Center me looking into the camera. Try three overlay treatments with a short hook, a callout or an arrow pointing at the reveal.

To try the example, save the [soup image](../examples/realistic-b-roll/frame.jpg) as soup.jpg.

> Use the YouTube Thumbnails skill with fal and soup.jpg for a fictional one-pot cooking challenge where $3 feeds four. Center a delighted fictional adult cook looking into the lens, with the bowl on the left and the pot on the right. Try three versions using short bottom captions, prices and curved arrows. Make the last one just the two price tags with arrows.

## Cost and privacy

Set `FAL_KEY` from [fal](https://fal.ai/dashboard/keys) in your agent's environment. One 2K image is billed at the provider's current rate. Changing the headline is free. The generation script sends the chosen stills and scene description. It keeps the video and audio local.

Optional providers are Kie (`KIE_API_KEY`) and PoYo (`POYO_API_KEY`). Name one in your request to switch. Both upload the selected references to their file services.

**No generation budget?** Ask for local-only mode with a wide screenshot with a centered subject. You get the same headline treatments on your own image without an image API key.

[Browse all skills](../README.md)

---

Want to make videos without the command line? Try [Creator Pro](https://trycreatorpro.com/).

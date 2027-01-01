# Video to GIF

Turn a short video into a silent, looping GIF. Everything runs locally with Python 3 and [FFmpeg](https://ffmpeg.org/download.html). No account or API key required.

## Example

[![A looping wave of blue and violet lines behind the words MP4 to GIF](../../examples/video-to-gif/preview.gif)](../../examples/video-to-gif/source.mp4)

[Open the original three-second video](../../examples/video-to-gif/source.mp4) · [View the GIF](../../examples/video-to-gif/preview.gif)

## Install

With Node.js 22.20 or newer, run this in your project and select your agent.

```sh
npx skills add TryCreatorPro/skills --skill video-to-gif
```

## Try it

Save the example video as `source.mp4` in your project, then try this prompt.

> Use video-to-gif to turn source.mp4 into a looping preview.gif for my README. Keep all three seconds and use 640 pixels wide at 15 frames per second.

For a longer recording, specify the part you want.

> Turn seconds 8 through 12 of walkthrough.mp4 into a GIF under 2 MB. Keep the button labels readable.

[Browse all skills](../../README.md)

---

Want to make videos without the command line? Try [Creator Pro](https://trycreatorpro.com/).

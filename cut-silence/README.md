# Cut Silence

Tighten pauses in a talking video without speeding up your voice. Preview each cut, keep the pauses that matter, and export a new MP4. Everything runs locally for free.

## Example

[![A creator talking about an iced coffee tumbler after trimming the pause between sentences](../examples/cut-silence/preview.gif)](https://raw.githubusercontent.com/TryCreatorPro/skills/main/examples/cut-silence/demo.mp4)

[Before · 12.96 seconds](https://raw.githubusercontent.com/TryCreatorPro/skills/main/examples/animated-captions/demo.mp4) · [After · 12.13 seconds](https://raw.githubusercontent.com/TryCreatorPro/skills/main/examples/cut-silence/demo.mp4)

Listen after “desk” and “bottom.” The snappy preset shortened both pauses and trimmed the quiet tail, saving 0.83 seconds. The original speech plays at the same speed.

## Install

Run this in your project folder with Node.js 22.20 or newer and select your agent.

```sh
npx skills add TryCreatorPro/skills --skill cut-silence
```

You need Python 3.10+ and FFmpeg with ffprobe. Your agent can check those for you. No API keys, uploads or transcription required.

## Try it

Put your video in the project folder and give Codex or Claude Code this prompt. Replace the filename with yours.

> Use the Cut Silence skill on tumbler.mp4 with the snappy preset. Show me where you'd cut and how much time I'd save. Then export a new copy.

| Pace | Shortens pauses of at least | Leaves around each internal cut |
| --- | --- | --- |
| Gentle | 0.65 seconds | 0.18 seconds on each side |
| Natural (default) | 0.40 seconds | 0.12 seconds on each side |
| Snappy | 0.28 seconds | 0.08 seconds on each side |

> Use the Cut Silence skill on tumbler.mp4. Keep the pause before the punchline and leave the ending alone. Tighten the other gaps longer than half a second.

The skill saves `trimmed.mp4` and a list of edits in `cuts.json`. It detects quiet audio, so use a version without background music and check any silent product demonstrations before cutting.

## Add captions

> Use the Cut Silence skill on take.mp4 first, then use the Animated Captions skill to highlight each spoken word in amber.

Install [Animated Captions](../animated-captions/) for that second step. Already transcribed the original? Give Cut Silence the matching `words.json` so it can protect those words and update their timestamps for the shorter video.

[Browse all skills](../README.md)

---

Want to make videos without the command line? Try [Creator Pro](https://trycreatorpro.com/).

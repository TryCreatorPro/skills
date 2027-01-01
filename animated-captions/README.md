# Animated Captions

Give your agent a talking video and describe how you want the captions to look. It can transcribe the speech for free on your computer, time captions to the words, and export both a captioned video and an editable SRT.

## Examples

Same recording, four caption styles. The previews zoom in on the captions. Select any preview to watch the full video with sound.

### 1. Short phrases · Default

[![Short white phrases in TikTok Sans with a black outline](../examples/animated-captions/preview.gif)](../examples/animated-captions/demo.mp4)

> Caption tumbler.mp4 in the default Creator Pro style. Keep each phrase on one line in white TikTok Sans with a black outline.

[Watch with sound](../examples/animated-captions/demo.mp4) · Timed with fal using the original script.

### 2. Highlight the spoken word

[![Bold uppercase Anton captions with the current word highlighted in amber](../examples/animated-captions/sports-preview.gif)](../examples/animated-captions/sports.mp4)

> Caption tumbler.mp4 in bold, all-caps Anton. Keep the phrase in place and turn each word amber as I say it. Leave the other words white.

[Watch with sound](../examples/animated-captions/sports.mp4) · Transcribed with Scribe v2 on fal.

### 3. Editorial pop

[![Dark serif phrases popping into view on a rounded light background](../examples/animated-captions/editorial-preview.gif)](../examples/animated-captions/editorial.mp4)

> Give tumbler.mp4 an editorial look. Use dark navy DM Serif Display on a rounded off-white background with no text outline. Have each phrase pop into place.

[Watch with sound](../examples/animated-captions/editorial.mp4) · Transcribed with Scribe v2 on PoYo.

### 4. One word at a time

[![Large Oswald captions appearing one word at a time](../examples/animated-captions/word-preview.gif)](../examples/animated-captions/word.mp4)

> Caption tumbler.mp4 one word at a time. Use large white Oswald at weight 650 with a black outline. Keep each word centered as I speak.

[Watch with sound](../examples/animated-captions/word.mp4) · Transcribed locally with Whisper.

All four styles work with free local transcription. You can also describe your own look, share a reference screenshot, or supply a font file.

## Install

```sh
npx skills add TryCreatorPro/skills --skill animated-captions
```

You'll need Python 3.10+, FFmpeg with ffprobe, and the packages in [requirements.txt](requirements.txt). For free local transcription, install `faster-whisper` too. It downloads a model on first use. Your recording stays on your computer.

Optional paid transcription uses ElevenLabs Scribe v2 through fal or PoYo. These routes send audio to the provider and require your own API key. If you have the exact script, fal can align it to the audio. You can reuse the timing for every style change.

[Browse all skills](../README.md)

---

Want to make videos without the command line? Try [Creator Pro](https://trycreatorpro.com/).

# Animated Captions

Give your agent a talking video and describe how you want the captions to look. It can transcribe the speech for free on your computer, time captions to the words, and export both a captioned video and an editable SRT.

## Example

[![A creator shows an iced coffee tumbler with short outlined captions](../examples/animated-captions/preview.gif)](../examples/animated-captions/demo.mp4)

[Watch the example with sound](../examples/animated-captions/demo.mp4)

This clip uses the default Creator Pro look with TikTok Sans, a dark outline, and short phrases. We used fal to align the original script to the recording.

## Install

```sh
npx skills add TryCreatorPro/skills --skill animated-captions
```

You'll need Python 3.10+, FFmpeg with ffprobe, and the packages in [requirements.txt](requirements.txt). For free local transcription, install `faster-whisper` too. It downloads a model on first use. Your recording stays on your computer.

Optional paid transcription uses ElevenLabs Scribe v2 through fal or PoYo. These routes send audio to the provider and require your own API key. If you have the exact script, fal can align it to the audio. You can reuse the timing for every style change.

## Try it

> Caption tumbler.mp4 in the default style. Use fal to line up my script in script.txt with the speech.

> Caption my video locally. Use bold condensed letters and highlight the word I'm saying in amber. Keep the captions above my hands.

> Give the same clip a softer editorial look. Try a serif font on a rounded cream background.

Choose from eight bundled fonts or supply your own font file. You can also show your agent a screenshot to approximate its style.

[Browse all skills](../README.md)

---

Want to make videos without the command line? Try [Creator Pro](https://trycreatorpro.com/).

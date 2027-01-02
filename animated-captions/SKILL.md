---
name: animated-captions
description: Transcribe speech and burn styled subtitles into an existing video. Use for automatic captions, word-by-word highlights, popping phrases, matching a caption reference, styling a timed transcript, or exporting an SRT.
---

# Animated Captions

Run commands from this skill directory with absolute media paths. Keep results in the user's project. Preserve the original media and spoken wording.

## Prepare

Use Python 3.10+, FFmpeg with libx264 and ffprobe. In a virtual environment install `python -m pip install -r requirements.txt` and, for local transcription, `python -m pip install faster-whisper`. The local CPU model downloads once. Inspect representative frames for faces, hands, existing text and platform controls. Prefer a clean source if subtitles are already baked in. Use SDR video.

Plan first. Without `--execute` the command probes the video and checks the font without sending data or writing output.

```sh
python scripts/captions.py /project/talk.mp4 --out /project/talk-captions
```

## Choose timing

- Default to free local Whisper. Use optional `--language en` for a known language or let the model detect it.
- For existing word times use `--words /project/words.json`. Supply a JSON array like `[{"text":"Hello!","start":0.2,"end":0.8}]` in seconds. Works with silent footage.
- When cloud transcription is requested, default to Scribe v2 with `--provider fal` and FAL_KEY. Use `--provider poyo` with POYO_API_KEY only on request. Optional language codes use the provider format, e.g. `eng`.
- With a verbatim script use `--provider fal --script /project/script.txt` for forced alignment. Omit language. If wording differs, transcribe instead.
- Before cloud use, confirm authorization for charges and uploading extracted audio, plus script text for alignment. Check current pricing for the duration. PoYo stages the audio via its file upload service. Keep credentials in environment variables. Never silently switch providers.

## Interpret the requested look

Choose settings from the meaning of the request. If given a reference, inspect frames and compare letter shapes, width, stroke, capitalization, line length, placement, and how the text changes over time. Match approximately, then check a rendered frame. Use the default style for unspecified details.

| Visual direction | Starting options |
| --- | --- |
| Creator Pro talking video | No style flags. Short phrases, TikTok Sans 580, near-white fill, black outline, centered at 72.4% of frame height |
| Sports, tall and emphatic | `--font anton --uppercase --mode highlight --size .046 --accent '#FFCA55'` |
| One word per beat of speech | `--font oswald --weight 650 --mode word --size .061` |
| Elegant captions with a little movement | `--font dm-serif --mode pop --box '#F5F5F5' --color '#15202B' --outline 0 --size .04` |
| Bookish serif | `--font gelasio --weight 500` |
| Narrow and understated | `--font roboto-condensed --weight 500` |
| Rounded or geometric bold | `--font poppins` or `--font montserrat` |

Use `--font-file /project/font.ttf` for a supplied face or missing glyphs. Only variable fonts accept `--weight`. Use `--outline` for the border independently of letter weight. Set `--size` and `--y` as fractions of frame height measured from the top, `--width` as a fraction of frame width. Outline, box padding and radius are fractions of type size. Quote hex colors. Use `--max-words` and `--max-chars` to shorten phrases. Run `--help` for controls.

## Render and review

```sh
python scripts/captions.py /project/talk.mp4 --out /project/talk-captions --execute
python scripts/captions.py /project/talk.mp4 --out /project/talk-captions --words /project/talk-captions/words.json --name bold --font anton --mode highlight --execute
```

For a transcript review first, add `--transcribe-only` to the first run. Correct names or numbers in words.json before rendering. Reuse the same source and settings to resume, or use the timed JSON explicitly for restyling. Use a fresh folder for another recording. Keep checkpoints private. If a submission is uncertain, verify its status before retrying.

Check the first and last captions, a fast passage, a pause, audio sync, and clipping. Deliver the MP4 with the first audio track and matching SRT. The SRT contains timed text only. Keep words.json for later edits.

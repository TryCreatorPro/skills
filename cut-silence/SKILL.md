---
name: cut-silence
description: Trim dead air, shorten quiet pauses, and tighten pacing in short talking videos, Shorts, Reels and TikToks. Preview timestamped jump cuts locally, preserve selected pauses and optionally retime word timestamps for captions.
---

# Cut Silence

Run the script from this skill directory with absolute paths. Use Python 3.10+, FFmpeg with libx264 and AAC, and ffprobe. Everything runs locally without a model, API or pip packages.

## Choose the source and pace

Use the clean speech edit before adding music or captions where possible. This measures quiet audio on the first audio track. Quiet demonstrations may be intentional. Music, room noise and spoken filler can mask gaps. Inspect the proposed edits before applying them.

| Pace | Minimum gap | Retain on each side |
| --- | --- | --- |
| gentle | 650 ms | 180 ms |
| natural (default) | 400 ms | 120 ms |
| snappy | 280 ms | 80 ms |

Choose natural for unspecified pacing and snappy for rapid Shorts. Honor custom values using `--min-gap` and `--padding` in seconds. Boundaries round inward to frames. Gaps saving less than two frames stay intact.

## Preview and export

```sh
python3 scripts/cut.py /project/take.mp4 --pace snappy
python3 scripts/cut.py /project/take.mp4 --pace snappy --execute --out /project/tight
```

1. Inspect the numbered source intervals and total time saved. For preview-only requests report them and stop. If a cut crosses an action, punchline or requested beat, add `--skip 2 4` with the matching numbers. Use `--keep-edges` to preserve the intro and outro.
2. The default threshold is -36 dB. Try `--threshold-db -45` to protect soft speech. For a noisy room, cautiously try -30 and recheck every cut. Recompute skipped numbers whenever detection settings change. If nothing qualifies, leave the original unchanged.
3. For an edit request, repeat the selected options with `--execute --out` and a new folder. Deliver trimmed.mp4 and cuts.json. Each cut lists source start and end plus output_join in seconds. Check joins for missing syllables and visual jumps. Increase padding or skip individual cuts as needed. No playback speed changes.
4. Use SDR inputs. The export uses the first video and audio tracks, H.264 and AAC, with constant frame rate based on the source average. Additional tracks and subtitle streams are omitted.

## Optional timed words

If the user already has matching word times, pass `--words /project/words.json` on both preview and export. Use a JSON array like `[{"text":"Hello","start":0.24,"end":0.62}]` in source seconds. Flatten faster-whisper segment words into this format if needed. The script skips cuts overlapping those words and exports updated words.json. Use the new timings with the trimmed video when rendering captions. Without existing words, cut first and transcribe the trimmed file afterward.

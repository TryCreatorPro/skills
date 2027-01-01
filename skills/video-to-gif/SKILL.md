---
name: video-to-gif
description: Convert a local video or a selected time range into a silent looping GIF for a README, issue, or social post. Use when the user wants a GIF preview of existing footage.
---

# Video to GIF

Use Python 3 and FFmpeg locally. Resolve the script relative to this SKILL.md and pass absolute paths for the input and output. Keep the original intact.

1. Use the requested time range. If none is specified, look for one complete action with similar first and last frames. For an already looping clip, keep the full cycle.
2. Run the bundled script with times in seconds. Pick a fresh output name. The script refuses to overwrite files.

```sh
python3 scripts/preview.py input.mp4 preview.gif --start 0 --duration 3 --width 640 --fps 15
```

3. Check the resulting dimensions, duration, and file size. Inspect the loop boundary for a jump. If a size limit applies, lower the width or frame rate and check again. Respect any dimensions or timing the user specified.
4. Return the GIF and its size. If requested for a README, link the preview to the original video using relative paths that work from the README's directory.

The script accepts up to 60 seconds per clip. Longer or high-resolution clips can require substantial memory. GIFs have no audio.

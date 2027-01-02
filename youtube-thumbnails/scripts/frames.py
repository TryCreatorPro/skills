"""Sample a local video and make a numbered contact sheet without uploading it."""

import argparse
import math
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps


def sample(video, out, count=12, times=None):
    video = video.resolve(strict=True)
    duration = float(
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_entries",
                "format=duration",
                "-of",
                "csv=p=0",
                str(video),
            ]
        )
    )
    if not math.isfinite(duration) or duration <= 0 or not 1 <= count <= 36:
        raise ValueError("Expected a finite video and 1–36 samples.")
    points = times or [max(0, duration - 0.1) * (i + 0.5) / count for i in range(count)]
    if len(points) > 36 or any(not 0 <= t < duration for t in points):
        raise ValueError("Choose up to 36 timestamps inside the clip.")
    out.mkdir(mode=0o700, parents=True)
    sheet = Image.new("RGB", (960, 212 * math.ceil(len(points) / 3)), "#121522")
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.truetype(
        str(Path(__file__).resolve().parents[1] / "assets/Anton-Regular.ttf"), 18
    )
    for i, t in enumerate(points):
        frame = out / f"frame-{i + 1:02}.jpg"
        subprocess.run(
            [
                "ffmpeg",
                "-nostdin",
                "-loglevel",
                "error",
                "-ss",
                str(t),
                "-i",
                str(video),
                "-map",
                "0:V:0",
                "-frames:v",
                "1",
                "-vf",
                "scale='min(1920,iw)':'min(1920,ih)':force_original_aspect_ratio=decrease",
                "-q:v",
                "2",
                str(frame),
            ],
            check=True,
        )
        if not frame.exists():
            continue
        with Image.open(frame) as im:
            x, y = i % 3 * 320, i // 3 * 212
            sheet.paste(ImageOps.pad(im.convert("RGB"), (318, 180)), (x, y))
            draw.text(
                (x + 8, y + 182), f"{frame.stem}   {t:.2f}s", font=font, fill="#ffcf1a"
            )
    if not any(out.glob("frame-*.jpg")):
        raise ValueError("No frames decoded. Check timestamps or video stream.")
    sheet.save(out / "sheet.jpg", quality=93)
    print(out / "sheet.jpg")


def transcript(video, out):
    try:
        import numpy as np
        from faster_whisper import WhisperModel
    except ImportError as exc:
        raise ValueError("Install faster-whisper for --transcribe.") from exc
    model = WhisperModel("base", device="cpu", compute_type="int8")
    # Decode with the same FFmpeg used for the frames across PyAV versions.
    pcm = subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-nostdin",
            "-i",
            str(video.resolve()),
            "-vn",
            "-ar",
            "16000",
            "-ac",
            "1",
            "-f",
            "f32le",
            "pipe:1",
        ]
    )
    segments, _ = model.transcribe(
        np.frombuffer(pcm, dtype="<f4").copy(), vad_filter=True
    )
    with (out / "speech.txt").open("x", encoding="utf-8") as f:
        for seg in segments:
            print(f"[{seg.start:.2f}–{seg.end:.2f}] {seg.text.strip()}", file=f)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("video", type=Path)
    p.add_argument("--out", type=Path, required=True)
    g = p.add_mutually_exclusive_group()
    g.add_argument("--count", type=int, default=12)
    g.add_argument("--at", type=float, nargs="+", help="Specific seconds to sample")
    p.add_argument(
        "--transcribe", action="store_true", help="Run faster-whisper locally"
    )
    a = p.parse_args()
    try:
        sample(a.video, a.out, a.count, a.at)
        if a.transcribe:
            transcript(a.video, a.out)
    except (OSError, ValueError, subprocess.CalledProcessError) as e:
        p.error(str(e))

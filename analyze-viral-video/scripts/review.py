"""Extract local evidence for a short video review, or total an agent's rubric."""

import argparse
import json
import math
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

WEIGHTS = {"hook": 5, "middle": 5, "payoff": 5, "clarity": 3, "share": 2}


def score(ratings):
    if set(ratings) != set(WEIGHTS) or any(
        type(value) is not int or not 0 <= value <= 5 for value in ratings.values()
    ):
        raise ValueError(
            "Rate each of hook, middle, payoff, clarity and share with an integer from 0 to 5."
        )
    return sum(ratings[k] * weight for k, weight in WEIGHTS.items())


def times(duration):
    step = max(0.5, duration / 60)
    regular = [round(i * step, 4) for i in range(math.ceil(duration / step))]
    points = regular + [
        0.25,
        0.75,
        1.25,
        1.75,
        2.25,
        2.75,
        duration / 2,
        duration - 0.15,
        duration - 0.5,
        duration - 1,
        duration - 2,
    ]
    return sorted({round(t, 4) for t in points if 0 <= t < duration})


def review(video, out, at=None, transcribe=False):
    video = video.resolve(strict=True)
    probe = json.loads(
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_entries",
                "format=duration:stream=codec_type",
                "-of",
                "json",
                str(video),
            ]
        )
    )
    duration = float(probe["format"]["duration"])
    audio = any(s["codec_type"] == "audio" for s in probe["streams"])
    if not math.isfinite(duration) or not 0 < duration <= 180.1:
        raise ValueError("Use a short clip up to 180 seconds.")
    points = at or times(duration)
    if len(points) > 100 or any(not 0 <= t < duration for t in points):
        raise ValueError("Select up to 100 times within the clip.")
    out.mkdir(mode=0o700, parents=True)
    report = {"duration": duration, "audio": audio, "frames": [], "skipped": []}
    for i, t in enumerate(points):
        path = out / f"frame-{i + 1:03}.jpg"
        subprocess.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-nostdin",
                "-ss",
                str(t),
                "-i",
                str(video),
                "-map",
                "0:V:0",
                "-frames:v",
                "1",
                "-vf",
                "scale='min(1280,iw)':'min(1280,ih)':force_original_aspect_ratio=decrease",
                "-q:v",
                "2",
                str(path),
            ],
            check=True,
        )
        if path.is_file():
            report["frames"].append({"file": path.name, "seconds": t})
        else:
            report["skipped"].append(t)
    if not report["frames"]:
        raise ValueError("No frames decoded.")
    with Image.open(out / report["frames"][0]["file"]) as im:
        w, h = (198, 352) if im.height > im.width else (352, 198)
    for start in range(0, len(report["frames"]), 12):
        chunk = report["frames"][start : start + 12]
        sheet = Image.new(
            "RGB", (4 * w, (h + 32) * math.ceil(len(chunk) / 4)), "#121620"
        )
        draw = ImageDraw.Draw(sheet)
        for i, row in enumerate(chunk):
            x, y = (i % 4) * w, (i // 4) * (h + 32)
            with Image.open(out / row["file"]) as im:
                im.thumbnail((w - 3, h), Image.Resampling.LANCZOS)
                sheet.paste(im, (x + (w - im.width) // 2, y + (h - im.height) // 2))
            draw.text(
                (x + 7, y + h + 5),
                f"{row['seconds']:.2f}s",
                fill="#ffcf72",
                font=ImageFont.load_default(size=18),
            )
        sheet.save(out / f"sheet-{start // 12 + 1:02}.jpg", quality=94)
    (out / "timeline.json").write_text(json.dumps(report, indent=2))
    if audio and transcribe:
        transcript(video, out)
    print(f"{duration:.2f}s | {len(report['frames'])} samples | audio={audio} | {out}")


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
    p.add_argument("video", nargs="?", type=Path)
    p.add_argument("--out", type=Path)
    p.add_argument("--at", nargs="+", type=float)
    p.add_argument("--transcribe", action="store_true")
    p.add_argument("--score", metavar=tuple(WEIGHTS), nargs=5, type=int)
    args = p.parse_args()
    try:
        if args.score:
            print(f"{score(dict(zip(WEIGHTS, args.score, strict=True)))}/100")
        elif args.video and args.out:
            review(args.video, args.out, args.at, args.transcribe)
        else:
            p.error("Supply video and --out, or --score.")
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as exc:
        p.error(str(exc))

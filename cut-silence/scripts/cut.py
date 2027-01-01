"""Shorten quiet gaps in SDR speech videos. Preview unless --execute is passed."""

import argparse
import json
import math
import re
import subprocess
import tempfile
from fractions import Fraction
from pathlib import Path

# Minimum detected gap, time retained on each speech edge, in seconds.
PRESETS = {"gentle": (0.65, 0.18), "natural": (0.40, 0.12), "snappy": (0.28, 0.08)}


def probe(path):
    data = json.loads(
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_streams",
                "-show_format",
                "-of",
                "json",
                str(path),
            ]
        )
    )
    video = next(
        (
            s
            for s in data["streams"]
            if s["codec_type"] == "video" and not s["disposition"]["attached_pic"]
        ),
        None,
    )
    audio = next((s for s in data["streams"] if s["codec_type"] == "audio"), None)
    if not video or not audio:
        raise ValueError("A video and an audio track are required.")
    if video.get("color_transfer") in ("smpte2084", "arib-std-b67"):
        raise ValueError("Convert HDR to SDR first.")
    fps = Fraction(
        video["avg_frame_rate"]
        if video.get("avg_frame_rate", "0/0") != "0/0"
        else video["r_frame_rate"]
    )
    if not 1 <= fps <= 240:
        raise ValueError("Unsupported frame rate.")
    start = float(data["format"].get("start_time", 0))
    if abs(float(video.get("start_time", start)) - start) > 1 / float(fps):
        raise ValueError("Align the leading video and audio timestamps first.")
    duration = float(video.get("duration") or data["format"]["duration"])
    return fps, duration, audio.get("duration")


AUDIO = "aresample=48000:async=1:first_pts=0,apad"


def detect(video, duration, threshold, minimum):
    filters = f"{AUDIO},atrim=end={duration},silencedetect=n={threshold}dB:d={minimum}"
    run = subprocess.run(
        [
            "ffmpeg",
            "-nostdin",
            "-hide_banner",
            "-nostats",
            "-i",
            str(video),
            "-map",
            "0:a:0",
            "-af",
            filters,
            "-f",
            "null",
            "-",
        ],
        check=False,
        stderr=subprocess.PIPE,
        text=True,
    )
    if run.returncode:
        raise ValueError(run.stderr[-600:])
    start = None
    for kind, value in re.findall(
        r"\[silencedetect[^\]]*\] silence_(start|end): ([\d.eE+-]+)", run.stderr
    ):
        if kind == "start":
            start = max(0, float(value))
        elif start is not None:
            yield start, min(float(value), duration)
            start = None


def read_words(path, duration):
    rows = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(rows, list) or not rows:
        raise ValueError("Supply a nonempty JSON array of timed words.")
    last = 0
    words = []
    for row in rows:
        if isinstance(row["text"], str) and not row["text"].strip():
            continue
        start, end = float(row["start"]), float(row["end"])
        if (
            not isinstance(row["text"], str)
            or not last <= start < end <= duration + 0.05
        ):
            raise ValueError(
                "Expected ordered word timestamps in seconds for this recording."
            )
        words.append({"text": row["text"], "start": start, "end": end})
        last = start
    if not words:
        raise ValueError("No timed words found.")
    return words


def plan(gaps, fps, total, padding, words, edges):
    # Round inward. Neither adjacent syllable can lose its safety margin.
    for a, b in gaps:
        leading = a < 0.001
        trailing = b >= float(total / fps) - 0.51 / float(fps)
        if leading and trailing:
            raise ValueError(
                "Entire audio track below threshold. Lower --threshold-db."
            )
        if not edges and (leading or trailing):
            continue
        left = 0 if leading else math.ceil(round((a + padding) * fps, 9))
        right = total if trailing else math.floor(round((b - padding) * fps, 9))
        if right - left < 2 or any(
            w["start"] < right / fps and w["end"] > left / fps for w in words
        ):
            continue
        yield left, right


def remap(words, cuts, fps):
    result = []
    for word in words:
        offset = float(
            sum(b - a for a, b in cuts if float(b / fps) <= word["start"]) / fps
        )
        result.append(
            {
                "text": word["text"],
                "start": round(word["start"] - offset, 6),
                "end": round(word["end"] - offset, 6),
            }
        )
    return result


def render(video, target, fps, total, cuts, folder):
    # One video decode. Audio boundaries use the same frame numbers at 48 kHz.
    ranges = [
        (a, b)
        for a, b in zip(
            [0] + [end for _, end in cuts],
            [start for start, _ in cuts] + [total],
            strict=True,
        )
        if b > a
    ]
    select = "+".join(f"between(n,{a},{b - 1})" for a, b in ranges)
    graph = [
        f"[0:V:0]fps={fps},select='{select}',setpts=N,pad=ceil(iw/2)*2:ceil(ih/2)*2[v]"
    ]
    graph.append(
        f"[0:a:0]{AUDIO},atrim=end_sample={round(total * 48000 / fps)},asplit={len(ranges)}"
        + "".join(f"[s{i}]" for i in range(len(ranges)))
    )
    for i, (a, b) in enumerate(ranges):
        start, end = round(a * 48000 / fps), round(b * 48000 / fps)
        fade = min(240, (end - start) // 3)
        filters = [
            f"[s{i}]atrim=start_sample={start}:end_sample={end}",
            "asetpts=PTS-STARTPTS",
        ]
        if a:
            filters.append(f"afade=t=in:ss=0:ns={fade}")
        if b < total:
            filters.append(f"afade=t=out:ss={end - start - fade}:ns={fade}")
        graph.append(",".join(filters) + f"[a{i}]")
    graph.append(
        "".join(f"[a{i}]" for i in range(len(ranges)))
        + f"concat=n={len(ranges)}:v=0:a=1[a]"
    )
    script = folder / "graph.txt"
    script.write_text(";\n".join(graph))
    subprocess.run(
        [
            "ffmpeg",
            "-nostdin",
            "-v",
            "error",
            "-n",
            "-i",
            str(video),
            "-filter_complex_script",
            str(script),
            "-map",
            "[v]",
            "-map",
            "[a]",
            "-r",
            str(fps),
            "-fps_mode",
            "cfr",
            "-preset",
            "veryfast",
            "-c:v",
            "libx264",
            "-crf",
            "17",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-movflags",
            "+faststart",
            str(target),
        ],
        check=True,
    )
    _, length, audio = probe(target)
    expected = float(sum(b - a for a, b in ranges) / fps)
    if abs(length - expected) > 0.5 / float(fps) or abs(float(audio) - length) > 0.04:
        raise ValueError(
            f"Expected {expected}s, measured video {length}s and audio {audio}s."
        )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("video", type=Path)
    p.add_argument("--out", type=Path, help="New output directory")
    p.add_argument("--pace", choices=PRESETS, default="natural")
    p.add_argument("--threshold-db", type=float, default=-36)
    p.add_argument("--min-gap", type=float, help="Minimum quiet duration in seconds")
    p.add_argument("--padding", type=float, help="Seconds to leave on each side")
    p.add_argument("--words", type=Path, help="Protect and retime a timed word array")
    p.add_argument("--keep-edges", action="store_true")
    p.add_argument(
        "--skip",
        nargs="+",
        type=int,
        default=[],
        help="Keep numbered pauses from the preview",
    )
    p.add_argument("--execute", action="store_true")
    args = p.parse_args()
    minimum, pad = PRESETS[args.pace]
    if args.min_gap is not None:
        minimum = args.min_gap
    if args.padding is not None:
        pad = args.padding
    if not (
        -100 <= args.threshold_db <= -1
        and 0.1 <= minimum <= 60
        and 0.02 <= pad < minimum / 2
    ):
        p.error(
            "Use -100 to -1 dB, a 0.1–60s gap and padding of at least .02s below half the gap."
        )
    if args.execute and (not args.out or args.out.exists()):
        p.error("--execute needs a new --out folder")
    video = args.video.resolve()
    fps, duration, _ = probe(video)
    total = round(fps * duration)
    words = read_words(args.words, duration) if args.words else []
    candidates = list(
        plan(
            detect(video, duration, args.threshold_db, minimum),
            fps,
            total,
            pad,
            words,
            not args.keep_edges,
        )
    )
    if any(i < 1 or i > len(candidates) for i in args.skip):
        p.error("Unknown pause number. Preview with the same settings first.")
    cuts = []
    for i, (a, b) in enumerate(candidates, 1):
        keep = i in args.skip
        print(
            f"{i}. {'Keep' if keep else 'Cut'} {float(a / fps):.3f}–{float(b / fps):.3f}s"
        )
        if not keep:
            cuts.append((a, b))
    if not cuts:
        print("No cuts. Source unchanged, no export needed.")
        return
    saved = float(sum(b - a for a, b in cuts) / fps)
    print(
        f"{len(cuts)} cuts | {duration:.3f}s to {duration - saved:.3f}s | saved {saved:.3f}s"
    )
    if not args.execute:
        print("Preview only. Pass --execute --out NEW_FOLDER to export.")
        return
    out = args.out.resolve()
    out.parent.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        folder = Path(tmp)
        result = folder / "output"
        result.mkdir()
        render(video, result / "trimmed.mp4", fps, total, cuts, folder)
        changes = []
        removed = 0
        for a, b in cuts:
            changes.append(
                {
                    "start": float(a / fps),
                    "end": float(b / fps),
                    "output_join": float((a - removed) / fps),
                }
            )
            removed += b - a
        (result / "cuts.json").write_text(json.dumps(changes, indent=2))
        if words:
            (result / "words.json").write_text(
                json.dumps(remap(words, cuts, fps), indent=2, ensure_ascii=False),
                encoding="utf-8",
            )
        result.rename(out)
    print(out / "trimmed.mp4")


if __name__ == "__main__":
    try:
        main()
    except (
        ValueError,
        KeyError,
        TypeError,
        OSError,
        subprocess.CalledProcessError,
    ) as e:
        raise SystemExit(str(e)) from None

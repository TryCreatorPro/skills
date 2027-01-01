"""Transcribe once, then style and render locally. No requests without --execute."""

import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path

import requests
from layout import FONTS, normalize, srt
from render import Strip, encode, probe
from speech import save, transcribe


def color(text):
    if not re.fullmatch("#[a-fA-F0-9]{6}", text):
        raise argparse.ArgumentTypeError("Use a six-digit hex color with #")
    return text


def parse():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("video", type=Path)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--provider", choices=["local", "fal", "poyo"], default="local")
    p.add_argument(
        "--language", help="Optional language code, e.g. en locally or eng for Scribe"
    )
    p.add_argument(
        "--script", type=Path, help="Exact spoken script for fal forced alignment"
    )
    p.add_argument(
        "--words", type=Path, help="Use existing timed words JSON without transcription"
    )
    p.add_argument("--execute", action="store_true")
    p.add_argument("--transcribe-only", action="store_true")
    p.add_argument(
        "--name", default="captioned", help="Filename stem for this MP4 and SRT"
    )
    p.add_argument(
        "--mode", choices=["phrase", "highlight", "word", "pop"], default="phrase"
    )
    p.add_argument("--font", choices=FONTS, default="tiktok")
    p.add_argument(
        "--font-file", type=Path, help="Use a local font instead of a bundled family"
    )
    p.add_argument("--weight", type=int, help="Weight axis on variable fonts")
    p.add_argument("--uppercase", action="store_true")
    p.add_argument("--color", type=color, default="#FCFCFC")
    p.add_argument("--accent", type=color, default="#FFCA55")
    p.add_argument("--outline-color", type=color, default="#000000")
    p.add_argument("--box", type=color, help="Optional rounded background color")
    ranges = [
        ("max_words", 5, 1, 30),
        ("max_chars", 25, 1, 160),
        ("y", 695 / 960, 0.0, 1.0),
        ("width", 0.88, 0.1, 1.0),
        ("size", 36 / 960, 0.01, 0.2),
        ("outline", 0.1, 0.0, 0.3),
        ("padding", 0.23, 0.0, 1.0),
        ("radius", 0.22, 0.0, 1.0),
        ("tracking", 0.2 / 36, -0.04, 0.12),
    ]
    for field, default, low, high in ranges:
        p.add_argument(
            "--" + field.replace("_", "-"),
            type=type(default),
            default=default,
            help=f"{low} to {high}",
        )
    args = p.parse_args()
    for field, _, low, high in ranges:
        if not low <= getattr(args, field) <= high:
            p.error(f"{field} must be between {low} and {high}")
    if not re.fullmatch(r"[\w-]+", args.name):
        p.error("Use only letters, digits, underscores and hyphens for --name")
    if args.script and (args.provider != "fal" or args.words or args.language):
        p.error("--script requires --provider fal without --words or --language")
    return args


def get_words(args, video, folder, duration):
    if args.words:
        rows = json.loads(args.words.read_text(encoding="utf-8"))
    else:
        script = (
            args.script.read_text(encoding="utf-8").strip() if args.script else None
        )
        if args.script and not script:
            raise ValueError("Empty script")
        digest = hashlib.sha256()
        with video.open("rb") as f:
            for chunk in iter(lambda: f.read(1024 * 1024), b""):
                digest.update(chunk)
        digest.update(json.dumps([args.provider, args.language, script]).encode())
        key = folder / "source.sha256"
        cache = folder / "words.json"
        if key.exists():
            if key.read_text() != digest.hexdigest():
                raise ValueError(
                    "Different source or transcription settings. Use a new folder."
                )
        else:
            if any(
                (folder / f).exists()
                for f in ("words.json", "task.json", "fal.pending")
            ):
                raise ValueError(
                    "Unidentified cache. Use --words or a fresh directory."
                )
            with key.open("x") as f:
                f.write(digest.hexdigest())
        if cache.exists():
            rows = json.loads(cache.read_text(encoding="utf-8"))
        else:
            rows = transcribe(video, folder, args.provider, args.language, script)
            if isinstance(rows, dict):
                rows = [rows]
            rows = [vars(w) for w in normalize(rows, duration)]
            save(cache, rows)
            (folder / "fal.pending").unlink(missing_ok=True)
    return normalize(rows, duration)


def main():
    args = parse()
    video, folder = args.video.resolve(), args.out.resolve()
    width, height, duration, audio = probe(video)
    if not audio and not args.words:
        raise ValueError("No audio to transcribe. Supply --words for a silent video.")
    strip = Strip(args, width, height)
    target = folder / (args.name + ".mp4")
    if not args.execute:
        print(
            f"Plan only • {width}x{height} • {duration:.2f}s • {args.mode} • {args.font_file or args.font}"
        )
        print(
            "Local timed words"
            if args.words
            else "fal forced alignment"
            if args.script
            else "Local faster-whisper"
            if args.provider == "local"
            else f"{args.provider} Scribe v2"
        )
        print("Existing matching transcripts are reused. Add --execute to run.")
        return
    folder.mkdir(parents=True, exist_ok=True, mode=0o700)
    if not args.transcribe_only and any(
        f.exists()
        for f in (
            target,
            target.with_suffix(".partial.mp4"),
            target.with_suffix(".srt"),
        )
    ):
        raise FileExistsError("Select a fresh --name for the export")
    words = get_words(args, video, folder, duration)
    if args.transcribe_only:
        print(f"{len(words)} timed words", args.words or folder / "words.json")
        return
    if args.uppercase:
        for word in words:
            word.text = word.text.upper()
    lines = strip.layout(words)
    encode(video, target, strip, lines, duration, audio)
    target.with_suffix(".srt").write_text(srt(lines), encoding="utf-8")
    print(f"{len(lines)} captions • {target} • {target.with_suffix('.srt')}")


if __name__ == "__main__":
    try:
        main()
    except requests.RequestException:
        raise SystemExit(
            "Network request failed. Check provider status before retrying."
        ) from None
    except (
        ValueError,
        OSError,
        KeyError,
        RuntimeError,
        subprocess.CalledProcessError,
    ) as exc:
        raise SystemExit(str(exc)) from None

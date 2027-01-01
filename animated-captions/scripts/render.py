"""Render only the caption strip. FFmpeg retains the input video timeline."""

import json
import subprocess
import tempfile
from math import ceil, cos, exp, pi
from pathlib import Path

from layout import SCALE, font_for, group, join
from PIL import Image, ImageDraw


def probe(video):
    info = json.loads(
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-of",
                "json",
                "-show_streams",
                "-show_format",
                str(video),
            ]
        )
    )
    stream = next(
        (
            v
            for v in info["streams"]
            if v["codec_type"] == "video"
            and not v.get("disposition", {}).get("attached_pic")
        ),
        None,
    )
    if not stream:
        raise ValueError("No video stream")
    w, h = stream["width"], stream["height"]
    if any(item.get("rotation", 0) % 180 for item in stream.get("side_data_list", [])):
        w, h = h, w
    if stream.get("color_transfer") in ("smpte2084", "arib-std-b67"):
        raise ValueError("Tone map HDR to SDR first")
    duration = float(stream.get("duration") or info["format"]["duration"])
    audio = next(
        (s["codec_name"] for s in info["streams"] if s["codec_type"] == "audio"), None
    )
    return w, h, duration, audio


class Strip:
    def __init__(self, options, width, height):
        self.opt = options
        self.width = width
        self.size = max(12, round(height * options.size))
        self.font = font_for(options, self.size)
        self.em = self.size * SCALE
        self.stroke = round(self.em * options.outline)
        self.pad = round(self.em * options.padding) if options.box else 0
        self.limit = width * SCALE * options.width - 2 * (self.pad + self.stroke)
        if self.limit < SCALE:
            raise ValueError("Reduce padding or increase caption width")
        self.height = min(height, 2 * ceil((self.em + self.stroke + self.pad) / SCALE))
        self.top = max(
            0, min(height - self.height, round(height * options.y - self.height / 2))
        )
        self.empty = Image.new("RGBA", (width, self.height))

    def measure(self, text):
        # Creator Pro tracks TikTok Sans at 0.2 px per 36 px of type.
        return (
            self.font.getlength(text)
            + max(len(text) - 1, 0) * self.em * self.opt.tracking
        )

    def layout(self, words):
        count = 1 if self.opt.mode == "word" else self.opt.max_words
        return list(
            group(
                words,
                lambda text: self.measure(text) <= self.limit,
                count,
                self.opt.max_chars,
            )
        )

    def paint(self, line, active):
        text = join(line)
        opt, em = self.opt, self.em
        margin = self.stroke + self.pad + ceil(0.15 * em)
        length = self.measure(text)
        w, h = ceil(length) + 2 * margin, 2 * margin + round(1.4 * em)
        layer = Image.new("RGBA", (w, h))
        draw = ImageDraw.Draw(layer)
        baseline = h // 2 + round(0.364 * em)
        if opt.box:
            pad = self.pad + self.stroke
            draw.rounded_rectangle(
                (
                    margin - pad,
                    h // 2 - em * 0.5 - pad,
                    w - margin + pad,
                    h // 2 + em * 0.5 + pad,
                ),
                radius=round(opt.radius * em),
                fill=opt.box,
            )
        # A small second fill replicates the speech renderer's antialiased weight.
        extra = round(em / 80) if not opt.font_file and opt.font == "tiktok" else 0
        fill = Image.new("RGBA", layer.size)
        ink = ImageDraw.Draw(fill)
        # Draw each word at its full-line position so changing color never moves text.
        prefix = ""
        for index, word in enumerate(line):
            x = margin + self.measure(prefix + word.text) - self.measure(word.text)
            color = opt.accent if index == active else opt.color
            draw.text(
                (x, baseline),
                word.text,
                font=self.font,
                anchor="ls",
                fill=color,
                stroke_width=self.stroke + (round(extra * 0.71) if self.stroke else 0),
                stroke_fill=opt.outline_color,
            )
            if extra:
                ink.text(
                    (x, baseline),
                    word.text,
                    font=self.font,
                    anchor="ls",
                    fill=color + "B5",
                    stroke_width=extra,
                )
            prefix += word.text + " "
        layer.alpha_composite(fill)
        scale = min(1, self.limit / max(1, length), self.height * SCALE / h) / SCALE
        return layer.resize(
            (max(1, round(w * scale)), max(1, round(h * scale))),
            Image.Resampling.LANCZOS,
        )

    def events(self, lines):
        yield 0, self.empty
        for line in lines:
            start, end = line[0].start, line[-1].end
            if self.opt.mode == "highlight":
                for index, word in enumerate(line):
                    yield word.start, self.center(self.paint(line, index))
                    if index + 1 < len(line) and word.end < line[index + 1].start:
                        yield word.end, self.center(self.paint(line, -1))
            else:
                tile = self.paint(line, -1)
                if self.opt.mode == "pop":
                    length = min(0.14, end - start)
                    for frame in range(ceil(length * 30)):
                        t = frame / 30
                        progress = t / length
                        factor = 1 - 0.94 * exp(-10 * progress) * cos(4 * pi * progress)
                        size = tuple(max(1, round(x * factor)) for x in tile.size)
                        yield (
                            start + t,
                            self.center(tile.resize(size, Image.Resampling.LANCZOS)),
                        )
                    start += length
                if start < end:
                    yield start, self.center(tile)
            yield end, self.empty

    def center(self, tile):
        frame = self.empty.copy()
        frame.paste(
            tile, ((self.width - tile.width) // 2, (self.height - tile.height) // 2)
        )
        return frame


def timeline(directory, events):
    # Sparse PNG changes preserve word times even for variable frame rate sources.
    files = {}
    for index, (seconds, image) in enumerate(events):
        name = f"{index}.png"
        image.save(directory / name, compress_level=1)
        files[round(seconds * 1000000)] = name
    path = directory / "timeline.txt"
    times = sorted(files)
    with path.open("w") as f:
        for i, t in enumerate(times):
            f.write(f"file '{files[t]}'\noption framerate 1000000\n")
            if i + 1 < len(times):
                f.write(f"duration {(times[i + 1] - t) / 1000000:.6f}\n")
    return path


def encode(video, target, strip, lines, duration, audio):
    temp = target.with_suffix(".partial.mp4")
    with tempfile.TemporaryDirectory() as folder:
        manifest = timeline(Path(folder), strip.events(lines))
        subprocess.run(
            [
                "ffmpeg",
                "-nostdin",
                "-v",
                "error",
                "-n",
                "-i",
                str(video),
                "-f",
                "concat",
                "-safe",
                "0",
                "-i",
                str(manifest),
                "-filter_complex",
                f"[0:V:0][1:v]overlay=0:{strip.top}:eof_action=pass,pad=ceil(iw/2)*2:ceil(ih/2)*2[v]",
                "-map",
                "[v]",
                "-map",
                "0:a:0?",
                "-c:a",
                "copy" if audio == "aac" else "aac",
                "-c:v",
                "libx264",
                "-crf",
                "17",
                "-pix_fmt",
                "yuv420p",
                "-movflags",
                "+faststart",
                str(temp),
            ],
            check=True,
        )
    _, _, length, sound = probe(temp)
    if abs(length - duration) > 0.15 or bool(sound) != bool(audio):
        raise ValueError("Check the output duration or audio before using it")
    temp.rename(target)

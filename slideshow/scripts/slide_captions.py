"""Fit balanced lines using the actual glyph measurements."""

from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

FONT = Path(__file__).resolve().parents[1] / "assets/TikTokSans-580.ttf"


def layout(value, width, height, cover):
    words = value.split()
    if len(words) > 40 or len(value) > 240:
        raise ValueError("Shorten the caption to one sentence.")
    for size in range(76 if cover else 62, 39, -2):
        font = ImageFont.truetype(str(FONT), size)
        stroke = round(size * 0.075)
        advance = round(size * 1.2)
        limit = min(4, int(height * 0.25 / advance))

        @lru_cache(None)
        def fit(start, remaining, font=font, stroke=stroke):
            if start == len(words):
                return 0, []
            if remaining == 0:
                return float("inf"), []
            best = (float("inf"), [])
            for end in range(start + 1, len(words) + 1):
                line = " ".join(words[start:end])
                span = font.getlength(line) + 2 * stroke
                if span > width * 0.84:
                    break
                cost, lines = fit(end, remaining - 1)
                cost += (width * 0.84 - span) ** 2
                if cost < best[0]:
                    best = cost, [line] + lines
            return best

        _, lines = fit(0, limit)
        if lines:
            return font, stroke, advance, lines
    raise ValueError("Caption cannot fit safely. Shorten it.")


def compose(path, row, ratio):
    w, h = 1080, {"4:5": 1350, "9:16": 1920, "1:1": 1080}[ratio]
    pos = row.get("position", "top")
    if pos not in ("top", "bottom"):
        raise ValueError("Position must be top or bottom.")
    font, stroke, step, lines = layout(row["caption"], w, h, row.get("cover", False))
    if path is None:
        return
    with Image.open(path) as img:
        im = ImageOps.fit(
            ImageOps.exif_transpose(img).convert("RGB"),
            (w, h),
            method=Image.Resampling.LANCZOS,
        )
    start = (
        round(h * (0.10 if ratio == "9:16" else 0.065))
        if pos == "top"
        else round(h * (0.78 if ratio == "9:16" else 0.91)) - step * len(lines)
    )
    gradient = Image.new("L", (1, h))
    gradient.putdata([round(94 * max(0, 1 - y / (h * 0.42))) for y in range(h)])
    if pos == "bottom":
        gradient = gradient.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    im.paste((0, 0, 0), (0, 0, w, h), gradient.resize((w, h)))
    d = ImageDraw.Draw(im)
    for i, line in enumerate(lines):
        l, t, r, b = font.getbbox(line, stroke_width=stroke)
        d.text(
            (round((w - l - r) / 2), round(start + step * (i + 0.5) - (b + t) / 2)),
            line,
            font=font,
            stroke_width=stroke,
            stroke_fill="#141218",
            fill="white",
        )
    return im

"""Fit a single headline and place optional callouts in percentage coordinates."""

from math import hypot
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONT = Path(__file__).resolve().parents[1] / "assets/Montserrat-Bold.ttf"


def label(value, width, height, font, accent, badge=False):
    value = value.replace("|", " ").strip()
    if not value or len(value) > 90:
        raise ValueError("Supply a short label.")
    face = ImageFont.truetype(str(font), 200)
    left, top, right, bottom = face.getbbox(value, stroke_width=4)
    tile = Image.new("RGBA", (right - left, bottom - top))
    color = "#10131b" if badge else accent
    ImageDraw.Draw(tile).text(
        (-left, -top), value, font=face, fill=color, stroke_width=4, stroke_fill=color
    )
    # Center visible ink, excluding asymmetric font bearings.
    bounds = tile.getchannel("A").getbbox()
    if not bounds:
        raise ValueError("Label has no visible glyphs.")
    tile = tile.crop(bounds)
    scale = min(width / tile.width, height / tile.height)
    if scale < 0.32:
        raise ValueError("Shorten the headline or label for mobile.")
    tile = tile.resize(
        (round(tile.width * scale), round(tile.height * scale)),
        Image.Resampling.LANCZOS,
    )
    if not badge:
        return tile
    card = Image.new("RGBA", (tile.width + 66, tile.height + 44))
    ImageDraw.Draw(card).rounded_rectangle(
        (0, 0, card.width - 1, card.height - 1), radius=23, fill=accent
    )
    card.alpha_composite(tile, (33, 22))
    return card.rotate(6, Image.Resampling.BICUBIC, expand=True)


def place(layer, tile, x, y):
    left, top = round(x - tile.width / 2), round(y - tile.height / 2)
    if (
        min(
            left, top, layer.width - left - tile.width, layer.height - top - tile.height
        )
        < 8
    ):
        raise ValueError("Move the label farther inside the frame.")
    layer.alpha_composite(tile, (left, top))


def point(x, y):
    x, y = float(x), float(y)
    if not (0 <= x <= 100 and 0 <= y <= 100):
        raise ValueError("Coordinates must be percentages from 0 to 100.")
    return x * 19.2, y * 10.8


def arrow(layer, values):
    x, y, cx, cy, u, v = values
    a, b = point(x, y)
    c, d = point(cx, cy)
    e, f = point(u, v)
    length = hypot(e - c, f - d)
    if length < 35:
        raise ValueError("The arrow control point is too close to its tip.")
    dx, dy = (e - c) / length, (f - d) / length
    path = []
    for i in range(101):
        t = i / 100
        path.append(
            (
                (1 - t) ** 2 * a + 2 * t * (1 - t) * c + t * t * e,
                (1 - t) ** 2 * b + 2 * t * (1 - t) * d + t * t * f,
            )
        )
    draw = ImageDraw.Draw(layer)
    draw.line(path, fill="white", width=19, joint="curve")
    for sign in (-1, 1):
        tip = (e - 62 * dx + sign * 42 * dy, f - 62 * dy - sign * 42 * dx)
        draw.line([(e, f), tip], fill="white", width=22)
        for px, py in [(e, f), tip]:
            draw.ellipse((px - 11, py - 11, px + 11, py + 11), fill="white")


def apply(im, hook, space, font, accent, tags, notes, arrows):
    layer = Image.new("RGBA", im.size)
    if hook:
        bottom = space == "bottom"
        grad = Image.new("L", (1, 1080))
        grad.putdata([int(195 * max(0, 1 - y / 350) ** 1.6) for y in range(1080)])
        if bottom:
            grad = grad.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        im.paste((0, 0, 10), (0, 0, *im.size), grad.resize(im.size))
        # Mirror the player badge clearance so longer copy stays centered.
        margin = 350 if bottom else 70
        tile = label(hook, im.width - 2 * margin, 165, font, "white")
        place(layer, tile, im.width / 2, 935 if bottom else 133)
    for group, badge in [(tags, True), (notes, False)]:
        for spec in group:
            x, y, value = spec.split(",", 2)
            tile = label(
                value,
                555,
                120 if badge else 100,
                font,
                accent if badge else "white",
                badge,
            )
            place(layer, tile, *point(x, y))
    for coords in arrows:
        arrow(layer, coords)
    shadow = (
        layer.getchannel("A")
        .filter(ImageFilter.MaxFilter(9))
        .filter(ImageFilter.GaussianBlur(10))
    )
    im.paste((0, 0, 0), (0, 10, im.width, im.height + 10), shadow)
    im.paste(layer, (0, 0), layer)
    return im

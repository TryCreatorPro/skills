"""Typeset one or more hooks on a single generated image, entirely offline."""

import argparse
from io import BytesIO
from pathlib import Path

import overlays
from PIL import Image, ImageColor, ImageDraw, ImageFont, ImageOps

FONT = Path(__file__).resolve().parents[1] / "assets/Anton-Regular.ttf"


def render(
    image,
    hook,
    space="bottom",
    accent="#ffdf00",
    font=None,
    *,
    tags=(),
    notes=(),
    arrows=(),
):
    im = ImageOps.fit(
        image.convert("RGB"), (1920, 1080), method=Image.Resampling.LANCZOS
    )
    if space in ("bottom", "top"):
        return overlays.apply(
            im, hook, space, font or overlays.FONT, accent, tags, notes, arrows
        )
    font = font or FONT
    if tags or notes or arrows:
        im = overlays.apply(im, "", space, font, accent, tags, notes, arrows)
    if not hook:
        return im
    lines = [s.strip() for s in hook.split("|")]
    if len(lines) > 3 or not all(lines):
        raise ValueError("Use one to three nonempty lines separated by |.")
    w, h = (732, 795)
    shade = Image.new("L", (1920, 1))
    shade.putdata([int(148 * max(0, 1 - x / 1050)) for x in range(1920)])
    if space == "right":
        shade = ImageOps.mirror(shade)
    im.paste((3, 5, 15), (0, 0, 1920, 1080), shade.resize(im.size))
    tiles = []
    for i, line in enumerate(lines):
        f = ImageFont.truetype(str(font), 300)
        l, t, r, b = f.getbbox(line)
        if r - l > 14000 or r <= l or b <= t:
            raise ValueError("Shorten or replace the headline.")
        scale = min(w / (r - l + 36), (h / len(lines) - 10) / (b - t + 45))
        if scale < 0.23:
            raise ValueError(
                "Too small at phone size. Shorten the hook or split the line."
            )
        tile = Image.new("RGBA", (r - l + 36, b - t + 45))
        d = ImageDraw.Draw(tile)
        for dy, c in [
            (11, "#080612"),
            (0, accent if i == len(lines) - 1 else "#ffffff"),
        ]:
            d.text(
                (18 - l, 16 - t + dy),
                line,
                font=f,
                fill=c,
                stroke_width=14,
                stroke_fill="#080612",
            )
        tiles.append(
            tile.resize(
                (round(tile.width * scale), round(tile.height * scale)),
                Image.Resampling.LANCZOS,
            )
        )
    cx = {"left": 418, "right": 1502, "top": 960}[space]
    cy = {"left": 528, "right": 466, "top": 186}[space]
    y = cy - (sum(tile.height for tile in tiles) + 10 * (len(lines) - 1)) // 2
    for tile in tiles:
        im.paste(tile, (cx - tile.width // 2, y), tile)
        y += tile.height + 10
    return im


def finish(
    art,
    out,
    hooks,
    space="bottom",
    accent="#ffdf00",
    font=None,
    *,
    tags=(),
    notes=(),
    arrows=(),
):
    ImageColor.getrgb(accent)
    if not 1 <= len(hooks) <= 6:
        raise ValueError("Choose one to six hooks.")
    with Image.open(art) as src:
        base = ImageOps.exif_transpose(src).convert("RGB")
    out.mkdir(mode=0o700, parents=True)
    preview = Image.new("RGB", (320, len(hooks) * 188 - 8), "#181824")
    for i, hook in enumerate(hooks):
        img = render(
            base, hook, space, accent, font, tags=tags, notes=notes, arrows=arrows
        )
        for quality in (95, 90, 84, 76, 65):
            buf = BytesIO()
            img.save(buf, "JPEG", quality=quality, optimize=True)
            if buf.tell() < 2_000_000:
                break
        else:
            raise ValueError("Unable to fit JPEG under 2 MB.")
        path = out / f"{i + 1:02}.jpg"
        path.write_bytes(buf.getvalue())
        with Image.open(path) as saved:
            preview.paste(
                saved.resize((320, 180), Image.Resampling.LANCZOS), (0, 188 * i)
            )
        print(path)
    preview.save(out / "preview.jpg", quality=96)
    preview.resize((120, len(hooks) * 71 - 3), Image.Resampling.LANCZOS).save(
        out / "tiny.jpg", quality=96
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("art", type=Path)
    p.add_argument("--out", required=True, type=Path)
    p.add_argument(
        "--hook",
        action="append",
        help="Repeat for variants. Use | for line breaks in side layouts. Omit for no text.",
    )
    p.add_argument("--accent", default="#ffdf00")
    p.add_argument("--font", type=Path)
    p.add_argument(
        "--space", choices=["bottom", "top", "left", "right"], default="bottom"
    )
    p.add_argument(
        "--tag", action="append", default=[], help="Tilted badge at X,Y,text in percent"
    )
    p.add_argument(
        "--note",
        action="append",
        default=[],
        help="Floating annotation at X,Y,text in percent",
    )
    p.add_argument(
        "--arrow",
        nargs=6,
        type=float,
        action="append",
        default=[],
        help="Start, bend and tip XY pairs in percent",
    )
    a = p.parse_args()
    try:
        finish(
            a.art,
            a.out,
            a.hook or [""],
            a.space,
            a.accent,
            a.font,
            tags=a.tag,
            notes=a.note,
            arrows=a.arrow,
        )
    except (ValueError, OSError) as e:
        p.error(str(e))

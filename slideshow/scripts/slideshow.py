"""Create the text-free slideshow photos using Nano Banana 2.1."""

import argparse
import base64
import json
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from urllib.error import URLError
from uuid import uuid4

import requests
from photo_providers import CLIENTS, https
from PIL import Image, ImageOps

MODELS = {
    "fal": "google/nano-banana-2.1/edit",
    "kie": "nano-banana-2-1",
    "poyo": "nano-banana-2.1",
}
MIMES = {"JPEG": "image/jpeg", "PNG": "image/png", "WEBP": "image/webp"}


def fields(provider, description, images, ratio, resolution):
    data = {"prompt": description, "resolution": resolution}
    if provider == "poyo":
        return dict(data, size=ratio, **({"image_urls": images} if images else {}))
    data.update(
        aspect_ratio=ratio, output_format="jpg" if provider == "kie" else "jpeg"
    )
    if provider == "kie":
        return dict(data, image_input=images) if images else data
    return dict(data, num_images=1, **({"image_urls": images} if images else {}))


def source(path):
    if path.stat().st_size > 10_000_000:
        raise ValueError("Use a reference under 10 MB.")
    raw = path.read_bytes()
    with Image.open(BytesIO(raw)) as im:
        if im.format not in MIMES or getattr(im, "is_animated", False):
            raise ValueError("Use static JPEG, PNG or WebP references.")
        if im.width * im.height > 55_000_000:
            raise ValueError("Resize references over 55 megapixels first.")
        im.load()
        if im.getexif() or im.info.get("xmp"):
            # Correct phone rotation and remove location metadata before upload.
            pixels = ImageOps.exif_transpose(im)
            profile = pixels.info.get("icc_profile")
            pixels.info.clear()
            buf = BytesIO()
            fmt = im.format
            if fmt == "JPEG":
                pixels = pixels.convert("RGB")
            pixels.save(buf, fmt, quality=97, icc_profile=profile or b"")
            raw = buf.getvalue()
            if len(raw) > 10_000_000:
                raise ValueError(
                    "Normalized photo exceeds 10 MB. Use a smaller reference."
                )
        return MIMES[im.format], raw


def upload(provider, key, media):
    mime, raw = media
    if provider == "fal":
        return f"data:{mime};base64," + base64.b64encode(raw).decode()
    fname = uuid4().hex + "." + mime.split("/")[-1]
    kie = provider == "kie"
    url = (
        "https://kieai.redpandaai.co/api/file-stream-upload"
        if kie
        else "https://api.poyo.ai/api/common/upload/stream"
    )
    response = requests.post(
        url,
        headers={"Authorization": "Bearer " + key},
        files={"file": (fname, raw, mime)},
        data={"uploadPath": "slides", "fileName": fname} if kie else {},
        timeout=90,
        allow_redirects=False,
    )
    response.raise_for_status()
    return https(response.json()["data"]["downloadUrl" if kie else "file_url"])


def export(url, path, ratio):
    buf = BytesIO()
    with requests.get(https(url), stream=True, timeout=90, allow_redirects=False) as r:
        if r.status_code != 200:
            raise ValueError(f"Image download returned HTTP {r.status_code}")
        for chunk in r.iter_content(65536):
            buf.write(chunk)
            if buf.tell() > 50_000_000:
                raise ValueError("Unexpectedly large image.")
    with Image.open(buf) as image:
        if image.width * image.height > 25_000_000:
            raise ValueError("Unexpected image size.")
        image = ImageOps.exif_transpose(image).convert("RGB")
        w, h = map(int, ratio.split(":"))
        if abs(image.width / image.height / (w / h) - 1) > 0.03:
            raise ValueError(
                "Unexpected output aspect ratio. Inspect the job before using it."
            )
        temp = path.with_suffix(".tmp")
        image.save(temp, "JPEG", quality=95, subsampling=0, optimize=True)
        if temp.stat().st_size > 19_900_000:
            image.save(temp, "JPEG", quality=88, optimize=True)
        if temp.stat().st_size > 19_900_000:
            raise ValueError("Export exceeds file size budget.")
        temp.replace(path)


def prompt(style, shot, position):
    return " ".join(
        [
            "Make one authentic full-bleed vertical photograph for a social carousel. No lettering, graphic overlays, watermarks, grid, split screen or frames. Preserve real markings only on supplied products.",
            f"Let the photograph continue naturally through the {position} quarter with quiet details for later captioning. Keep the focal action outside that area. No blank panel.",
            "Use natural textures, believable light and a clear subject. Preserve the referenced identity, setting and key objects but change the action and framing as requested.",
            style,
            shot,
        ]
    )


def generate(folder, provider, ratio, resolution, description, refs, execute):
    model = MODELS[provider]
    if provider == "fal" and not refs:
        model = model.removesuffix("/edit")
    key = sha256(
        json.dumps(
            [
                provider,
                model,
                ratio,
                resolution,
                description,
                [sha256(raw).hexdigest() for _, raw in refs],
            ]
        ).encode()
    ).hexdigest()
    path = folder / (key + ".jpg")
    checkpoint = folder / (key + ".job")
    if path.exists():
        return path
    if not execute:
        print("Resume" if checkpoint.exists() else "New", model, description)
        return None
    folder.mkdir(parents=True, exist_ok=True, mode=0o700)
    client = CLIENTS[provider]()
    if not checkpoint.exists():
        urls = [upload(provider, client.key, media) for media in refs]
        with checkpoint.open("x") as f:
            f.write(
                client.submit(
                    model, fields(provider, description, urls, ratio, resolution)
                )
            )
    task = checkpoint.read_text()
    if not task:
        raise ValueError("Unconfirmed submission. Check the provider before retrying.")
    export(client.wait(model, task, "image"), path, ratio)
    return path


def run(args):
    from slide_captions import compose

    deck = json.loads(args.deck.read_text(encoding="utf8"))
    slides = deck["slides"]
    if not isinstance(slides, list) or not 2 <= len(slides) <= 20:
        raise ValueError("Supply 2–20 slides.")
    ratio = deck.get("ratio", "4:5")
    resolution = deck.get("resolution", "2K")
    if ratio not in ("4:5", "9:16", "1:1") or resolution not in ("1K", "2K", "4K"):
        raise ValueError("Use 4:5, 9:16 or 1:1 at 1K, 2K or 4K.")
    base = args.deck.parent
    folder = args.out.resolve()
    photos = folder / "jobs"
    ready = folder / "slides"
    refs = deck.get("references", [])
    if not isinstance(refs, list) or len(refs) > 9:
        raise ValueError("Use up to nine reference files.")
    fixed = [source(base / p) for p in refs]
    seen = set()
    for row in slides:
        row["cover"] = row is slides[0]
        if (
            not isinstance(row.get("caption"), str)
            or not row["caption"].strip()
            or row["caption"].strip() in seen
        ):
            raise ValueError("Each slide needs a distinct caption.")
        seen.add(row["caption"].strip())
        if bool(row.get("photo")) == bool(row.get("shot")):
            raise ValueError(
                "Each slide needs either a photo path or shot description."
            )
        if row.get("photo"):
            source(base / row["photo"])
        compose(None, row, ratio)
    paid = sum("shot" in row for row in slides)
    print(
        f"{len(slides)} slides, {ratio}, {args.provider}, {resolution}. At most {paid} image requests before cache reuse."
    )
    if args.execute:
        ready.mkdir(mode=0o700, parents=True, exist_ok=True)
        if any(
            p.name not in {f"{i:02}.jpg" for i in range(1, len(slides) + 1)}
            for p in ready.iterdir()
        ):
            raise ValueError(
                "Use a fresh output directory for a different slide count."
            )
    anchor = None
    for i, row in enumerate(slides, 1):
        if row.get("photo"):
            path = base / row["photo"]
            print(i, "Local", path)
        else:
            use_cover = i > 1 and row.get("match_cover", True)
            desc = prompt(
                deck.get("style", ""), row["shot"], row.get("position", "top")
            )
            if use_cover and anchor is None:
                print(i, "Uses pending cover", desc)
                continue
            path = generate(
                photos,
                args.provider,
                ratio,
                resolution,
                desc,
                fixed + ([anchor] if use_cover else []),
                args.execute,
            )
        if path is None:
            continue
        if i == 1 and any(
            r.get("shot") and r.get("match_cover", True) for r in slides[1:]
        ):
            anchor = source(path)
            if row.get("photo"):
                print(
                    "The first local photo is a reference for later generated images."
                )
        if args.execute:
            compose(path, row, ratio).save(
                ready / f"{i:02}.jpg", quality=95, optimize=True
            )
    if args.execute:
        print("Review", ready)
    else:
        print("Preview only. Add --execute to render.")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Plan or create a photo slideshow.")
    p.add_argument("deck", type=Path)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--provider", choices=MODELS, default="fal")
    p.add_argument("--execute", action="store_true")
    try:
        run(p.parse_args())
    except (requests.RequestException, URLError) as exc:
        p.error(
            f"Network error ({type(exc).__name__}). Check provider before retrying."
        )
    except (
        TypeError,
        ValueError,
        AttributeError,
        RuntimeError,
        KeyError,
        OSError,
        StopIteration,
    ) as exc:
        p.error(str(exc) or "Provider returned no image.")

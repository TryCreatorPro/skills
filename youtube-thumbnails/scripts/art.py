"""Create the text-free thumbnail plate using Nano Banana 2.1."""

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
        return dict(data, size=ratio, image_urls=images)
    data.update(
        aspect_ratio=ratio, output_format="jpg" if provider == "kie" else "jpeg"
    )
    if provider == "kie":
        return dict(data, image_input=images)
    return dict(data, image_urls=images, num_images=1)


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
        data={"uploadPath": "thumbnails", "fileName": fname} if kie else {},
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


def shoot(args):
    images = [source(p) for p in args.images]
    provider = args.provider
    model = MODELS[provider]
    args.ratio = "16:9"
    plan = {
        "art": (
            "Create ONE spectacular, photorealistic viral YouTube thumbnail, 16:9 full bleed. "
            "Immediate high emotional stakes, extreme close-up, sharp eyes, bold contrasting rim light, "
            "punchy color separation, very simple background. One clear visual story at phone size. "
            "Preserve the identity and distinctive features of supplied subjects. "
            "No added text, captions, watermarks, borders, badges or UI. "
            f"Keep the {args.space} {'third' if args.space == 'top' else '40 percent'} dark and quiet for a headline added later. "
            "Keep the bottom-right corner clear of essential details. "
            + args.scene.strip()
        )
    }
    folder = args.out.resolve()
    config = [
        model,
        args.ratio,
        args.resolution,
        plan,
        [sha256(raw).hexdigest() for _, raw in images],
    ]
    digest = sha256(json.dumps(config).encode()).hexdigest()
    print(
        f"{provider} | {model} | {args.ratio} | {args.resolution} | {len(images)} reference(s)"
    )
    manifest = folder / ".plan"
    if folder.exists() and (not manifest.exists() or manifest.read_text() != digest):
        raise ValueError("Use a fresh output folder for a different plan.")
    pending = [s for s in plan if not (folder / f"{s}.job").exists()]
    print(f"Up to {len(pending)} new paid image requests.")
    if not args.execute:
        for s, description in plan.items():
            print(s, description, sep="\n")
        print("Preview only. Add --execute to submit.")
        return
    if not folder.exists():
        folder.mkdir(mode=0o700, parents=True)
        manifest.write_text(digest)
    client = None
    urls = None
    for shot, description in plan.items():
        path = folder / f"{shot}.jpg"
        checkpoint = folder / f"{shot}.job"
        if path.exists():
            print("Reused", path)
            continue
        if client is None:
            client = CLIENTS[provider]()
        if not checkpoint.exists():
            if urls is None:
                urls = [upload(provider, client.key, media) for media in images]
            # An interrupted submission must never cause a second charge on resume.
            with checkpoint.open("x") as f:
                task = client.submit(
                    model,
                    fields(provider, description, urls, args.ratio, args.resolution),
                )
                f.write(task)
        task = checkpoint.read_text()
        if not task:
            raise ValueError(
                "Submission status unknown. Check the provider dashboard before retrying."
            )
        export(client.wait(model, task, "image"), path, args.ratio)
        print("Review", path, flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("images", type=Path, nargs="+")
    p.add_argument("--scene", required=True)
    p.add_argument("--space", choices=["left", "right", "top"], default="left")
    p.add_argument("--provider", choices=MODELS, default="fal")
    p.add_argument("--resolution", choices=["1K", "2K", "4K"], default="2K")
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--execute", action="store_true")
    args = p.parse_args()
    if len(args.images) > 10 or not 1 <= len(args.scene.strip()) <= 4000:
        p.error("Use up to ten reference images and a scene of 1–4000 characters.")
    shoot(args)


if __name__ == "__main__":
    try:
        main()
    except (requests.RequestException, URLError) as exc:
        raise SystemExit(
            f"Network or provider error ({type(exc).__name__}). Check the dashboard and resume in the same folder."
        ) from None
    except (
        ValueError,
        RuntimeError,
        OSError,
        KeyError,
        StopIteration,
        TypeError,
    ) as exc:
        raise SystemExit(str(exc) or "Provider returned no image.") from None

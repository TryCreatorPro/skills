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


GAZE = {
    "camera": "Photograph the host straight on at eye level. BOTH eyes looking directly into the camera lens at the viewer, pupils centered, sharp catchlights. Keep the gaze off the prop. Use hands or placement to draw attention to it.",
    "subject": "Show the host reacting with both eyes fixed on the featured subject.",
    "faceless": "Compose without visible faces. Convey the reaction through action, scale or a gesture.",
}
CONCEPTS = {
    "reaction": "Freeze the emotional peak. Pair one expressive reaction with one unmistakable cause, exaggerated but believable.",
    "contrast": "Build an instantly readable comparison using two clearly separated states of the same subject, matching scale and angle. Keep the comparison visible outside the headline area.",
    "clue": "Make one intriguing detail unusually large and clear in the foreground. Reveal enough to raise a specific question while withholding the outcome.",
}


def art_prompt(scene, space, gaze, concept):
    if space in ("bottom", "top"):
        framing = (
            "Center the main subject."
            if gaze == "faceless"
            else "Place the host at the horizontal center, nose near 50% of frame width. Show head and shoulders. Face spans about 30% of frame width. Keep eyes and mouth unobstructed."
        )
        framing += (
            " Place tangible evidence close to the camera beside the central subject, within the middle band. Fill both sides with context. No blank side panels. "
            f"Keep the {space} fifth low-detail for a single line of text layered over the scene. Keep faces and key details outside that strip."
        )
    else:
        framing = f"Keep the {space} 40 percent quiet for a side headline."
    return " ".join(
        [
            "Create ONE striking photographic YouTube thumbnail, 16:9 full bleed. Use a simple real setting with dramatic depth, controlled contrast and clear silhouettes. Create a single immersive scene with a clear focal point.",
            CONCEPTS[concept],
            GAZE[gaze],
            "Preserve the identity, proportions and distinctive features of referenced subjects. No added typography, borders, watermarks, badges or UI.",
            framing,
            "Keep the lower right corner clear for the player duration.",
            scene.strip(),
        ]
    )


def shoot(args):
    images = [source(p) for p in args.images]
    provider = args.provider
    model = MODELS[provider]
    args.ratio = "16:9"
    plan = {"art": art_prompt(args.scene, args.space, args.gaze, args.concept)}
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
    p.add_argument("--gaze", choices=GAZE, default="camera")
    p.add_argument("--concept", choices=CONCEPTS, default="reaction")
    p.add_argument(
        "--space", choices=["bottom", "top", "left", "right"], default="bottom"
    )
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

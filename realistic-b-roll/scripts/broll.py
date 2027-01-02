"""One shot per directory. Dry run by default. Never retry a submission."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
from urllib.request import Request, urlopen

from models import animate, still
from providers import CLIENTS, https


def run_stage(folder, kind, provider, request):
    model, fields = request
    digest = hashlib.sha256(json.dumps([provider, model, fields], sort_keys=True).encode()).hexdigest()
    state = folder / (kind + ".json")
    target = folder / ("frame.png" if kind == "image" else "raw.mp4")
    client = CLIENTS[provider]()
    if state.exists():
        job = json.loads(state.read_text())
        if job["digest"] != digest:
            raise ValueError(f"Changed {kind} settings. Use the original settings or a fresh folder.")
        if "task" not in job:
            raise RuntimeError("Submission outcome unknown. Check the provider before another charge.")
    else:
        if target.exists():
            raise FileExistsError(target)
        job = {"provider": provider, "model": model, "digest": digest}
        with state.open("x") as f:
            json.dump(job, f)
        job["task"] = client.submit(model, fields)
        checkpoint(state, job)
    if "url" not in job:
        job["url"] = client.wait(model, job["task"], kind)
        checkpoint(state, job)
    if not target.exists():
        part = target.with_suffix(".part")
        request = Request(https(job["url"]), headers={"User-Agent": "CreatorProSkills/1.0"})
        with urlopen(request, timeout=120) as response, part.open("wb") as f:
            shutil.copyfileobj(response, f)
        subprocess.run(["ffmpeg", "-v", "error", "-i", str(part), "-map", "0:v:0",
                        "-frames:v", "1", "-f", "null", "-"], check=True)
        part.replace(target)
    print("Ready:", target, flush=True)
    return https(job["url"])


def checkpoint(path, data):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data))
    tmp.replace(path)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--provider", choices=CLIENTS, default="fal", help="Generation provider (default: fal)")
    p.add_argument("--video-provider", choices=CLIENTS, help="Override only the animation provider")
    p.add_argument("--scene", required=True)
    p.add_argument("--motion", required=True)
    p.add_argument("--reference", type=https, help="Optional HTTPS still for Nano Banana Pro")
    p.add_argument("--aspect", choices=["16:9", "9:16"], default="16:9")
    p.add_argument("--seconds", type=int, choices=range(3, 16), default=5)
    p.add_argument("--resolution", choices=["360p", "720p", "1080p"], default="720p")
    p.add_argument("--out", required=True, type=Path)
    p.add_argument("--execute", action="store_true", help="Permit paid submissions")
    p.add_argument("--still-only", action="store_true")
    p.add_argument("--mute", action="store_true", help="Remove audio from the finished clip")
    args = p.parse_args()
    if not args.scene.strip() or not args.motion.strip():
        p.error("Both prompts must be nonempty")
    video = args.video_provider or args.provider
    image_request = still(args.provider, args.scene, args.aspect, args.reference)
    anchor = "<generated first frame>"
    folder = args.out.resolve()
    if args.execute:
        for command in ("ffmpeg", "ffprobe"):
            if not shutil.which(command):
                p.error(f"Install {command} first")
        if not args.still_only:
            CLIENTS[video]()
        if (folder / "final.mp4").exists() and not args.still_only:
            p.error("final.mp4 already exists. Keep it or use a new shot directory.")
        folder.mkdir(parents=True, exist_ok=True, mode=0o700)
        ignore = folder / ".gitignore"
        if not ignore.exists():
            ignore.write_text("/image.json\n/video.json\n/image.tmp\n/video.tmp\n*.part\n")
        anchor = run_stage(folder, "image", args.provider, image_request)
    else:
        print("Plan only. No API calls.")
        print(args.provider, still(args.provider, args.scene, args.aspect,
                                   "<provided URL>" if args.reference else None))
    if args.still_only:
        return
    request = animate(video, args.motion, args.aspect, args.seconds, args.resolution, anchor)
    if not args.execute:
        print(video, request)
        print("Audio:", "muted" if args.mute else "keep provider audio when available")
        return
    run_stage(folder, "video", video, request)
    from grade import finish
    finish(folder / "frame.png", folder / "raw.mp4", folder / "final.mp4", mute=args.mute)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, RuntimeError, StopIteration, IndexError,
            subprocess.CalledProcessError) as exc:
        detail = str(exc) if isinstance(exc, (ValueError, RuntimeError)) else type(exc).__name__
        if hasattr(exc, "code"):
            detail = f"HTTP {exc.code} from provider or media host"
        raise SystemExit(f"Stopped: {detail}. Keep the job directory to resume.") from None

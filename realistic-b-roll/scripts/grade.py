"""Match a single SDR shot to its still. Fit once to avoid flicker."""
import argparse
import json
from pathlib import Path
from statistics import mean
import subprocess

LEVELS = (2, *range(5, 100, 5), 98)
OUTPUT = ("scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,"
          "setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709")


def sample(path, filters=(), video=False):
    start = ["setpts=PTS-STARTPTS", "tpad=stop_mode=clone:stop_duration=0.5", "trim=start=0.5"] if video else []
    chain = ",".join([*start, *filters, "scale=96:96", "format=rgb24"])
    pixels = subprocess.check_output(["ffmpeg", "-nostdin", "-v", "error", "-filter_threads", "1",
                                      "-i", str(path), "-frames:v", "1", "-vf", chain,
                                      "-f", "rawvideo", "pipe:1"])
    if len(pixels) != 96 * 96 * 3:
        raise ValueError("Unable to sample the shot")
    return pixels


def levels(values):
    values = sorted(values)
    return [values[round((len(values)-1)*q/100)] / 255 for q in LEVELS]


def channels(pixels):
    return [levels(pixels[i::3]) for i in range(3)]


def curve(source, target):
    points = [(0, 0)]
    for x, y in zip(source, target):
        last_x, last_y = points[-1]
        if x > last_x + .01 and x < .99 and last_y < .998:
            delta = min(.045, max(-.045, y-x))
            points.append((x, min(.999, max(last_y+.001, x+delta))))
    points.append((1, 1))
    expression = "val"
    for (x, y), (u, v) in reversed(list(zip(points, points[1:]))):
        line = f"{255*y:.6f}+(val-{255*x:.6f})*{(v-y)/(u-x):.6f}"
        expression = f"if(lte(val,{255*u:.6f}),{line},{expression})"
    return expression


def color(source, target):
    a, b = channels(source), channels(target)
    if any(sum(band[-2]-band[1] for band in rgb) < .15 for rgb in [a, b]):
        return None
    errors = [abs(x-y) for s, t in zip(a, b) for x, y in zip(s, t)]
    if max(errors) > .25:
        return None
    if mean(errors) < .003:
        return []
    return ["lutrgb=" + ":".join(f"{key}='{curve(s, t)}'" for key, s, t in zip("rgb", a, b))]


def tone_stats(pixels):
    luma = [.2126*r + .7152*g + .0722*b for r, g, b in zip(*[pixels[i::3] for i in range(3)])]
    center = [luma[y*96+x] for y in range(12, 58) for x in range(24, 75)]
    return levels(luma), levels(center)[10]


def tone(video, base, target):
    ref, subject = tone_stats(target)
    raw, middle = tone_stats(sample(video, base, True))
    if min(raw[-2]-raw[0], ref[-2]-ref[0]) < .08 or max(abs(x-y) for x,y in zip(raw,ref)) > .20:
        return []

    def loss(values, center):
        if any(values[i] > max(raw[i], ref[i])+2/255 for i in (0, 1)):
            return float("inf")
        return (mean((x-y)**2 for x,y in zip(values,ref)) + .2*(center-subject)**2)*255**2

    # Rank on a luma approximation, then remeasure the best candidates in FFmpeg.
    candidates = []
    for c in range(850, 1151, 25):
        for b in range(-40, 41, 10):
            def adjust(x):
                return min(1, max(0, (x-.5)*c/1000+.5+b/1000))
            candidates.append((loss(list(map(adjust,raw)), adjust(middle)), c, b))
    best, result = loss(raw, middle), []
    for _, c, b in sorted(candidates)[:3]:
        candidate = f"eq=contrast={c/1000}:brightness={b/1000}:saturation=1"
        score = loss(*tone_stats(sample(video, [*base, candidate], True)))
        if score < best - .05:
            best, result = score, [candidate]
    return result


def probe(path):
    return json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries",
        "stream=codec_type,codec_name,duration,width,height,color_transfer:format=duration", "-of", "json", str(path)
    ]))


def finish(still, video, output, *, mute=False):
    if output.exists():
        raise FileExistsError(output)
    original = probe(video)
    stream = next(s for s in original["streams"] if s["codec_type"] == "video")
    if stream.get("color_transfer") in ("smpte2084", "arib-std-b67"):
        raise ValueError("Convert HDR to SDR before matching")
    target = sample(still)
    correction = color(sample(video, video=True), target)
    filters = [*(correction or []), OUTPUT]
    if correction is not None:
        filters.extend(tone(video, filters, target))
    print("RGB match:", bool(correction), "Tone match:", filters[-1].startswith("eq="))
    audio = next((s for s in original["streams"] if s["codec_type"] == "audio"), None)
    duration = float(stream.get("duration", original["format"]["duration"]))
    audio_args = ["-an"]
    expected = ["video"]
    if audio and not mute:
        expected.append("audio")
        audio_args = ["-map", "0:a:0"]
        if audio["codec_name"] == "aac":
            audio_args.extend(["-c:a", "copy"])
        else:
            audio_args.extend(["-c:a", "aac", "-b:a", "192k"])
        # Bound trailing audio without cutting video when the audio is shorter.
        audio_args.extend(["-t", str(duration)])
    partial = output.with_suffix(".partial.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-n", "-i", str(video),
                    "-map", "0:v:0", *audio_args, "-vf", ",".join(filters), "-c:v", "libx264",
                    "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(partial)],
                   check=True)
    info = probe(partial)
    kinds = [s["codec_type"] for s in info["streams"]]
    if kinds != expected or abs(float(info["streams"][0]["duration"]) - duration) > .25:
        raise ValueError("Check encoded streams and duration before using this shot")
    partial.rename(output)
    print("Ready:", output, info)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("still", "video", "output"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--mute", action="store_true", help="Remove audio from the finished clip")
    opts = parser.parse_args()
    finish(opts.still.resolve(), opts.video.resolve(), opts.output.resolve(), mute=opts.mute)

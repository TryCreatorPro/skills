"""Create a looping GIF from a short section of a local video."""
import argparse
import math
import subprocess
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("video", type=Path)
parser.add_argument("output", type=Path)
parser.add_argument("--start", type=float, default=0, help="Start time in seconds")
parser.add_argument("--duration", type=float, default=3, help="Clip length in seconds")
parser.add_argument("--width", type=int, default=640, help="Maximum width in pixels")
parser.add_argument("--fps", type=int, default=15)
args = parser.parse_args()
if not args.video.is_file() or args.output.suffix.lower() != ".gif":
    parser.error("Provide an existing video and a .gif output path")
if not math.isfinite(args.start) or args.start < 0 or not 0 < args.duration <= 60:
    parser.error("Start must be nonnegative and duration must be within (0, 60] seconds")
if not 1 <= args.width <= 1920 or not 1 <= args.fps <= 60:
    parser.error("Use a width of 1–1920 and a frame rate of 1–60")
filters = (
    f"fps={args.fps},scale='min(iw,{args.width})':-1:flags=lanczos,"
    "split[a][b];[a]palettegen=stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=3"
)
subprocess.run([
    "ffmpeg", "-nostdin", "-v", "error", "-n", "-ss", str(args.start),
    "-t", str(args.duration), "-i", str(args.video.resolve()), "-an",
    "-vf", filters, "-loop", "0", "-abort_on", "empty_output", str(args.output.resolve()),
], check=True)
print(f"{args.output} ({args.output.stat().st_size:,} bytes)")

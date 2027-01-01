import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parents[1] / "animated-captions" / "scripts"
sys.path.insert(0, str(SCRIPTS))
import captions
import layout
import speech
from render import Strip, probe

sys.path.pop(0)

ROWS = [
    {"text": "Keep", "start": 0, "end": 0.28},
    {"text": "going!", "start": 0.3, "end": 0.65},
]


def options(*args):
    with patch.object(sys, "argv", ["captions", "clip.mp4", "--out", "out", *args]):
        return captions.parse()


class Captions(unittest.TestCase):
    def test_timing(self):
        words = layout.normalize(
            ROWS + [{"text": "Again", "start": 1.2, "end": 2}], 1.6
        )
        lines = list(layout.group(words, lambda _: True))
        self.assertEqual(
            [layout.join(line) for line in lines], ["Keep going!", "Again"]
        )
        self.assertIn("00:00:01,200 --> 00:00:01,600", layout.srt(lines))
        self.assertEqual(words[0].end, 0.3)
        for rows in [[], ROWS[::-1], [dict(ROWS[0], start=-1)]]:
            with self.assertRaises(ValueError):
                layout.normalize(rows, 2)

    def test_fonts(self):
        words = layout.normalize(ROWS, 1)
        for font in layout.FONTS:
            strip = Strip(options("--font", font, "--mode", "highlight"), 720, 1280)
            a, b = [strip.paint(words, i) for i in range(2)]
            self.assertEqual(a.getchannel("A").tobytes(), b.getchannel("A").tobytes())
            self.assertNotEqual(a.tobytes(), b.tobytes())
        strip = Strip(
            options("--font", "oswald", "--weight", "650", "--mode", "word"), 720, 1280
        )
        self.assertEqual(len(strip.layout(words)), 2)
        self.assertEqual(len(list(layout.group(words, lambda _: False))), 2)

    def test_fal_cache(self):
        with (
            tempfile.TemporaryDirectory() as d,
            patch.dict("os.environ", FAL_KEY="test"),
            patch.object(speech, "audio_clip", return_value=b"test"),
            patch.object(speech, "request", return_value={"words": ROWS}) as send,
        ):
            folder = Path(d)
            video = folder / "video"
            video.write_bytes(b"test")
            script = folder / "script"
            script.write_text("Keep going!")
            args = options("--provider", "fal", "--script", str(script))
            for _ in range(2):
                self.assertEqual(len(captions.get_words(args, video, folder, 1)), 2)
            send.assert_called_once()
            self.assertTrue(send.call_args.args[1].endswith("/forced-alignment"))
            script.write_text("Different")
            with self.assertRaises(ValueError):
                captions.get_words(args, video, folder, 1)

    def test_poyo_resume(self):
        with (
            tempfile.TemporaryDirectory() as d,
            patch.object(
                speech,
                "request",
                side_effect=[
                    {
                        "data": {
                            "status": "finished",
                            "output": {"transcript_url": "https://example.com/result"},
                        }
                    },
                    {"words": ROWS},
                ],
            ) as send,
        ):
            checkpoint = Path(d) / "task.json"
            checkpoint.write_text('"task-1"')
            self.assertEqual(speech.poyo(b"", {}, "test", checkpoint), ROWS)
            self.assertTrue(all(c.args[0] == "GET" for c in send.call_args_list))
            self.assertNotIn("headers", send.call_args.kwargs)

    def test_cli(self):
        with tempfile.TemporaryDirectory() as d:
            directory = Path(d)
            video = directory / "clip.mp4"
            subprocess.run(
                [
                    "ffmpeg",
                    "-v",
                    "error",
                    "-f",
                    "lavfi",
                    "-i",
                    "color=s=320x240:d=1",
                    "-f",
                    "lavfi",
                    "-i",
                    "sine=d=1",
                    "-c:a",
                    "aac",
                    str(video),
                ],
                check=True,
            )
            words = directory / "in.json"
            words.write_text(json.dumps(ROWS))
            out = directory / "result"
            cmd = [
                sys.executable,
                str(SCRIPTS / "captions.py"),
                str(video),
                "--out",
                str(out),
                "--words",
                str(words),
                "--mode",
                "pop",
                "--box",
                "#000000",
            ]
            subprocess.check_output(cmd)
            self.assertFalse(out.exists())
            subprocess.check_output(cmd + ["--execute"])
            self.assertEqual(probe(out / "captioned.mp4"), probe(video))
            self.assertIn("Keep going!", (out / "captioned.srt").read_text())

            def frame(at):
                return subprocess.check_output(
                    [
                        "ffmpeg",
                        "-v",
                        "error",
                        "-ss",
                        at,
                        "-i",
                        str(out / "captioned.mp4"),
                        "-frames:v",
                        "1",
                        "-pix_fmt",
                        "gray",
                        "-f",
                        "rawvideo",
                        "-",
                    ]
                )

            self.assertGreater(max(frame("0.4")), 150)
            self.assertLess(max(frame("0.9")), 15)

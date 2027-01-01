import json
import subprocess
import sys
import tempfile
import unittest
from fractions import Fraction
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "cut-silence" / "scripts"
sys.path.insert(0, str(SCRIPTS))
import cut

sys.path.pop(0)


class CutTest(unittest.TestCase):
    def test_margins(self):
        gaps = [(0, 0.5), (1.0, 2.0), (2.5, 3.0)]
        self.assertEqual(
            list(cut.plan(gaps, Fraction(25), 75, 0.12, [], True)),
            [(0, 9), (28, 47), (66, 75)],
        )
        self.assertEqual(
            list(cut.plan(gaps, Fraction(25), 75, 0.12, [], False)), [(28, 47)]
        )
        protected = [{"text": "soft", "start": 1.2, "end": 1.4}]
        self.assertEqual(
            list(cut.plan(gaps, Fraction(25), 75, 0.12, protected, False)), []
        )
        with self.assertRaises(ValueError):
            list(cut.plan([(0, 3)], Fraction(25), 75, 0.12, [], True))

    def test_actual_media(self):
        for rate in ["24", "30000/1001", "60"]:
            with self.subTest(rate=rate), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                clip = root / "my clip.mp4"
                out = root / "result"
                timed = root / "words.json"
                timed.write_text(
                    json.dumps([{"text": "after", "start": 2.1, "end": 2.25}])
                )
                subprocess.run(
                    [
                        "ffmpeg",
                        "-v",
                        "error",
                        "-f",
                        "lavfi",
                        "-i",
                        f"testsrc2=s=120x80:r={rate}:d=3",
                        "-f",
                        "lavfi",
                        "-i",
                        "sine=d=3",
                        "-af",
                        "volume=0:enable='between(t,0.5,1.2)+between(t,1.6,2.0)'",
                        "-c:a",
                        "aac",
                        str(clip),
                    ],
                    check=True,
                )
                cmd = [
                    sys.executable,
                    str(SCRIPTS / "cut.py"),
                    str(clip),
                    "--words",
                    str(timed),
                    "--pace",
                    "snappy",
                    "--out",
                    str(out),
                ]
                self.assertIn("2 cuts", subprocess.check_output(cmd, text=True))
                self.assertFalse(out.exists())
                subprocess.check_output(cmd + ["--skip", "2", "--execute"])
                changes = json.loads((out / "cuts.json").read_text())
                self.assertEqual(len(changes), 1)
                delta = changes[0]["end"] - changes[0]["start"]
                self.assertTrue(0.40 < delta < 0.6)
                self.assertAlmostEqual(
                    json.loads((out / "words.json").read_text())[0]["start"],
                    2.1 - delta,
                    places=5,
                )
                fps, length, audio = cut.probe(out / "trimmed.mp4")
                self.assertAlmostEqual(float(audio), length, delta=0.005)
                self.assertEqual(fps, Fraction(rate))
                self.assertAlmostEqual(length, cut.probe(clip)[1] - delta, places=4)
                self.assertNotEqual(
                    subprocess.run(
                        cmd + ["--execute"], capture_output=True, check=False
                    ).returncode,
                    0,
                )
                self.assertIn(
                    "No cuts",
                    subprocess.check_output(cmd + ["--skip", "1", "2"], text=True),
                )

    def test_edge_cuts(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            clip = root / "padded.mp4"
            subprocess.run(
                [
                    "ffmpeg",
                    "-v",
                    "error",
                    "-f",
                    "lavfi",
                    "-i",
                    "color=d=3",
                    "-f",
                    "lavfi",
                    "-i",
                    "sine=d=1",
                    "-af",
                    "adelay=1000,apad=pad_dur=1",
                    "-c:a",
                    "aac",
                    str(clip),
                ],
                check=True,
            )
            cmd = [sys.executable, str(SCRIPTS / "cut.py"), str(clip)]
            self.assertIn(
                "No cuts", subprocess.check_output(cmd + ["--keep-edges"], text=True)
            )
            self.assertIn(
                "2 cuts",
                subprocess.check_output(
                    cmd + ["--out", str(root / "out"), "--execute"], text=True
                ),
            )
            self.assertTrue(1.2 < cut.probe(root / "out" / "trimmed.mp4")[1] < 1.4)

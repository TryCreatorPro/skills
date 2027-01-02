import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "youtube-thumbnails" / "scripts"))
import art
import finish
import frames

sys.path.pop(0)


class Thumbnails(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.out = Path(tmp.name) / "art"
        self.ref = ROOT / "examples/youtube-thumbnails/source.jpg"
        self.cli = [
            "art",
            str(self.ref),
            "--scene",
            "A delighted chef",
            "--out",
            str(self.out),
        ]

    def test_plan_is_local(self):
        with patch.object(sys, "argv", self.cli), patch.object(art, "upload") as upload:
            art.main()
            upload.assert_not_called()
            self.assertFalse(self.out.exists())

    def test_reuse_and_providers(self):
        for name, field in [
            ("fal", "image_urls"),
            ("kie", "image_input"),
            ("poyo", "image_urls"),
        ]:
            fields = art.fields(name, "prompt", ["image"], "16:9", "2K")
            self.assertEqual(fields[field], ["image"])
            self.assertEqual(fields.get("size", fields.get("aspect_ratio")), "16:9")
        with (
            patch.object(sys, "argv", self.cli + ["--execute"]),
            patch.dict(art.CLIENTS, {"fal": unittest.mock.Mock()}) as clients,
            patch.object(art, "export") as export,
        ):
            client = clients["fal"].return_value
            client.submit.return_value = "one"
            export.side_effect = lambda url, path, ratio: path.touch()
            art.main()
            art.main()
            client.submit.assert_called_once()
            self.assertEqual(
                client.submit.call_args.args[0], "google/nano-banana-2.1/edit"
            )
            self.assertIn("A delighted chef", client.submit.call_args.args[1]["prompt"])

    def test_concept_and_gaze_affect_job_reuse(self):
        with (
            patch.object(sys, "argv", self.cli + ["--execute"]),
            patch.dict(art.CLIENTS, {"fal": unittest.mock.Mock()}) as clients,
            patch.object(art, "export"),
        ):
            client = clients["fal"].return_value
            client.submit.return_value = "one"
            art.main()
            self.assertEqual(
                client.submit.call_args.args[1]["prompt"],
                art.art_prompt("A delighted chef", "bottom", "camera", "reaction"),
            )
            for flag, value in [
                ("--space", "left"),
                ("--gaze", "faceless"),
                ("--gaze", "subject"),
                ("--concept", "contrast"),
                ("--concept", "clue"),
            ]:
                with (
                    patch.object(sys, "argv", self.cli + [flag, value, "--execute"]),
                    self.assertRaises(ValueError),
                ):
                    art.main()
            client.submit.assert_called_once()

    def test_exports(self):
        finish.finish(self.ref, self.out, ["FEEDS|4?!", "JUST|$3?!", ""])
        for i in range(1, 4):
            path = self.out / f"{i:02}.jpg"
            with Image.open(path) as img:
                self.assertEqual(img.size, (1920, 1080))
            self.assertLess(path.stat().st_size, 2_000_000)
        with Image.open(self.out / "preview.jpg") as preview:
            self.assertEqual(preview.size, (320, 556))
        with Image.open(self.out / "tiny.jpg") as tiny:
            self.assertEqual(tiny.size, (120, 210))
        with self.assertRaises(ValueError):
            finish.render(Image.new("RGB", (80, 45)), "X" * 100)

    def test_center_and_callouts(self):
        base = Image.new("RGB", (1920, 1080), "#444444")
        bare = finish.render(base, "")
        self.assertEqual(bare.tobytes(), base.tobytes())
        marked = finish.render(
            base, "FEEDS FOUR?!", tags=["14,24,$3"], arrows=[[24, 26, 33, 29, 29, 52]]
        )
        self.assertEqual(
            marked.crop((730, 100, 1190, 650)).tobytes(),
            base.crop((730, 100, 1190, 650)).tobytes(),
        )
        self.assertEqual(marked.getpixel((557, 561)), (255, 255, 255))
        self.assertGreater(marked.crop((150, 180, 400, 300)).getextrema()[0][1], 200)
        self.assertLessEqual(
            marked.crop((1600, 900, 1920, 1080)).getextrema()[0][1], 68
        )
        with self.assertRaises(ValueError):
            finish.render(base, "", notes=["101,5,test"])
        for space in ("left", "top", "right"):
            self.assertNotEqual(
                finish.render(base, "Dinner", space).tobytes(), base.tobytes()
            )

    def test_visible_headline_is_centered_even_next_to_duration(self):
        base = Image.new("RGB", (1920, 1080))
        for space in ("top", "bottom"):
            for hook in ("$3", "FEEDS FOUR?!", "DINNER FOR $3"):
                with self.subTest(space=space, hook=hook):
                    frame = finish.render(base, hook, space)
                    left, _, right, _ = (
                        frame.getchannel("R")
                        .point(lambda pixel: 255 if pixel > 128 else 0)
                        .getbbox()
                    )
                    self.assertAlmostEqual((left + right) / 2, frame.width / 2, delta=1)
                    if space == "bottom":
                        self.assertLessEqual(right, 1570)

    def test_video(self):
        frames.sample(
            ROOT / "examples/animated-captions/demo.mp4", self.out, times=[0.2, 1.5]
        )
        self.assertTrue((self.out / "sheet.jpg").exists())
        self.assertEqual(len(list(self.out.glob("frame-*.jpg"))), 2)

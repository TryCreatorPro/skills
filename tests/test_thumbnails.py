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
            "A shocked gamer",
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
            self.assertIn("A shocked gamer", client.submit.call_args.args[1]["prompt"])

    def test_exports(self):
        finish.finish(self.ref, self.out, ["MY OLD|SAVE?!", "IT STILL|WORKS?!", ""])
        for i in range(1, 4):
            path = self.out / f"{i:02}.jpg"
            with Image.open(path) as img:
                self.assertEqual(img.size, (1920, 1080))
            self.assertLess(path.stat().st_size, 2_000_000)
        with Image.open(self.out / "preview.jpg") as preview:
            self.assertEqual(preview.size, (320, 556))
        with self.assertRaises(ValueError):
            finish.render(Image.new("RGB", (80, 45)), "X" * 100)

    def test_video(self):
        frames.sample(
            ROOT / "examples/animated-captions/demo.mp4", self.out, times=[0.2, 1.5]
        )
        self.assertTrue((self.out / "sheet.jpg").exists())
        self.assertEqual(len(list(self.out.glob("frame-*.jpg"))), 2)

import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "product-photos" / "scripts"))
import shoot

sys.path.pop(0)


class ProductPhotos(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.out = Path(tmp.name) / "photos"
        self.photo = Path(tmp.name) / "front.png"
        Image.new("RGB", (128, 128)).save(self.photo)
        self.args = [
            "shoot",
            str(self.photo),
            "--product",
            "Travel cup",
            "--out",
            str(self.out),
            "--provider",
            "poyo",
        ]
        self.stream = io.StringIO()

    def invoke(self, *options):
        with (
            contextlib.redirect_stdout(self.stream),
            patch.object(sys, "argv", [*self.args, *options]),
        ):
            shoot.main()

    def test_phone_orientation(self):
        im = Image.new("RGB", (80, 120))
        exif = Image.Exif()
        exif[274] = 6
        exif[270] = "private"
        im.save(self.photo, format="JPEG", exif=exif)
        mime, raw = shoot.source(self.photo)
        self.assertEqual(mime, "image/jpeg")
        with Image.open(io.BytesIO(raw)) as result:
            self.assertEqual(result.size, (120, 80))
            self.assertFalse(result.getexif())

    def test_plan(self):
        with patch.dict("os.environ", {}, clear=True):
            self.invoke("--shot", "hero", "--shot", "detail")
        self.assertFalse(self.out.exists())
        self.assertIn("2 new paid", self.stream.getvalue())
        self.assertIn("silhouette", self.stream.getvalue())

    def test_galleries(self):
        for gallery, count, ratio in [("apparel", 6, "4:5"), ("product", 5, "1:1")]:
            with (
                self.subTest(gallery=gallery),
                patch.dict("os.environ", {}, clear=True),
            ):
                self.stream = io.StringIO()
                self.invoke("--gallery", gallery)
                plan = self.stream.getvalue()
                self.assertIn(f"{count} new paid", plan)
                self.assertIn(f"| {ratio} |", plan)
                self.assertEqual(plan.count("No people or hands."), 5)
                self.assertEqual("on-model only." in plan, gallery == "apparel")
                self.assertFalse(self.out.exists())

    def test_mapping(self):
        refs = ["one", "two"]
        for provider, model, field in [
            ("fal", "google/nano-banana-2.1/edit", "image_urls"),
            ("poyo", "nano-banana-2.1", "image_urls"),
            ("kie", "nano-banana-2-1", "image_input"),
        ]:
            params = shoot.fields(provider, "test", refs, "4:5", "2K")
            self.assertEqual(shoot.MODELS[provider], model)
            self.assertEqual(params[field], refs)
            self.assertEqual(
                params["size" if provider == "poyo" else "aspect_ratio"], "4:5"
            )
            self.assertEqual(params["resolution"], "2K")
        self.assertNotIn(
            "output_format", shoot.fields("poyo", "test", refs, "1:1", "1K")
        )

    def test_interrupt(self):
        with (
            patch.dict("os.environ", POYO_API_KEY="fake"),
            patch.object(shoot, "upload", return_value="https://example.org/a"),
            patch.object(
                shoot.CLIENTS["poyo"], "submit", side_effect=TimeoutError
            ) as send,
        ):
            with self.assertRaises(TimeoutError):
                self.invoke("--execute")
            with self.assertRaisesRegex(ValueError, "unknown"):
                self.invoke("--execute")
            send.assert_called_once()

    def test_resume(self):
        with (
            patch.dict("os.environ", POYO_API_KEY="fake"),
            patch.object(
                shoot, "upload", return_value="https://example.org/a"
            ) as upload,
            patch.object(shoot.CLIENTS["poyo"], "submit", return_value="abc") as send,
            patch.object(
                shoot.CLIENTS["poyo"],
                "wait",
                side_effect=[TimeoutError, "https://example.org/b"],
            ),
            patch.object(shoot.requests, "get") as get,
        ):
            response = get.return_value.__enter__.return_value
            response.status_code = 200
            response.iter_content.return_value = [self.photo.read_bytes()]
            with self.assertRaises(TimeoutError):
                self.invoke("--execute")
            self.invoke("--execute")
            self.invoke("--execute")
            upload.assert_called_once()
            send.assert_called_once()
            with Image.open(self.out / "hero.jpg") as im:
                self.assertEqual(im.format, "JPEG")
            with self.assertRaisesRegex(ValueError, "fresh"):
                self.invoke("--artwork", "--execute")

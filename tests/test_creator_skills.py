import json
import sys
import tempfile
import unittest
from argparse import Namespace
from pathlib import Path
from unittest.mock import patch

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [
    str(ROOT / name / "scripts") for name in ("slideshow", "analyze-viral-video")
]
import review
import slide_captions

import slideshow

del sys.path[:2]


class Skills(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.photo = self.root / "source.jpg"
        Image.new("RGB", (360, 450), "#344650").save(self.photo)
        self.args = Namespace(
            deck=self.root / "plan.json",
            out=self.root / "out",
            execute=True,
            provider="fal",
        )

    def plan(self, rows, **settings):
        self.args.deck.write_text(json.dumps(dict(slides=rows, **settings)))
        slideshow.run(self.args)

    def test_offline(self):
        rows = [
            {"caption": "Show the first frame.", "photo": "source.jpg"},
            {
                "caption": "Finish with the proof.",
                "photo": "source.jpg",
                "position": "bottom",
            },
        ]
        with patch.dict(slideshow.CLIENTS, {}, clear=True):
            self.plan(rows, ratio="9:16")
        with Image.open(self.args.out / "slides/01.jpg") as image:
            self.assertEqual(image.size, (1080, 1920))
            self.assertGreater(image.crop((0, 0, 1080, 600)).getextrema()[0][1], 200)
        self.assertEqual(len(list((self.args.out / "slides").glob("*.jpg"))), 2)

    def test_preview_and_resume(self):
        rows = [
            {"caption": "Try this.", "shot": "A bowl"},
            {"caption": "Make the change.", "shot": "A hand"},
        ]
        with (
            patch.dict(slideshow.CLIENTS, {"fal": unittest.mock.Mock()}) as clients,
            patch.object(slideshow, "export") as download,
        ):
            client = clients["fal"].return_value
            client.submit.return_value = "task"
            download.side_effect = lambda url, path, ratio: path.write_bytes(
                self.photo.read_bytes()
            )
            self.args.execute = False
            self.plan(rows)
            client.submit.assert_not_called()
            self.args.execute = True
            self.plan(rows)
            rows[0]["caption"] = "A different title."
            self.plan(rows)
            self.assertEqual(client.submit.call_count, 2)
            a, b = client.submit.call_args_list
            self.assertNotIn("image_urls", a.args[1])
            self.assertTrue(b.args[0].endswith("/edit"))
            self.assertEqual(len(b.args[1]["image_urls"]), 1)

    def test_invalid_last_caption_before_request(self):
        with (
            patch.dict(slideshow.CLIENTS, {}, clear=True),
            self.assertRaises(ValueError),
        ):
            self.plan(
                [
                    {"caption": "Good", "shot": "one"},
                    {"caption": "X" * 200, "shot": "two"},
                ]
            )

    def test_examples(self):
        for plan in (ROOT / "examples/slideshow").glob("*/deck.json"):
            deck = json.loads(plan.read_text())
            self.assertEqual(len(set(deck["hooks"])), 3)
            self.assertEqual(len(deck["slides"]), 5)
            for i, row in enumerate(deck["slides"], 1):
                with Image.open(plan.with_name(f"{i:02}.jpg")) as im:
                    self.assertEqual(im.size, (1080, 1350))
                self.assertLessEqual(
                    len(slide_captions.layout(row["caption"], 1080, 1350, i == 1)[-1]),
                    4,
                )

    def test_review(self):
        for val, expected in [([0] * 5, 0), ([4, 2, 2, 4, 2], 56), ([5] * 5, 100)]:
            self.assertEqual(
                review.score(dict(zip(review.WEIGHTS, val, strict=True))), expected
            )
        with self.assertRaises(ValueError):
            review.score({"hook": 7})
        for seconds in [0.2, 12.96, 180]:
            points = review.times(seconds)
            self.assertEqual(points[0], 0)
            self.assertTrue(seconds - 0.5 <= points[-1] < seconds)
        review.review(
            ROOT / "examples/animated-captions/demo.mp4", self.args.out, [0, 6.5, 12.5]
        )
        report = json.loads((self.args.out / "timeline.json").read_text())
        self.assertTrue(report["audio"])
        self.assertEqual(len(report["frames"]), 3)
        self.assertTrue((self.args.out / "sheet-01.jpg").exists())

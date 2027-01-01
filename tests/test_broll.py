import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "realistic-b-roll" / "scripts"
sys.path.insert(0, str(SCRIPTS))
import broll
import grade
import providers
from models import still, animate

URL = "https://example.org/frame.png"


class Workflow(unittest.TestCase):
    def test_providers(self):
        for name, client in providers.CLIENTS.items():
            with self.subTest(name=name), patch.dict(os.environ, {client.keys[0]: "fake"}):
                image, params = still(name, "shot", "9:16", URL)
                self.assertEqual(params["image_input" if name == "kie" else "image_urls"], [URL])
                self.assertEqual(params["size" if name == "poyo" else "aspect_ratio"], "9:16")
                self.assertEqual(image, {"fal": "fal-ai/nano-banana-pro/edit",
                    "poyo": "nano-banana-pro-edit", "kie": "nano-banana-pro"}[name])
                video, fields = animate(name, "steam", "9:16", 4, "720p", URL)
                field = {"fal": "image_url", "poyo": "image_urls", "kie": "first_frame_url"}[name]
                self.assertEqual(fields[field], [URL] if name == "poyo" else URL)
                self.assertEqual(fields["duration"], 4)
                job = client()
                for kind, model, inputs in (("image", image, params), ("video", video, fields)):
                    replies = {
                        "fal": [{"request_id":"abc"}, {"status":"IN_QUEUE"}, {"status":"COMPLETED"},
                                {"video":{"url":URL}, "images":[{"url":URL}]}],
                        "kie": [{"data":{"taskId":"abc"}}, {"data":{"state":"generating"}},
                                {"data":{"state":"success", "resultJson":json.dumps({"resultUrls":[URL]})}}],
                        "poyo": [{"data":{"task_id":"abc"}}, {"data":{"status":"running"}},
                                 {"data":{"status":"finished","files":[{"file_url":URL}]}}],
                    }
                    with patch.object(job, "api", side_effect=replies[name]) as api, patch("time.sleep"):
                        task = job.submit(model, inputs)
                        self.assertEqual(job.wait(model, task, kind), URL)
                        if name == "fal":
                            self.assertEqual(api.call_args_list[0].args, ("/"+model, inputs))
                            self.assertEqual(api.call_args.args[0], "/"+"/".join(model.split("/")[:2])+"/requests/abc")
                        else:
                            self.assertEqual(api.call_args_list[0].args[1], {"model":model, "input":inputs})

    def test_interruption(self):
        with tempfile.TemporaryDirectory() as d, patch.dict(os.environ, {"POYO_API_KEY":"fake"}):
            folder = Path(d)
            request = still("poyo", "pot", "16:9")
            with patch.object(providers.Poyo, "submit", return_value="job") as submit, \
                 patch.object(providers.Poyo, "poll", side_effect=[TimeoutError(),
                     HTTPError(URL, 429, "slow down", {}, None), RuntimeError(), URL]), patch("time.sleep") as sleep:
                with self.assertRaises(RuntimeError):
                    broll.run_stage(folder, "image", "poyo", request)
                self.assertEqual([call.args[0] for call in sleep.call_args_list], [30, 60])
                (folder/"frame.png").touch()
                self.assertEqual(broll.run_stage(folder, "image", "poyo", request), URL)
                with self.assertRaises(ValueError):
                    broll.run_stage(folder, "image", "poyo", still("poyo","different","16:9"))
                submit.assert_called_once()

    def test_plan(self):
        for provider in providers.CLIENTS:
            plan = subprocess.check_output([sys.executable, str(SCRIPTS/"broll.py"),
                "--provider", provider, "--scene","pot","--motion","steam","--out","unused",
                "--reference", URL], env={"PATH":os.environ["PATH"]}, text=True)
            self.assertNotIn(URL,plan)
            self.assertIn("Plan only", plan)

    def test_grade(self):
        self.assertIsNone(grade.color(bytes(96*96*3), bytes(96*96*3)))
        with tempfile.TemporaryDirectory() as d:
            folder = Path(d)
            still, raw, final = [folder/name for name in ("frame.png","raw.mp4","final.mp4")]
            def ffmpeg(*args):
                subprocess.run(["ffmpeg", "-v","error", *args], check=True)
            ffmpeg("-f","lavfi","-i","gradients=size=320x180:c0=0x162743:c1=0xddddaa:seed=123",
                   "-frames:v","1",str(still))
            ffmpeg("-loop","1","-i",str(still),"-f","lavfi","-i","sine=frequency=440","-t","1",
                   "-vf","colorbalance=rm=.08:bm=-.06","-pix_fmt","yuv420p",str(raw))
            grade.finish(still, raw, final)
            def tracks(path):
                return [s["codec_name"] for s in grade.probe(path)["streams"]]
            self.assertEqual(tracks(final), ["h264", "aac"])
            def audio(path):
                return subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(path),
                                                "-map", "0:a:0", "-f", "s16le", "-"])
            self.assertEqual(audio(raw), audio(final))
            muted = folder / "muted.mp4"
            grade.finish(still, raw, muted, mute=True)
            self.assertEqual(tracks(muted), ["h264"])
            silent = folder / "silent.mp4"
            grade.finish(still, muted, silent)
            self.assertEqual(tracks(silent), ["h264"])
            ref = grade.channels(grade.sample(still))
            def distance(path):
                bands = grade.channels(grade.sample(path,video=True))
                return sum(abs(x-y) for a,b in zip(ref,bands) for x,y in zip(a,b))
            self.assertLess(distance(final),distance(raw))
            with self.assertRaises(FileExistsError):
                grade.finish(still,raw,final)

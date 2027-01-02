"""Small direct API clients. Only the selected API host receives the credential."""

import json
import os
import re
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def https(url):
    parts = urlsplit(url)
    if parts.scheme != "https" or not parts.hostname or parts.username is not None:
        raise ValueError("Expected an HTTPS media URL")
    return url


class Jobs:
    scheme = "Bearer"

    def __init__(self):
        self.key = next((os.environ[k] for k in self.keys if os.getenv(k)), None)
        if not self.key:
            raise ValueError(f"Set {self.keys[0]} in the environment")

    def api(self, path, body=None):
        headers = {
            "Authorization": f"{self.scheme} {self.key}",
            "Content-Type": "application/json",
        }
        data = json.dumps(body).encode() if body is not None else None
        request = Request(self.host + path, data=data, headers=headers)
        with build_opener(NoRedirect).open(request, timeout=60) as response:
            payload = json.load(response)
        if payload.get("code", 200) not in (0, 200):
            raise RuntimeError(
                "Request rejected. Check your provider dashboard and balance."
            )
        return payload

    def submit(self, model, fields):
        data = self.api(self.create, {"model": model, "input": fields})["data"]
        return data[self.id_key]

    def wait(self, model, task, kind):
        if not re.fullmatch(r"[A-Za-z0-9_-]+", task):
            raise ValueError("Unexpected job ID")
        deadline = time.monotonic() + 1800
        delay = 15
        while time.monotonic() < deadline:
            try:
                url = self.poll(model, task, kind)
            except (URLError, TimeoutError) as exc:
                if isinstance(exc, HTTPError) and exc.code not in (
                    408,
                    429,
                    500,
                    502,
                    503,
                    504,
                ):
                    raise
                delay = min(delay * 2, 120)
                time.sleep(delay)
                continue
            delay = 15
            if url:
                return https(url)
            time.sleep(delay)
        raise TimeoutError("Still pending. Resume in the same output directory.")


class Poyo(Jobs):
    keys = ("POYO_API_KEY", "POYO_KEY")
    host = "https://api.poyo.ai"
    create = "/api/generate/submit"
    id_key = "task_id"

    def poll(self, model, task, kind):
        data = self.api("/api/generate/status/" + task)["data"]
        if data["status"] == "finished":
            return next(
                f["file_url"] for f in data["files"] if f.get("file_type", kind) == kind
            )
        if data["status"] not in (
            "running",
            "not_started",
            "pending",
            "processing",
            "queued",
        ):
            raise RuntimeError(
                "PoYo job unsuccessful. Check the task in your dashboard."
            )


class Kie(Jobs):
    keys = ("KIE_API_KEY", "KIE_KEY")
    host = "https://api.kie.ai"
    create = "/api/v1/jobs/createTask"
    id_key = "taskId"

    def poll(self, model, task, kind):
        data = self.api("/api/v1/jobs/recordInfo?taskId=" + task)["data"]
        if data["state"] == "success":
            return json.loads(data["resultJson"])["resultUrls"][0]
        if data["state"] not in (
            "waiting",
            "queuing",
            "generating",
            "queued",
            "running",
        ):
            raise RuntimeError(
                "Kie job unsuccessful. Check the task in your dashboard."
            )


class Fal(Jobs):
    keys = ("FAL_KEY", "FAL_API_KEY")
    host = "https://queue.fal.run"
    scheme = "Key"

    def submit(self, model, fields):
        return self.api("/" + model, fields)["request_id"]

    def poll(self, model, task, kind):
        path = "/" + "/".join(model.split("/")[:2]) + "/requests/" + task
        data = self.api(path + "/status")
        if data.get("error") or data["status"] not in (
            "COMPLETED",
            "IN_QUEUE",
            "IN_PROGRESS",
        ):
            raise RuntimeError("fal job unsuccessful. Check your queue.")
        if data["status"] == "COMPLETED":
            result = self.api(path)
            return (result["images"][0] if kind == "image" else result["video"])["url"]


CLIENTS = {"fal": Fal, "kie": Kie, "poyo": Poyo}

"""Return timed words, keeping the original video on disk."""

import base64
import json
import os
import re
import subprocess
import time
from urllib.parse import urlsplit

import requests


def audio_clip(video):
    return subprocess.check_output(
        [
            "ffmpeg",
            "-nostdin",
            "-v",
            "error",
            "-i",
            str(video),
            "-map",
            "0:a:0",
            "-ac",
            "1",
            "-ar",
            "16000",
            "-b:a",
            "64k",
            "-f",
            "mp3",
            "pipe:1",
        ]
    )


def save(path, value):
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")
    temp.replace(path)


def request(method, url, **kwargs):
    result = requests.request(
        method, url, timeout=(15, 240), allow_redirects=False, **kwargs
    )
    if not 200 <= result.status_code < 300:
        raise RuntimeError(
            f"{urlsplit(url).hostname} returned HTTP {result.status_code}"
        )
    return result.json()


def poyo(audio, options, key, checkpoint):
    host = "https://api.poyo.ai/api/"
    headers = {"Authorization": "Bearer " + key}
    if not checkpoint.exists():
        upload = request(
            "POST",
            host + "common/upload/stream",
            headers=headers,
            files={"file": ("speech.mp3", audio, "audio/mpeg")},
        )
        options["audio_url"] = upload["data"]["file_url"]
        # Mark the attempt before submitting so timeouts never silently bill twice.
        checkpoint.touch(exist_ok=False)
        response = request(
            "POST",
            host + "generate/submit",
            headers=headers,
            json={"model": "elevenlabs-scribe-v2", "input": options},
        )
        save(checkpoint, response["data"]["task_id"])
    task = json.loads(checkpoint.read_text() or '""')
    if not re.fullmatch(r"[\w-]+", task):
        raise ValueError(
            "Unknown submission status. Check the PoYo dashboard before retrying."
        )
    for _ in range(120):
        data = request("GET", host + "generate/status/" + task, headers=headers)["data"]
        if data["status"] == "failed":
            raise RuntimeError(
                "PoYo transcription failed. Check the provider dashboard."
            )
        if data["status"] == "finished":
            output = data["output"]
            if "words" in output:
                return output["words"]
            url = output["transcript_url"]
            if urlsplit(url).scheme != "https":
                raise ValueError("Expected an HTTPS transcript URL")
            return request("GET", url)["words"]
        time.sleep(12)
    raise TimeoutError("PoYo still processing. Resume with the same folder.")


def transcribe(video, folder, provider, language, script):
    if provider == "local":
        try:
            from faster_whisper import WhisperModel
        except ImportError:
            raise ValueError("Install faster-whisper for local transcription") from None
        model = WhisperModel("base", device="cpu", compute_type="int8")
        import numpy as np

        pcm = subprocess.check_output(
            [
                "ffmpeg",
                "-v",
                "error",
                "-nostdin",
                "-i",
                str(video),
                "-map",
                "0:a:0",
                "-ac",
                "1",
                "-ar",
                "16000",
                "-f",
                "f32le",
                "-",
            ]
        )
        segments, _ = model.transcribe(
            np.frombuffer(pcm, dtype="<f4"), language=language, word_timestamps=True
        )
        return [
            {"text": w.word.strip(), "start": w.start, "end": w.end}
            for segment in segments
            for w in segment.words
        ]
    key = (
        (os.getenv("FAL_KEY") or os.getenv("FAL_API_KEY"))
        if provider == "fal"
        else os.getenv("POYO_API_KEY")
    )
    if not key:
        raise ValueError("Set FAL_KEY or POYO_API_KEY for the selected provider")
    audio = audio_clip(video)
    if len(audio) > 30_000_000:
        raise ValueError(
            "Audio exceeds 30 MB. Use local transcription or split the input."
        )
    options = {"diarize": False, "tag_audio_events": False}
    if language:
        options["language_code"] = language
    if provider == "poyo":
        return poyo(audio, options, key, folder / "task.json")
    endpoint = "speech-to-text/scribe-v2"
    if script:
        endpoint = "forced-alignment"
        options = {"text": script}
    options["audio_url"] = "data:audio/mpeg;base64," + base64.b64encode(audio).decode()
    marker = folder / "fal.pending"
    if marker.exists():
        raise RuntimeError(
            "Check the previous fal request before starting a new transcription."
        )
    marker.touch(exist_ok=False)
    result = request(
        "POST",
        "https://fal.run/fal-ai/elevenlabs/" + endpoint,
        headers={"Authorization": "Key " + key},
        json=options,
    )
    return result["words"]

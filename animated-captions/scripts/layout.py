"""Group timed speech into readable single lines using measured glyph widths."""

import itertools
import re
from dataclasses import dataclass
from math import isfinite
from pathlib import Path

from PIL import ImageFont

FONTS = {
    "tiktok": "TikTokSans-580",
    "anton": "Anton-Regular",
    "oswald": "Oswald-Variable",
    "roboto-condensed": "RobotoCondensed-Variable",
    "dm-serif": "DMSerifDisplay-Regular",
    "gelasio": "Gelasio-Variable",
    "poppins": "Poppins-Bold",
    "montserrat": "Montserrat-Bold",
}
SENTENCE = re.compile(r"""[.!?。！？…؟]["'”’»)}\]]*$""")
CLAUSE = re.compile(r"""[,，、،;；:：]["'”’»)}\]]*$""")
SCALE = 4


@dataclass
class Word:
    text: str
    start: float
    end: float


def normalize(rows, duration):
    words = []
    pending = []
    previous = 0
    for row in rows:
        text = " ".join(row["text"].split())
        if not text or row.get("type", "word") != "word":
            continue
        start, end = float(row["start"]), float(row["end"])
        if not isfinite(start + end) or start < previous or end < start:
            raise ValueError("Word times must be finite, ordered, nonnegative seconds")
        previous = start
        if start >= duration:
            break
        if words and words[-1].start == start:
            words[-1].text += " " + text
            words[-1].end = min(duration, max(words[-1].end, end))
            continue
        pending.append(text)
        if end == start:
            continue
        words.append(Word(" ".join(pending), start, min(end, duration)))
        pending.clear()
    if not words:
        raise ValueError("No timed speech found in this video")
    if pending:
        words[-1].text += " " + " ".join(pending)
    for a, b in itertools.pairwise(words):
        if b.start < a.end or (b.start - a.end < 0.3 and not SENTENCE.search(a.text)):
            a.end = b.start
    return words


def join(words):
    return " ".join(w.text for w in words)


def group(words, fits, max_words=5, max_chars=25):
    # Solve the whole partition so greedily filling a line doesn't orphan a word.
    n = len(words)
    costs, breaks = [0.0] * (n + 1), [0] * n
    for i in reversed(range(n)):
        costs[i] = float("inf")
        for j in range(i, min(i + max_words, n)):
            word = words[j]
            length = word.end - words[i].start
            text = join(words[i : j + 1])
            if j > i and (length > 2 or len(text) > max_chars or not fits(text)):
                break
            clause = CLAUSE.search(word.text)
            pause = 0.55 if i == j and clause else 0.3
            stop = (
                j + 1 == n
                or SENTENCE.search(word.text)
                or words[j + 1].start - word.end >= pause
            )
            score = costs[j + 1] + (length - 1.1) ** 2 + (4 if j == i else 0)
            if not stop and not clause:
                score += 0.55
            if score < costs[i]:
                costs[i], breaks[i] = score, j + 1
            if stop:
                break
    i = 0
    while i < n:
        yield words[i : breaks[i]]
        i = breaks[i]


def font_for(options, size):
    path = options.font_file or Path(__file__).resolve().parents[
        1
    ] / "assets" / "fonts" / (FONTS[options.font] + ".ttf")
    font = ImageFont.truetype(str(path), size * SCALE)
    if options.weight:
        try:
            axes = font.get_variation_axes()
        except OSError:
            raise ValueError("Choose a variable font for --weight") from None
        settings = [a["default"] for a in axes]
        index = next((i for i, a in enumerate(axes) if a["name"] == b"Weight"), None)
        if (
            index is None
            or not axes[index]["minimum"] <= options.weight <= axes[index]["maximum"]
        ):
            raise ValueError("Unsupported weight for this font")
        settings[index] = options.weight
        font.set_variation_by_axes(settings)
    return font


def timestamp(seconds):
    minutes, ms = divmod(round(seconds * 1000), 60000)
    hour, minute = divmod(minutes, 60)
    return f"{hour:02}:{minute:02}:{ms // 1000:02},{ms % 1000:03}"


def srt(lines):
    return "".join(
        f"{i}\n{timestamp(line[0].start)} --> {timestamp(line[-1].end)}\n{join(line)}\n\n"
        for i, line in enumerate(lines, 1)
    )

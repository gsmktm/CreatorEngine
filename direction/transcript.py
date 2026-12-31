"""Recover word timing only for media with a matching Git blob ID."""
import hashlib
import json
from statistics import median
from pathlib import Path


def saved_words(source):
    index = Path(__file__).with_name("saved-words.json")
    digest = hashlib.sha1(usedforsecurity=False)
    digest.update(f"blob {source.stat().st_size}\0".encode())
    with source.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return json.loads(index.read_text()).get(digest.hexdigest(), [])


def align(source, folder, language="en"):
    path = folder / "speech.json"
    words = json.loads(path.read_text()) if path.exists() else []
    if words and median(w.get("confidence", 0) for w in words) >= 0.6:
        return "fresh"
    if words:
        path.replace(folder / "speech-needs-review.json")
    words = saved_words(source) if language in ("en", "auto") else []
    if words:
        path.write_text(json.dumps(words))
        return "saved-exact-media"
    return "unavailable"

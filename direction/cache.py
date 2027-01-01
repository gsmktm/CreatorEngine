"""Identify the exact analysis inputs independently of shot and script changes."""
import hashlib
import json
import os
from pathlib import Path

channel = Path("channel")
brief = json.loads((channel / os.environ["BRIEF"]).read_text())
name = os.environ["SOURCE"]
source = channel / "references" / (name + ".mp4")
if not source.resolve(strict=True).is_relative_to((channel / "references").resolve()):
    raise ValueError("Reference outside project")
with source.open("rb") as media:
    digest = hashlib.file_digest(media, "sha256")

for module in ("direction/plates.py", "direction/boundaries.py", "analysis/original.py", "analysis/movement.py", "analysis/speech.py",
               "direction/transcript.py", "direction/saved-words.json",
               "direction/requirements.txt", "direction/study.py", "direction/observe.py"):
    digest.update(hashlib.sha256((Path("engine") / module).read_bytes()).digest())
settings = [brief.get("layer_analysis",False), brief.get("language", "en"), brief.get("speech", True), brief.get("require_speech", False)]
digest.update(json.dumps(settings).encode())
with open(os.environ["GITHUB_OUTPUT"], "a") as outputs:
    print(f"key=study-v1-{name}-{digest.hexdigest()}", file=outputs)
    print("refresh=" + str(brief.get("refresh") is True).lower(), file=outputs)

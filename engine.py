"""Plan resolution, scope isolation, review and reusable shot chunks."""
import hashlib
import json
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LIBRARY = {t["id"]: t for t in json.loads((ROOT/"library.json").read_text())}
SIZES = {"portrait": (1080, 1920), "landscape": (1920, 1080), "square": (1080, 1080)}
FPS = 30
SCENES = {"layers": {"ease","depth"}, "tram": {"ease","depth","lag"}, "eclipse": {"ease","depth","light","accent","action"}}


def digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, allow_nan=False).encode()).hexdigest()


def require(ok, message):
    if not ok:
        raise ValueError(message)


def resolve(job):
    require(job["mode"] in ("review", "automatic"), "Choose review or automatic")
    require(job["format"] in SIZES, "Unknown framing")
    require(job["shots"], "No shots")
    for key in ("project", "episode"):
        require(re.fullmatch(r"[a-z0-9-]+", job[key]), "Use a stable project and episode slug")
    require(not set(job)-{"project","episode","format","mode","project_defaults",
                          "episode_settings","shots"}, "Unsupported job field")
    result = []
    ids = set()
    for shot in job["shots"]:
        fields = {"id","scene","frames","caption","sky","settings"}
        if shot["scene"] == "layers":
            fields.update(("layers","camera_from","camera_to"))
        else:
            fields.update(("horizon","accent","seed","parallax_ratio"))
        require(not set(shot)-fields, "Unsupported shot field")
        require(shot["scene"] in SCENES, "Scene needs a renderer before export")
        require(re.fullmatch(r"[a-z0-9-]+", shot["id"]) and shot["id"] not in ids, "Invalid or duplicate shot")
        if "parallax_ratio" in shot:
            ratio = shot["parallax_ratio"]
            require(shot["scene"]=="eclipse" and type(ratio) in (float,int) and 1<=ratio<=5,
                    "Expected a near/far displacement ratio from 1 to 5 on the eclipse scene")
        ids.add(shot["id"])
        require(type(shot["frames"]) is int and shot["frames"] >= 2, "Expected at least two frames")
        if shot["scene"]!="layers":
            require(type(shot["seed"]) is int, "Integer seed required")
        for field in (("sky",) if shot["scene"]=="layers" else ("sky", "horizon", "accent")):
            require(re.fullmatch(r"#[0-9a-fA-F]{6}", shot[field]), "Explicit hex colours required")
        settings = {"captions": False, "techniques": []}
        for group in (job.get("project_defaults", {}), job.get("episode_settings", {}), shot.get("settings", {})):
            require(not set(group)-set(settings), "Unsupported option. Ask before substituting.")
            settings.update(group)
        require(type(settings["captions"]) is bool, "Expected a caption switch")
        tech = settings["techniques"]
        require(isinstance(tech, list) and all(t in LIBRARY for t in tech), "Unknown technique")
        settings["techniques"] = list(tech)
        require(set(tech) <= SCENES[shot["scene"]], "Study only. No tested renderer for this technique")
        row = {**shot, "settings": settings, "size": SIZES[job["format"]], "fps": FPS}
        if not settings["captions"]:
            row.pop("caption", None)
        else:
            require(isinstance(row.get("caption"), str) and row["caption"].strip(), "Missing caption")
        if shot["scene"]=="layers":
            from layers import prepare
            row["layers"] = prepare(row)
        result.append(row)
    return result


def plan(job, build, block=30):
    require(type(block) is int and block > 0, "Invalid block length")
    shots = resolve(job)
    chunks = []
    for s in shots:
        for a in range(0, s["frames"], block):
            b = min(s["frames"], a+block)
            chunks.append(dict(shot=s["id"], start=a, end=b, key=digest([build, s, a, b])))
    return dict(shots=shots, chunks=chunks, revision=digest([build, job, shots]))


def authorize(job, revision, approval):
    require(job["mode"] == "automatic" or approval == revision,
            "Review preview and approve this exact revision first")


def balance(chunks, costs, workers):
    require(type(workers) is int and 1 <= workers <= 20 and chunks, "Invalid worker count or empty plan")
    bins = [{"cost": 0, "chunks": []} for _ in range(min(workers, len(chunks)))]
    for chunk in sorted(chunks, key=lambda c: -costs[c["key"]]):
        cost = costs[chunk["key"]]
        require(math.isfinite(cost) and cost > 0, "Invalid estimated seconds")
        worker = min(bins, key=lambda w: w["cost"])
        worker["chunks"].append(chunk)
        worker["cost"] += cost
    return bins

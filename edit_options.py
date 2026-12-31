"""Apply project overrides to an independent cut job before validation and hashing."""
from copy import deepcopy

ROLES = {"voice": "narration", "score": "music", "effect": "effects", "ambience": "ambience"}


def resolve(job):
    if "options" not in job:
        return job
    output = deepcopy(job)
    switches = output.pop("options")
    allowed = {"captions", "source_audio", *ROLES.values()}
    if not isinstance(switches, dict) or set(switches)-allowed or any(type(v) is not bool for v in switches.values()):
        raise ValueError("Use boolean captions, source_audio, narration, music, effects or ambience")
    if "captions" in switches:
        output["captions"] = switches["captions"]
    for clip in output["clips"]:
        if "file" in clip and "source_audio" in switches:
            clip["original_audio"] = switches["source_audio"]
    for track in output.get("tracks", []):
        role = ROLES[track["role"]]
        if role in switches:
            track["enabled"] = switches[role]
    return output

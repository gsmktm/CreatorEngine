import sys, json, hashlib
from pathlib import Path
sys.path.append(str(Path("film").resolve()))
from audio import D, fetch
from score import compile_audio

D.mkdir(exist_ok=True)
job=json.loads(Path("rain/story.json").read_text())
job["art"]={}
for name,(url,key) in job["fonts"].items():
    fetch(D/(name+".ttf"),url,key)
    job["art"][name]=key
for name in ("atlas","props"):
    job["art"][name]=hashlib.sha256(Path("rain",name+".png").read_bytes()).hexdigest()
compile_audio(job)
(D/"timeline.json").write_text(json.dumps(job,indent=2))

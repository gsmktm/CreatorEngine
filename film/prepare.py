import json
from audio import D, compile_audio, fetch
from pathlib import Path

D.mkdir(exist_ok=True)
job=json.loads(Path("episodes/shadow.json").read_text())
assert job["fps"]==30
job["art"]={}
for label,name,sha in [["earth","earth_atmos_2048.jpg","4275ab0836b482e4fbe1d5081976f3f2ffb41ffa"],["moon","moon_1024.jpg","6963a34dab0af17acfe90e3299263e52d27c6df4"]]:
    url="https://raw.githubusercontent.com/mrdoob/three.js/40928bd579660d633e2bcc888248e28e5361cc12/examples/textures/planets/"+name
    fetch(D/(label+".jpg"),url,sha)
    job["art"][label]={"kind":"sourced surface texture","url":url,"git_blob":sha}
compile_audio(job)
(D/"timeline.json").write_text(json.dumps(job,indent=2))

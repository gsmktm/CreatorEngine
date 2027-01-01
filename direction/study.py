"""Run the existing analyzer in a separate directory per channel source."""
import sys,os,re,json,hashlib
from pathlib import Path
from contextlib import chdir

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"analysis"))
from original import run
from observe import measure
from transcript import align
import subprocess, av
speech=Path(__file__).resolve().parents[1]/"analysis/speech.py"

brief=json.loads(Path(sys.argv[1]).read_text())
root=Path(sys.argv[2]).resolve()
output=Path(sys.argv[3]).resolve()
for name in sorted(set(brief.get("sources",[])) | {c["source"] for c in brief.get("choices",[])}):
    if len(sys.argv)>4 and name!=sys.argv[4]: continue
    if not re.fullmatch(r"[a-zA-Z0-9_-]+",name): raise ValueError(name)
    source=(root/(name+".mp4")).resolve(strict=True)
    if not source.is_relative_to(root): raise ValueError(name)
    work=output/name
    work.mkdir(parents=True,exist_ok=True)
    with chdir(work):
        run(str(source))
        folder=Path("measurements")
        measure(source,folder)
        if brief.get("layer_analysis",False):
            from plates import study
            study(source,folder/"layers")
        with av.open(str(source)) as media:
            has_audio=bool(media.streams.audio)
        provenance = "disabled" if not brief.get("speech", True) else "no-audio"
        if brief.get("speech",True) and has_audio:
            try:
                subprocess.run([sys.executable,str(speech),str(source),brief.get("language","en")],check=True,timeout=900)
            except (subprocess.CalledProcessError,subprocess.TimeoutExpired):
                print("::warning::Speech processing failed for " + name)
            provenance = align(source, folder, brief.get("language","en"))
        (folder / "speech-origin.txt").write_text(provenance)
        print("Speech timing", name, provenance, flush=True)
        if brief.get("require_speech") and provenance not in ("fresh", "saved-exact-media"):
            raise ValueError("Speech required for " + name)
        with source.open("rb") as stream:
            Path("measurements/source.sha256").write_text(hashlib.file_digest(stream,"sha256").hexdigest())

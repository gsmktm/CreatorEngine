"""Run the existing analyzer in a separate directory per channel source."""
import sys,os,re,json,hashlib
from pathlib import Path
from contextlib import chdir

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"analysis"))
from original import run

brief=json.loads(Path(sys.argv[1]).read_text())
root=Path(sys.argv[2]).resolve()
output=Path(sys.argv[3]).resolve()
for name in sorted(set(brief.get("sources",[])) | {c["source"] for c in brief.get("choices",[])}):
    if not re.fullmatch(r"[a-zA-Z0-9_-]+",name): raise ValueError(name)
    source=(root/(name+".mp4")).resolve(strict=True)
    if not source.is_relative_to(root): raise ValueError(name)
    work=output/name
    work.mkdir(parents=True,exist_ok=True)
    with chdir(work):
        run(str(source))
        with source.open("rb") as stream:
            Path("measurements/source.sha256").write_text(hashlib.file_digest(stream,"sha256").hexdigest())

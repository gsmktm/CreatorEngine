"""Cache only measured evidence, independent of shot copy and title revisions."""
from pathlib import Path
import hashlib,json,os,sys
base=Path('channel').resolve()
def safe(f):
    path=(base/f).resolve(strict=True)
    if not path.is_relative_to(base): raise ValueError("Outside project")
    return path
spec=json.loads(safe(sys.argv[1]).read_text())
refs=spec.get('references',[])
if not refs and os.environ.get('MODE')=='study': raise ValueError('Study requires references')
detail=spec.get('detail',[])
digest=hashlib.sha256(json.dumps([refs,detail],sort_keys=True).encode())
for r in refs+detail:
    for file in [r['video']]+([r['art']['file']] if 'art' in r else []):
        with safe(file).open('rb') as fp:
            digest.update(hashlib.file_digest(fp,'sha256').digest())
for name in ['vision','direction','transfer','production']:
    for p in sorted((Path("engine")/name).glob("*.py")):
        if name=='production' and p.name!='study_job.py': continue
        digest.update(p.read_bytes())
for name in ['vision/weights.sha256','vision/requirements.txt','stage_controls.py']:
    digest.update((Path('engine')/name).read_bytes())
with open(os.environ['GITHUB_OUTPUT'],'a') as out:
    print("refs="+str(bool(refs)).lower(),file=out)
    print("key=measure-v2-"+digest.hexdigest(),file=out)

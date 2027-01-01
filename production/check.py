from build import run,Path,json,asset
import av
from scene import compose
from PIL import Image
import numpy as np
report=json.loads(Path('results/scene-plan.json').read_text())
assert sum(s['coverage'] for s in report.values())==3256
assert all(any(x.get('proposed_layers') for x in s['segments']) for s in report.values())
for key in report:
    print('PLAN',key,report[key]['summary']['frames'],report[key]['chains'])
rev=run('production/objects.json','preview',test=True)
run('production/rhythm.json','preview',test=True)
try:
    run('production/rhythm.json','final','stale')
except ValueError as err:
    assert 'current preview' in str(err)
else: raise AssertionError("Stale revision accepted")
print("PASS stale approval refused")
# Exercise normal preview, full-resolution approval and stale change handling.
new=run('production/rhythm.json','preview')
run('production/rhythm.json','final',new)
try:
    run('production/rhythm.json','final',rev)
except ValueError: pass
else: raise AssertionError("Unrelated approval accepted")
before=set(Path("chunks").glob("*.mp4"))
job=json.loads(asset('production/objects.json').read_text())
job['id']='Correction'
job['shots'][-1]['type'][1]['text']='Painted light'
Path('channel/check-edit.json').write_text(json.dumps(job))
assert rev!=run('check-edit.json','preview',test=True)
assert len(set(Path("chunks").glob("*.mp4"))-before)<=1
print('PASS isolated last-shot correction')
# Confirm a real sample-level correction leaves other two shots unchanged.
def decoded(name):
    with av.open('exports/'+name+'/preview.mp4') as m:
        return [frame.to_ndarray(format='gray').tobytes() for frame in m.decode(video=0)]
first=decoded('Objects')
edited=decoded('Correction')
assert first[:108]==edited[:108] and first[145]!=edited[145]
print('PASS identical 108 frames, revised title visible')
arm=json.loads(asset('production/rhythm.json').read_text())
arm['shots'][0]['layers'][1]['path'][1]=[17,.99,.99]
try:
    compose(arm['shots'][0],17,960,540,arm['options'])
except ValueError as err:
    assert 'contact' in str(err)
else: raise AssertionError('Unreachable tip escaped')
print('PASS unreachable contact rejected')

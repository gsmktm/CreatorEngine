from build import run,Path,json,asset
import av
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
before=set(Path("chunks").glob("*.mp4"))
job=json.loads(asset('production/objects.json').read_text())
job['id']='Correction'
job['shots'][-1]['type'][1]['text']='Painted light'
Path('channel/check-edit.json').write_text(json.dumps(job))
assert rev!=run('check-edit.json','preview',test=True)
assert len(set(Path("chunks").glob("*.mp4"))-before)<=1
print('PASS isolated last-shot correction')

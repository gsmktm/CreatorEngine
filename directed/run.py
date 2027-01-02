import os,sys,json,hashlib,re,subprocess as sp,base64
from pathlib import Path
from blocks import *
from measure import extract
from alignment import narrate,tokens
from score import mix
from editorial.source import board
root=Path('channel').resolve()
out=Path('exports');out.mkdir(exist_ok=True)
cache=Path('chunks/directed');cache.mkdir(parents=True,exist_ok=True)
def safe(name):
    p=(root/name).resolve(strict=True)
    if not p.is_relative_to(root):raise ValueError(name)
    return p
def dump(name,data):
    s=json.dumps(data,indent=2,ensure_ascii=False)
    (out/name).write_text(s)
    print('DOCUMENT',name,base64.b64encode(s.encode()).decode())
def digest(*a):
    return hashlib.sha256(json.dumps(a,sort_keys=True).encode()).hexdigest()
def filehash(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
job=json.loads(safe(sys.argv[1]).read_text())
mode=os.environ['MODE']
force=set(os.getenv('RERENDER','').split(','))
base=Path(__file__).parent
version=digest(*[filehash(p) for p in sorted(base.glob('*.py'))],filehash(base.parent/'editorial/stage.py'),filehash(base.parent/'film/audio.py'))
if 'reference' in job:
    profile=extract(safe(job['reference']),job.get('style',{}))
else:profile=json.loads(safe(job['profile']).read_text())
dump('style.json',profile)
if mode=='study':sys.exit()
rules=profile['rules']
size=(1080,1920) if job.get('portrait',True) else (1920,1080)
rows=job['script']
assert len({s['id'] for s in rows})==len(rows)
assert force-{''}<=set(s['id'] for s in rows)
lines=[s['say'] for s in rows]
bank={k:[str(safe(v[0])),*v[1:]] for k,v in job['assets'].items()}
hashes={k:digest(filehash(v[0]),v[1:]) for k,v in bank.items()}
audioid=digest(lines,job['seconds'],job.get('voice'),job.get('speed'),version)
file=cache/(audioid+'.npz')
if not file.exists():
    samples,words=narrate(job,lines)
    np.savez(file,samples=samples,words=json.dumps(words))
with np.load(file) as data:
    samples=data['samples'];words=json.loads(str(data['words']))
dump('words.json',words)
frames=round(job['seconds']*30)
edges=[0]+[w[0]['frame'] for w in words[1:]]+[frames]
events=[]; plan=[]; keys=[]
def cue(key,w):
    if key is None:return 0
    term,_,num=key.upper().partition(':')
    return [v['frame'] for v in w if v['word']==term][int(num or 1)-1]-start
for row,w,start,end in zip(rows,words,edges,edges[1:]):
    assert end>start
    shot=dict(row,length=end-start)
    used={row['back']}
    for layer in shot['layers']:
        if 'text' in layer:assert 'on' in layer
        if 'person' in layer and layer.get('identity')!=layer['person']:raise ValueError('Check likeness provenance')
        for key in ('cue','until','span'):assert key not in layer
        layer['cue']=cue(layer.get('on'),w)
        if 'off' in layer:layer['until']=cue(layer['off'],w)
        if 'through' in layer:
            layer['span']=cue(layer['through'],w)-layer['cue']+1
            assert layer['span']>0
        used.update(layer[k] for k in ('asset','texture') if k in layer)
    for ev in row.get('sounds',[]):events.append((start+cue(ev[0],w),*ev[1:]))
    keys.append(digest(shot,rules,size,version,{k:hashes[k] for k in used if not k.startswith('#')}))
    plan.append(dict(shot,start=start))
dump('plan.json',plan)
revision=digest(keys,audioid,job)
print('SCORE approval',revision,'cuts',edges)
if mode=='final':assert os.environ.get('APPROVAL')==revision
pics=[];clips=[];log=[]
for shot,key in zip(plan,keys):
    name=shot['id']
    dst=cache/(key+'.mp4')
    if mode=='stills':
        c.imwrite(str(out/(key+'.jpg')),render(shot,shot['length']//2,rules,bank,size)[:,:,::-1])
        continue
    hit=dst.exists() and name not in force
    if not hit:
        enc=sp.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','%dx%d'%size,'-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p',str(dst)],stdin=sp.PIPE)
        for f in range(shot['length']):enc.stdin.write(render(shot,f,rules,bank,size).tobytes())
        enc.stdin.close()
        assert enc.wait()==0
    print('SCORE',name,'reuse' if hit else 'rendered',shot['length'],flush=True)
    clips.append("file '"+str(dst)+"'")
    log.append(dict(id=name,key=key,reused=hit))
if mode=='stills':sys.exit()
Path('list.txt').write_text('\n'.join(clips))
notes=[(i*7.5,[38,34,41,36,38,43,45,38][(i//8)%8]+[0,19,24,15,7,24,22,19][i%8],.28*(-1)**i) for i in range(math.ceil(frames/7.5))]
mix(samples,notes,events,job.get('music',True),job.get('effects',True))
video=str(out/(mode+'.mp4'))
sp.run(['ffmpeg','-loglevel','error','-y','-f','concat','-safe','0','-i','list.txt','-i','stereo.wav','-c:v','copy','-af',f"loudnorm=I={rules['lufs']}:TP=-1.5:LRA=7",'-ar','48000','-c:a','aac','-b:a','192k','-movflags','+faststart',video],check=True)
cap=c.VideoCapture(video)
assert cap.get(5)==30
ids=set(int(p['start']+p['length']*t) for p in plan for t in (.34,.8))
for f in range(frames):
    ok,x=cap.read()
    assert ok and x.shape[:2]==size[::-1]
    if f in ids:pics.append(scale(x,180 if size[0]==1080 else 320))
assert not cap.read()[0]
while len(pics)%4:pics.append(np.zeros_like(pics[0]))
board('OUTPUT',pics)
c.imwrite(str(out/'samples.jpg'),np.vstack([np.hstack(pics[i:i+4]) for i in range(0,len(pics),4)]))
raw=sp.check_output(['ffmpeg','-loglevel','error','-i',video,'-ar','16000','-ac','1','-f','wav','-'])
for i in range(0,len(raw),96000):print('AUDIO',base64.b64encode(raw[i:i+96000]).decode())
meter=sp.run(['ffmpeg','-i',video,'-af','loudnorm=print_format=json','-f','null','-'],capture_output=True,text=True,check=True).stderr
m=json.JSONDecoder().raw_decode(meter[meter.rindex('{'):])[0]
print('SCORE',frames,m['input_i'],m['input_tp'])
assert float(m['input_tp'])<0
dump('checks.json',dict(revision=revision,engine=version,shots=log,lufs=m['input_i'],peak=m['input_tp'],frames=frames))

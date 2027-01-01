"""Run from the workspace above engine/ and channel/. 30 fps, 48 kHz."""
import json,sys,subprocess as sp,base64,hashlib,os,wave
from pathlib import Path
from functools import lru_cache
import av,numpy as np,cv2
from PIL import Image
from scene import compose,asset,fontpath
from vision.maps import quality

def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True).encode()).hexdigest()

@lru_cache(None)
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def sound(job,n):
    mix=np.zeros(n*1600,np.float32)
    events=[]
    for cue in job.get('audio',[]):
        role=cue.get('role','effects')
        if not job['options'].get(role,True): continue
        start=cue['at']*1600+cue.get('sample',0)
        if not 0<=start<len(mix): raise ValueError('Audio cue outside timeline')
        if 'file' in cue:
            y=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',str(asset(cue['file'])),'-t',str((len(mix)-start)/48000),'-ac','1','-ar','48000','-f','f32le','-']),dtype='<f4')
        else:
            t=np.arange(round(cue['seconds']*48000))/48000
            y=sum(a*np.cos(2*np.pi*freq*t) for freq,a in cue['partials'])*np.exp(-t*cue['decay'])
            y*=np.minimum(1,t*1100)*np.minimum(1,(t[-1]-t)*55)
        length=min(len(y),len(mix)-start)
        mix[start:start+length]+=y[:length]*cue['gain']
        events.append([cue['at'],start,length])
    mix/=max(1,float(np.max(abs(mix)))/.92)
    return mix,events

def run(file,mode,approved='',test=False):
    if mode not in ('preview','stills','final'): raise ValueError('Invalid mode')
    job=json.loads(asset(file).read_text())
    out=Path('exports')/job['id']
    if not job['id'].isidentifier(): raise ValueError('Invalid project name')
    out.mkdir(exist_ok=True,parents=True)
    cache=Path('chunks')
    cache.mkdir(exist_ok=True)
    evidence=Path('results/scene-plan.json')
    data=json.loads(evidence.read_text()) if evidence.exists() else {}
    plan=[]
    if not job['shots']: raise ValueError('Provide a shot plan or run study mode')
    n=0
    options=job['options']
    files={}
    for s in job['shots']:
        assert s['frames']>=2 and s['id'] not in [p['id'] for p in plan]
        if 'reference' in s:
            name,index=s['reference']
            seg=next(x for x in data[name]['segments'] if x['first']<=index<x['end_exclusive'])
            if 'proposed_layers' not in seg: raise ValueError('Reference frame not studied')
            if 'transfer' not in s: raise ValueError('Explicit transfer required')
            # Opt in to a specific cue, with bounded effect on this shot only.
            if 'light' in s['transfer']:
                grid=np.array(seg['light_median'])
                y,x=np.unravel_index(grid.argmax(),grid.shape)
                s['light'][0][:]=[0,(float(x)+.5)/3,(float(y)+.5)/3,s['light'][0][-1]]
            if 'motion' in s['transfer'] and seg.get('median_shift'):
                s['camera'][-1][2]=float(np.clip(seg['median_shift'][0]*s['frames'],-.04,.04))
        for layer in s['layers']:
            if 'file' in layer: files[layer['file']]=sha(asset(layer['file']))
            if layer['kind']=='arm':
                for frame in layer['contacts']:
                    if not any(cue['at']==n+frame for cue in job.get('audio',[])): raise ValueError('Contact cue mismatch')
        for t in s.get('type',[]): files[t['font']]=sha(fontpath(t['font']))
        plan.append(dict(id=s['id'],start=n,frames=s['frames'],assets=[l.get('file',l['kind']) for l in s['layers']],intent=s['intent']))
        n+=s['frames']
    for c in job.get('audio',[]):
        if 'file' in c: files[c['file']]=sha(asset(c['file']))
    build=[sha(Path(__file__).with_name('scene.py')),sha(__file__),sha('engine/stage_controls.py'),sha('engine/vision/ik.py')]
    for r in job.get('references',[]):
        files['ref:'+r['id']]=sha(asset(r['video']))
    revision=digest([job,files,build])
    if mode=='final' and approved!=revision: raise ValueError('Review the current preview revision first')
    (out/'plan.json').write_text(json.dumps(dict(revision=revision,shots=plan,decisions=job,inputs=files),indent=2))
    print('PLAN',job['id'],revision,n)
    w,h=job['canvas']
    if mode!='final' and not test: w,h=w//2,h//2
    parts=[]
    last_key=None
    for s in job['shots']:
        used=[l['file'] for l in s['layers'] if 'file' in l]+[t['font'] for t in s.get('type',[])]
        key=digest([build,w,h,s,last_key if s.get("transition_frames") and options.get("transitions",True) else None,options.get('lighting',True),options.get('captions',True),[files[x] for x in used]])
        last_key=digest([s,[files[x] for x in used]])
        path=cache/(key+'.mp4')
        parts.append(path)
        if mode=='stills':
            for i in [0,s['frames']//2,s['frames']-1]:
                Image.fromarray(compose(s,i,w,h,options)).save(out/f'{key[:8]}-{i}.jpg',quality=93)
            continue
        if path.exists():
            with av.open(str(path)) as cached:
                v=cached.streams.video[0]
                if (v.width,v.height,v.frames,v.average_rate)!=(w,h,s['frames'],30):
                    raise ValueError('Invalid cached segment')
        if path.exists():
            print('REUSE',s['id'])
            continue
        print('SHOT',s['id'],flush=True)
        with sp.Popen(['ffmpeg','-v','error','-f','rawvideo','-s',f'{w}x{h}','-r','30','-pix_fmt','rgb24','-i','-','-c:v','libx264','-pix_fmt','yuv420p','-bf','0','-threads','3','-preset','veryfast','-crf','16',str(path)],stdin=sp.PIPE) as proc:
            with proc.stdin as pipe:
                for i in range(s['frames']):
                    img=compose(s,i,w,h,options)
                    duration=s.get('transition_frames',0)
                    if duration and options.get('transitions',True) and len(parts)>1 and i<duration:
                        t=i/duration
                        alpha=t*t*(3-2*t)
                        img=cv2.addWeighted(compose(job['shots'][len(parts)-2],job['shots'][len(parts)-2]['frames']-1,w,h,options),1-alpha,img,alpha,0)
                    pipe.write(img.tobytes())
            assert proc.wait()==0
    if mode=='stills': return revision
    mix,events=sound(job,n)
    with wave.open('mix.wav','wb') as wav:
        wav.setparams((1,2,48000,0,'NONE',''))
        wav.writeframes(np.int16(mix*32767).tobytes())
    Path('list.txt').write_text(''.join("file '"+str(p)+"'\n" for p in parts))
    movie=out/(mode+'.mp4')
    sp.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i','list.txt','-i','mix.wav','-c:v','copy','-c:a','aac','-b:a','160k','-movflags','+faststart',str(movie)],check=True)
    rows=[]
    images=[]
    prev=None
    with av.open(str(movie)) as media:
        for k,frame in enumerate(media.decode(video=0)):
            assert (frame.width,frame.height)==(w,h) and abs(frame.time-k/30)<.002
            thumb=frame.reformat(width=240,height=round(240*h/w),format='bgr24').to_ndarray()
            q=quality(thumb)
            q['change']=float(cv2.absdiff(prev,thumb).mean()) if prev is not None else None
            rows.append(q)
            prev=thumb
            if k in [s['start']+s['frames']//2 for s in plan[:6]]: images.append(thumb)
    with av.open(str(movie)) as media:
        pcm=np.concatenate([a.to_ndarray().flatten() for a in media.decode(audio=0)])
    assert len(rows)==n and abs(len(pcm)-n*1600)<1024
    if test:
        for _,start,length in events:
            assert np.abs(pcm[start:start+min(length,1600)]).max()>.015
    board=np.hstack(images)
    cv2.imwrite(str(out/'review.jpg'),board)
    if test: print('PROOF',job['id'],base64.b64encode((out/'review.jpg').read_bytes()).decode())
    (out/'checks.json').write_text(json.dumps(dict(audio=events,frames=rows,decoded_audio_samples=len(pcm))))
    print('VERIFY',job['id'],n,w,h,len(pcm),events)
    return revision

if __name__=='__main__':
    cv2.setNumThreads(1)
    run(*sys.argv[1:])

"""Derive editable draft camera moves and short-lived component tracks from a vision artifact."""
import json,sys
from pathlib import Path
import cv2,numpy as np

def regions(mask):
    _,_,stats,centres=cv2.connectedComponentsWithStats(np.uint8(mask>=128))
    return [dict(box=box[:4].tolist(),centre=xy.tolist(),area=int(box[4])) for box,xy in zip(stats[1:],centres[1:]) if box[4]>=mask.size*.002]

def associate(previous,current,serial):
    # End tracks on splits, merges, ambiguous crossings, and large area changes.
    pairs=[]
    for a,u in enumerate(previous):
        for b,v in enumerate(current):
            ratio=v['area']/u['area']
            distance=np.linalg.norm(np.subtract(u['centre'],v['centre']))
            if .5<ratio<2 and distance<max(14,.4*np.sqrt(u['area'])):
                pairs.append((a,b))
    for b,v in enumerate(current):
        matches=[i for i,j in pairs if j==b]
        if len(matches)==1 and sum(i==matches[0] for i,j in pairs)==1:
            v['track']=previous[matches[0]]['track']
        else:
            serial+=1
            v['track']=serial
    return serial

def derive(folder):
    previous=[]
    path=np.eye(3)
    serial=section=0
    prior_time=None
    angles=[]
    count=0
    controls=[]
    for line in (folder/'frames.jsonl').read_text().splitlines():
        r=json.loads(line)
        i=r['frame']
        mask=cv2.imread(str(folder/f'mask-{i}.png'),0)
        if mask is None: raise FileNotFoundError(i)
        if prior_time is not None: assert r['time']>prior_time
        prior_time=r['time']
        h,w=mask.shape
        current=regions(mask)
        if r['delta'] is None or r['delta']>36: previous=[]
        serial=associate(previous,current,serial)
        previous=current
        if r['camera'] is None:
            path=np.eye(3)
            section+=1
        else:
            path=np.vstack((r['camera']['matrix'],[0.,0.,1.]))@path
        centre=np.array([w/2,h/2,1])
        shift=(path@centre-centre)[:2]/[w,h]
        scale=float(np.linalg.norm(path[:2,0]))
        assert np.isfinite(path).all() and scale>0
        # 3x3 editable exposure samples in normalized screen space.
        y,x=np.mgrid[-1:1:3j,-1:1:3j]
        field=np.stack([np.ones_like(x),x,y,x*x,y*y,x*y],axis=2)@np.array(r['light_bgr'])
        luma=np.clip(field,0,255)@np.array([.114,.587,.299])
        # Report unstable frames for review without smoothing away the action.
        flags=list(r['review'])
        if len(controls) and controls[-1]['section']==section:
            if abs(controls[-1]['luma']-r['quality']['luma'])>12: flags.append('exposure jump')
            if abs(np.log(scale/controls[-1]['scale']))>.06: flags.append('scale jump')
        if flags: count+=1
        controls.append(dict(frame=i,time=r['time'],section=section,wh=[w,h],matrix=path[:2].round(6).tolist(),
            shift_fraction=shift.tolist(),scale=scale,degrees=float(np.degrees(np.arctan2(path[1,0],path[0,0]))),
            exposure_grid=luma.round(2).tolist(),luma=r['quality']['luma'],regions=current,review=flags))
    assert controls
    out=Path("controls")/folder.name
    out.mkdir(parents=True,exist_ok=True)
    (out/'controls.jsonl').write_text(''.join(json.dumps(c)+'\n' for c in controls))
    spans={}
    for row in controls:
        for obj in row['regions']: spans.setdefault(obj['track'],[]).append(row['frame'])
    long=[(k,v[0],v[-1]+1) for k,v in spans.items() if len(v)>=10]
    print('CONTROLS',folder.name,len(controls),section,serial,len(long),count)
    (out/'tracks.json').write_text(json.dumps(long))
    (out/'inspect.json').write_text(json.dumps([[r['frame'],r['review']] for r in controls if r['review']]))

if __name__=='__main__':
    sample=np.zeros((160,160),np.uint8)
    sample[20:54,20:54]=255
    sample[70:110,70:110]=255
    a=regions(sample)
    b=regions(np.roll(sample,4,axis=1))
    assert associate([],a,0)==associate(a,b,2)==2
    assert [r['track'] for r in b]==[1,2]
    assert associate(a,[a[0].copy(),a[0].copy()],2)==4
    inputs=list(Path(sys.argv[1]).rglob('frames.jsonl'))
    assert inputs
    for p in inputs: derive(p.parent)

"""Convert consistent single-performer detections to editable stage_controls tracks."""
import json, sys
from pathlib import Path
import numpy as np
from stage_controls import points
if __package__:
    from .ik import solve
else:
    from ik import solve

def angles(coords):
    d=np.diff(coords,axis=1)
    return np.degrees(np.unwrap(np.arctan2(d[:,:,1],d[:,:,0]),axis=0))

def bake(samples):
    coords=np.array([x[2] for x in samples])
    # Retain end poses and attenuate one-frame localization noise.
    smooth=coords.copy()
    smooth[1:-1]=(coords[:-2]+2*coords[1:-1]+coords[2:])/4
    lengths=np.median(np.linalg.norm(np.diff(coords,axis=1),axis=2),axis=0)
    # Keep projected lengths fixed. Solve toward the observed contact target.
    # Use the original angles when correction would move the elbow too far.
    fixes=0
    for k,(pose,target) in enumerate(zip(smooth,coords)):
        candidate=solve(pose[0],target[2],pose[1],lengths)
        old=pose[0]+np.cumsum(np.diff(pose,axis=0)*lengths[:,None]/np.maximum(1e-6,np.linalg.norm(np.diff(pose,axis=0),axis=1)[:,None]),axis=0)
        tip=lambda p:np.linalg.norm(p-target[2])
        if tip(candidate[2])<tip(old[1]) and np.linalg.norm(candidate[1]-pose[1])<=min(10,.25*min(lengths)):
            smooth[k]=candidate
            fixes+=1
    a,b=angles(smooth).T
    def keys(values): return [[i,float(v)] for i,v in enumerate(values)]
    parts=[
      dict(id="upper",anchor=[keys(smooth[:,0,0]),keys(smooth[:,0,1])],angle=keys(a)),
      dict(id="lower",parent="upper",anchor=[float(lengths[0]),0],angle=keys(b-a)),
      dict(id="tip",parent="lower",anchor=[float(lengths[1]),0],angle=0)]
    errors=[]
    for k in range(len(samples)):
        result=points(parts,k)
        actual=np.array([result[id][:2] for id in ("upper","lower","tip")])
        assert np.allclose(np.linalg.norm(np.diff(actual,axis=0),axis=1),lengths)
        errors.append(float(np.linalg.norm(actual[-1]-coords[k,-1])))
    return dict(start=samples[0][0],end_exclusive=samples[-1][0]+1,source_seconds=[s[1] for s in samples],
                corrections=fixes,requires_review=True,parts=parts,median_tip_error_px=round(float(np.median(errors)),2),peak_tip_error_px=round(max(errors),2))

def tracks(rows):
    groups={}
    for row in rows:
        for kind in ('body','hand'):
            subjects=[p for p in row['poses'] if p['kind']==kind]
            if len(subjects)!=1: continue
            person=subjects[0]
            for chain in person['chains']:
                key=kind+'-'+'-'.join(map(str,chain['ids']))
                coords=np.array([person['points'][i][:2] for i in chain['ids']])
                if min(np.linalg.norm(np.diff(coords,axis=0),axis=1))<4: continue
                runs=groups.setdefault(key,[])
                if not runs or row['delta'] is None or row['delta']>36 or runs[-1][-1][0]+1!=row['frame'] or np.max(np.linalg.norm(coords-runs[-1][-1][2],axis=1))>36:
                    runs.append([])
                runs[-1].append((row['frame'],row['time'],coords))
    return [dict(chain=k,**bake(run)) for k,runs in groups.items() for run in runs if len(run)>=4]

if __name__=="__main__":
    root=Path(sys.argv[1])
    check=bake([(i,i/30,np.array([[0.,0.],[30.,0.],[30.,20.]])) for i in range(5)])
    assert check['peak_tip_error_px']==0
    paths=list(root.rglob('frames.jsonl'))
    assert paths
    for path in paths:
        rows=[json.loads(line) for line in path.read_text().splitlines()]
        assert all(b['frame']>a['frame'] for a,b in zip(rows,rows[1:]))
        result=tracks(rows)
        folder=Path("transfers")/path.parent.name
        folder.mkdir(parents=True,exist_ok=True)
        (folder/'joint-tracks.json').write_text(json.dumps(result))
        print("TRACKS",path.parent.name,len(result),sum(t['peak_tip_error_px']<=5 for t in result))

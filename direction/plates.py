"""Find evidence for separating a shot into layers. No semantic labels inferred."""
import base64, json, sys
from pathlib import Path
import av, cv2
import numpy as np
from scenedetect.detectors import AdaptiveDetector
from boundaries import descriptor, detect

def movement(a,b):
    # Reject unreliable correspondences and poorly distributed camera support.
    p=cv2.goodFeaturesToTrack(a,250,.012,7)
    if p is None or len(p)<12: return None
    q,ok,_=cv2.calcOpticalFlowPyrLK(a,b,p,None)
    r,back,_=cv2.calcOpticalFlowPyrLK(b,a,q,None)
    valid=(ok[:,0]*back[:,0]>0)&(np.linalg.norm(r-p,axis=2)[:,0]<1.25)
    p,q=p[valid,0],q[valid,0]
    if len(p)<12: return None
    mat,mask=cv2.estimateAffinePartial2D(p,q,ransacReprojThreshold=1.8)
    if mat is None or mask.mean()<.55: return None
    h,w=a.shape
    inliers=p[mask.ravel()>0]
    if cv2.contourArea(cv2.convexHull(inliers))<.14*w*h: return None
    centre=np.array([w/2,h/2])
    shift=mat[:,:2]@centre+mat[:,2]-centre
    error=np.linalg.norm(q-(p@mat[:,:2].T+mat[:,2]),axis=1)
    grid=np.histogram2d(q[error>3,1],q[error>3,0],bins=(3,3),range=((0,h),(0,w)))[0]
    return dict(shift_fraction=(shift/[w,h]).round(5).tolist(),scale=round(float(np.linalg.norm(mat[:,0])),6),
                angle_deg=round(float(np.degrees(np.arctan2(mat[1,0],mat[0,0]))),3),
                support=round(float(mask.mean()),3),residual_tracks=grid.astype(int).tolist())

def study(path,out,log=False):
    out.mkdir(parents=True,exist_ok=True)
    rows,features,cuts=[],[],set()
    detector=AdaptiveDetector(min_scene_len=5)
    last=None
    with av.open(str(path)) as media:
        for i,frame in enumerate(media.decode(video=0)):
            scale=384/max(frame.width,frame.height)
            img=frame.reformat(width=round(frame.width*scale),height=round(frame.height*scale),format="bgr24").to_ndarray()
            g=cv2.cvtColor(img,cv2.COLOR_BGR2GRAY)
            grid=cv2.resize(g,(3,3),interpolation=cv2.INTER_AREA)
            rows.append(dict(frame=i,seconds=frame.time,light=grid.tolist(),rgb=cv2.mean(img)[:3][::-1],
                             motion=movement(last,g) if last is not None else None))
            last=g
            features.append(descriptor(img))
            cuts.update(map(int,detector.process_frame(i,img)))
    if not rows: raise ValueError("Empty source")
    boundaries=sorted(detect(rows,features,cuts,out)|{len(rows)})
    spans=[]
    for a,b in zip(boundaries,boundaries[1:]):
        rows[a]["motion"]=None
        moves=[r["motion"] for r in rows[a:b] if r["motion"]]
        light=np.array([r["light"] for r in rows[a:b]])
        summary=dict(first=a,end_exclusive=b,seconds=rows[a]["seconds"],accepted=len(moves),
                     light_median=np.median(light,axis=0).tolist(),light_range=np.ptp(light,axis=0).tolist(),
                     first_middle_last=[a,(a+b-1)//2,b-1])
        if moves:
            summary.update(residual_tracks=np.sum([m["residual_tracks"] for m in moves],axis=0).tolist(),
                           median_shift=np.median([m["shift_fraction"] for m in moves],axis=0).tolist())
        spans.append(summary)
    (out/"layers.json").write_text(json.dumps(spans,indent=2))
    (out/"tracks.jsonl").write_text("".join(json.dumps(r)+"\n" for r in rows))
    # A chronological overview is independent of the cut detector.
    ids=set(np.linspace(0,len(rows)-1,min(16,len(rows)),dtype=int))
    tiles=[]
    with av.open(str(path)) as media:
        for i,frame in enumerate(media.decode(video=0)):
            if i not in ids: continue
            s=min(152/frame.width,237/frame.height)
            img=frame.reformat(width=round(frame.width*s),height=round(frame.height*s),format="bgr24").to_ndarray()
            t=np.zeros((258,152,3),np.uint8)
            t[:len(img),:img.shape[1]]=img
            cv2.putText(t,f"{i}  {frame.time:.2f}s",(4,252),0,.43,(255,255,255),1,cv2.LINE_AA)
            tiles.append(t)
    while len(tiles)%4: tiles.append(np.zeros_like(tiles[0]))
    sheet=np.vstack([np.hstack(tiles[i:i+4]) for i in range(0,len(tiles),4)])
    cv2.imwrite(str(out/"overview.jpg"),sheet)
    assert sum(s["end_exclusive"]-s["first"] for s in spans)==len(rows)
    print("COVER",path.stem,len(rows),len(spans),sum(s["accepted"] for s in spans))
    if log: print("SHEET",path.stem,base64.b64encode((out/"overview.jpg").read_bytes()).decode())

if __name__=="__main__":
    cv2.setNumThreads(1)
    study(Path(sys.argv[1]),Path(sys.argv[2]),"--sheet" in sys.argv)

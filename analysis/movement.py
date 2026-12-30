"""Measure dominant camera motion and local exceptions. Never assign artistic approval."""
import cv2 as cv
import numpy as np
import json, sys
from pathlib import Path

def compare(a,b):
    delta=float(cv.absdiff(a,b).mean())
    result=dict(delta=delta,light=float(b.mean()-a.mean()),status='unknown')
    if delta<.12: return dict(result,status='hold')
    points=cv.goodFeaturesToTrack(a,500,.006,6)
    if points is None or len(points)<12: return result
    q,good,_=cv.calcOpticalFlowPyrLK(a,b,points,None)
    back,ok,_=cv.calcOpticalFlowPyrLK(b,a,q,None)
    mask=(good[:,0]>0)&(ok[:,0]>0)&(np.linalg.norm(points-back,axis=2)[:,0]<1.2)
    x,y=points[mask,0],q[mask,0]
    if len(x)<12: return result
    m,inliers=cv.estimateAffinePartial2D(x,y,ransacReprojThreshold=1.5)
    if m is None or inliers.mean()<.5: return result
    residual=np.linalg.norm(y-x@m[:,:2].T-m[:,2],axis=1)
    moving=residual>2
    return dict(result,status='estimated',features=len(x),support=float(inliers.mean()),
        roll_deg=float(np.degrees(np.arctan2(m[1,0],m[0,0]))),
        scale=float(np.linalg.norm(m[:,0])),translation=m[:,2].tolist(),
        local_fraction=float(moving.mean()),local_regions=x[moving].round().astype(int).tolist())

def study(src,dst):
    cap=cv.VideoCapture(str(src))
    if not cap.isOpened(): raise ValueError(src)
    expected=int(cap.get(cv.CAP_PROP_FRAME_COUNT))
    prev=None
    count=0
    with Path(dst).open('x') as out:
        while True:
            ok,frame=cap.read()
            if not ok: break
            h,w=frame.shape[:2]
            gray=cv.resize(cv.cvtColor(frame,cv.COLOR_BGR2GRAY),(360,round(h*360/w)),interpolation=cv.INTER_AREA)
            row=compare(prev,gray) if prev is not None else dict(status='start')
            row.update(index=count,ms=cap.get(cv.CAP_PROP_POS_MSEC))
            print(json.dumps(row),file=out)
            prev=gray
            count+=1
    cap.release()
    if not count or (expected>0 and count!=expected): raise ValueError((expected,count))

if __name__=='__main__': study(*sys.argv[1:])

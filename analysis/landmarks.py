"""Track hand-picked landmarks at native PTS in short source intervals."""
from pathlib import Path
import csv
import av,cv2
import numpy as np

# Coordinates on the inspected 300 x 534 preview. Each pair of coordinates selects a visible detail.
SHOTS={
    "carriage":(34.5,35.49,{"rail-top":(258,236),"garland-bottom":(193,287),"rein":(60,262)}),
    "gallery":(16.60,17.58,{"frame-top-left":(55,101),"lamp":(146,76),"right-label":(216,202)}),
    "fastener":(29.0,29.94,{"boot-rim":(237,365),"plaque":(133,144),"paper":(60,216)}),
    "money":(13.0,13.79,{"upper-finger":(155,231),"palm":(96,339),"symbol":(151,270)})
}
def run(name):
    start,end,seeds=SHOTS[name]
    cv2.setNumThreads(1)
    prev=None
    out=Path("studies/native",name,"landmarks.csv")
    with av.open("references/"+name+".mp4") as media,out.open("w") as dst:
        writer=csv.writer(dst)
        writer.writerow(["seconds","feature","x_native","y_native","roundtrip_px","valid"])
        for f in media.decode(video=0):
            t=float(f.time)
            if t+1e-6<start: continue
            if t>end: break
            a=f.to_ndarray(format="gray")
            if prev is None:
                pts=np.array([[x*f.width/300,y*f.height/534] for x,y in seeds.values()],np.float32).reshape(-1,1,2)
                valid=np.ones(len(pts),bool)
                err=np.zeros(len(pts))
            else:
                nxt,ok,_=cv2.calcOpticalFlowPyrLK(prev,a,pts,None)
                back,ok2,_=cv2.calcOpticalFlowPyrLK(a,prev,nxt,None)
                err=np.linalg.norm(pts-back,axis=2).ravel()
                valid&=(ok.ravel()>0)&(ok2.ravel()>0)&(err<1.25)
                pts=nxt
            for label,point,e,good in zip(seeds,pts[:,0],err,valid):
                writer.writerow([round(t,5),label,*([round(float(x),2) for x in point] if good else ["",""]),round(float(e),3),bool(good)])
            prev=a
for name in SHOTS: run(name)

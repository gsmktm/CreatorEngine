"""Compare simultaneous frames. Reference data is used for evaluation only."""
import base64
import csv
import json
from itertools import zip_longest
from pathlib import Path
import sys
import cv2
import numpy as np
from compare import decode

def metrics(image, previous):
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    change = cv2.absdiff(gray, previous) if previous is not None else np.zeros_like(gray)
    colour = cv2.resize(image,(6,10),interpolation=cv2.INTER_AREA)
    return gray, change, colour

def audit(reference, movie, stops, marks):
    rows, samples = [], []
    prior = [None,None]
    for i, pair in enumerate(zip_longest(decode(reference),decode(movie))):
        if any(item is None for item in pair) or abs(pair[0][0]-pair[1][0])>.017:
            raise ValueError(f"Unmatched presentation time at {i}")
        values = [metrics(item[1],prior[k]) for k,item in enumerate(pair)]
        prior = [v[0] for v in values]
        change = [cv2.resize(v[1],(6,10),interpolation=cv2.INTER_AREA) for v in values]
        row=dict(frame=i,time=pair[0][0], colour=cv2.absdiff(values[0][2],values[1][2]).mean(),
                 activity=cv2.absdiff(*change).mean(),luma=abs(prior[0].mean()-prior[1].mean()),
                 source_motion=values[0][1].mean(),render_motion=values[1][1].mean())
        rows.append(row)
        if i in marks:
            tile = cv2.resize(np.hstack([item[1] for item in pair]),(320,284))
            cv2.putText(tile,str(i),(5,277),0,.44,(255,255,255),1,cv2.LINE_AA)
            samples.append(tile)
    assert len(rows)==stops[-1]
    with open("audit.csv","w") as report:
        writer=csv.DictWriter(report,fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    for a,b in zip(stops,stops[1:]):
        span=rows[a:b]
        result={k:round(float(np.mean([r[k] for r in span])),2) for k in list(rows[0])[2:]}
        result["peak"]=max(span,key=lambda r:r["activity"])["frame"]
        print("RANGE",a,b,json.dumps(result))
    for k in range(0,len(samples),8):
        batch=samples[k:k+8]
        if len(batch)%2: batch.append(np.zeros_like(batch[0]))
        sheet=np.vstack([np.hstack(batch[n:n+2]) for n in range(0,len(batch),2)])
        path=Path(f"review-{k}.jpg")
        cv2.imwrite(str(path),sheet)
        print("BOARD"+str(k),base64.b64encode(path.read_bytes()).decode())

if __name__=="__main__":
    audit(sys.argv[1],sys.argv[2],**json.loads(Path(sys.argv[3]).read_text()))

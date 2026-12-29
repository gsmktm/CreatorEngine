"""Write presentation clocks without assuming constant frame rate. No media export."""
from pathlib import Path
from fractions import Fraction
import json, sys
import av
import numpy as np
from movement import compare
import cv2 as cv

def decode(source):
    with av.open(str(source)) as media:
        tracks=list(media.streams.video[:1])+list(media.streams.audio[:1])
        if not media.streams.video: raise ValueError("video required")
        last={}
        count={}
        previous=None
        for packet in media.demux(*tracks):
            for frame in packet.decode():
                key=packet.stream.index
                if frame.pts is None: raise ValueError("missing presentation timestamp")
                time=frame.pts*frame.time_base
                if key in last and time<=last[key]: raise ValueError("non-increasing presentation clock")
                row=dict(kind=packet.stream.type,stream=key,index=count.get(key,0),
                    pts=frame.pts,base=str(frame.time_base),seconds=float(time),
                    step=str(time-last[key]) if key in last else None)
                if row["kind"]=="video":
                    gray=cv.resize(frame.to_ndarray(format="gray"),(360,round(360*frame.height/frame.width)),interpolation=cv.INTER_AREA)
                    if previous is not None: row.update(compare(previous,gray))
                    previous=gray
                else:
                    data=frame.to_ndarray()
                    scale=2**(8*data.itemsize-1) if data.dtype.kind in "iu" else 1
                    data=data.astype(float)/scale-(data.dtype.kind=="u")
                    row.update(samples=frame.samples,rate=frame.sample_rate,
                        end=str(time+Fraction(frame.samples,frame.sample_rate)),
                        rms=float(np.sqrt(np.mean(data**2))))
                yield row
                count[key]=row["index"]+1
                last[key]=time
        if previous is None or len(count)!=len(tracks): raise ValueError("empty stream")

def write(src,out):
    with Path(out).open("x") as dst:
        for row in decode(src): print(json.dumps(row),file=dst)
        print(json.dumps(dict(complete=True)),file=dst)

if __name__=="__main__": write(*sys.argv[1:])

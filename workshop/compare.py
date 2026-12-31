"""Compare on a common 30 Hz clock. Retain every frame and a visual contact sheet."""
import base64
import csv
import json
import sys
from pathlib import Path
import av
import cv2
import numpy as np

def decode(path):
    with av.open(path) as media:
        for frame in media.decode(video=0):
            yield frame.time, frame.reformat(width=270,height=480,format="bgr24").to_ndarray()

def compare(source, output, count):
    previous = [None,None]
    rows = []
    sheet = []
    for index, pair in enumerate(zip(decode(source),decode(output))):
        if abs(pair[0][0]-pair[1][0]) > .017:
            raise ValueError("Clock mismatch at "+str(index))
        record = {"frame":index, "seconds":round(pair[0][0],4)}
        for side, (_,image) in enumerate(pair):
            name = ("source","render")[side]
            gray = cv2.cvtColor(image,cv2.COLOR_BGR2GRAY)
            record[name+"_luma"] = round(gray.mean(),2)
            record[name+"_motion"] = round(cv2.absdiff(previous[side],gray).mean(),3) if index else 0
            b,g,r = cv2.split(image.astype(np.int16))
            record[name+"_green"] = int(((g>r+25)&(g>b+25)).sum())
            neon = (g>180)&(r>145)&(b<95)
            record[name+"_caption_pixels"] = int(neon[280:340].sum())
            previous[side] = gray
        rows.append(record)
        if index in (0,15,30,60,85,105,128,143):
            sheet.append(cv2.resize(np.hstack([item[1] for item in pair]),(304,270)))
    assert len(rows)==count
    with open("frames.csv","w") as handle:
        writer=csv.DictWriter(handle,fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    panel=np.vstack([np.hstack(sheet[i:i+2]) for i in range(0,8,2)])
    cv2.imwrite("comparison.jpg",panel)
    print("PAIR",base64.b64encode(Path("comparison.jpg").read_bytes()).decode())
    for start,end in [(0,30),(30,96),(96,158),(158,count)]:
        if end>start:
            print("STATS",start,end,json.dumps({k:round(float(np.mean([row[k] for row in rows[start:end]])),2) for k in list(rows[0])[2:]}))

if __name__=="__main__":
    compare(sys.argv[1],sys.argv[2],int(sys.argv[3]))

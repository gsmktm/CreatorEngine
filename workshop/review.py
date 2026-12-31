"""Align two videos to the render frame clock, at their native aspect ratios."""
import argparse
import csv
from pathlib import Path
import av
import cv2
import numpy as np


def frames(path):
    with av.open(str(path)) as media:
        origin = None
        for frame in media.decode(video=0):
            if frame.time is None:
                raise ValueError("Missing presentation timestamp")
            if origin is None:
                origin=frame.time
            scale=384/max(frame.width, frame.height)
            w,h=max(1,round(frame.width*scale)),max(1,round(frame.height*scale))
            yield frame.time-origin, frame.reformat(width=w,height=h,format="bgr24").to_ndarray()


def pair_sheet(directory, pairs, page):
    if not pairs:
        return
    path=directory/f"sheet-{page:04d}.jpg"
    if not cv2.imwrite(str(path),np.vstack(pairs)):
        raise IOError(path)


def tile(image):
    h,w=image.shape[:2]
    result=np.full((384,384,3),20,np.uint8)
    x,y=(384-w)//2,(384-h)//2
    result[y:y+h,x:x+w]=image
    return result


def review(source, render, directory, interval):
    directory.mkdir(parents=True,exist_ok=True)
    originals=iter(frames(source))
    before=next(originals,None)
    if before is None or interval<1:
        raise ValueError("Need readable frames and a positive sample interval")
    after=next(originals,None)
    previous=[None,None]
    samples=[]
    page=1
    count=0
    with (directory/"timing.csv").open("w",newline="") as file:
        writer=csv.writer(file)
        writer.writerow(["frame","render_s","source_s","source_luma","render_luma","source_delta","render_delta"])
        for index,(time,image) in enumerate(frames(render)):
            while after and abs(after[0]-time)<=abs(before[0]-time):
                before,after=after,next(originals,None)
            if not after and time-before[0]>.1:
                raise ValueError("Render extends beyond the reference. Compare corresponding excerpts.")
            gray=[cv2.cvtColor(item,cv2.COLOR_BGR2GRAY) for item in (before[1],image)]
            change=[float(cv2.absdiff(a,b).mean()) if b is not None else 0 for a,b in zip(gray,previous)]
            writer.writerow([index,time,before[0],gray[0].mean(),gray[1].mean(),*change])
            previous=gray
            count+=1
            if index%interval==0:
                pair=np.hstack([tile(before[1]),tile(image)])
                cv2.putText(pair,f"{index} / {time:.3f}s",(12,366),cv2.FONT_HERSHEY_SIMPLEX,.58,(255,255,255),1,cv2.LINE_AA)
                samples.append(pair)
                if len(samples)==4:
                    pair_sheet(directory,samples,page)
                    samples=[]
                    page+=1
    pair_sheet(directory,samples,page)
    if not count:
        raise ValueError("No rendered frames")
    print("Compared frames",count)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("source",type=Path)
    parser.add_argument("render",type=Path)
    parser.add_argument("output",type=Path)
    parser.add_argument("--interval",type=int,default=30)
    args=parser.parse_args()
    review(args.source,args.render,args.output,args.interval)

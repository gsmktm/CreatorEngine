"""Measure the presentation interval, motion, lettering and sound of each decoded frame."""
from contextlib import closing
import ctypes as C
import ctypes.util
import json
import math
import sys
from pathlib import Path
import av
import cv2
import numpy as np
from movement import compare

class Reader:
    def __init__(self):
        self.lib=C.CDLL(ctypes.util.find_library("tesseract"))
        def bind(name, result, *args):
            fn=getattr(self.lib,name)
            fn.restype=result
            fn.argtypes=args
            return fn
        ptr=C.c_void_p
        self.handle=bind("TessBaseAPICreate",ptr)()
        init=bind("TessBaseAPIInit3",C.c_int,ptr,C.c_char_p,C.c_char_p)
        if init(self.handle,None,b"eng"): raise RuntimeError("English OCR data unavailable")
        bind("TessBaseAPISetPageSegMode",None,ptr,C.c_int)(self.handle,11)
        self.set_image=bind("TessBaseAPISetImage",None,ptr,ptr,C.c_int,C.c_int,C.c_int,C.c_int)
        self.tsv=bind("TessBaseAPIGetTsvText",ptr,ptr,C.c_int)
        self.free=bind("TessDeleteText",None,ptr)
        self.delete=bind("TessBaseAPIDelete",None,ptr)

    def close(self):
        if self.handle:
            self.delete(self.handle)
            self.handle=None

    def words(self,img):
        h,w=img.shape
        self.set_image(self.handle,img.ctypes.data,w,h,1,w)
        data=self.tsv(self.handle,0)
        try: lines=C.string_at(data).decode(errors="replace").splitlines()
        finally: self.free(data)
        result=[]
        for line in lines:
            row=line.split("\t",11)
            if len(row)!=12 or row[0]!="5" or not row[-1].strip(): continue
            confidence=float(row[10])
            if confidence>=45:
                result.append([row[11],*map(int,row[6:10]),round(confidence)])
        return result

def audio(src):
    chunks=[]
    with av.open(src) as media:
        if not media.streams.audio: return 0,np.zeros(0)
        res=av.AudioResampler(format="fltp",layout="mono",rate=24000)
        for f in media.decode(audio=0):
            chunks.extend((round(float(x.pts*x.time_base)*24000),x.to_ndarray().ravel()) for x in res.resample(f))
        chunks.extend((round(float(x.pts*x.time_base)*24000),x.to_ndarray().ravel()) for x in res.resample(None))
    if not chunks: return 0,np.zeros(0)
    start=min(i for i,x in chunks)
    track=np.zeros(max(i+len(x) for i,x in chunks)-start)
    for i,x in chunks: track[i-start:i-start+len(x)]=x
    return start,track

def run(src):
    cv2.setNumThreads(1)
    start,track=audio(src)
    rows=[]
    prev=None
    with closing(Reader()) as reader, av.open(src) as media:
        stream=media.streams.video[0]
        for f in media.decode(stream):
            gray=np.ascontiguousarray(f.to_ndarray(format="gray"))
            small=cv2.resize(gray,(360,round(360*f.height/f.width)),interpolation=cv2.INTER_AREA)
            m=compare(prev,small) if prev is not None else {}
            prev=small
            rows.append(dict(index=len(rows),pts=f.pts,base=str(f.time_base),seconds=float(f.pts*f.time_base),
                duration=float((f.duration or 0)*f.time_base),movement=m,words=reader.words(gray)))
        expected=stream.frames
        rate=float(stream.average_rate)
    assert rows and (not expected or len(rows)==expected)
    bins=track[:len(track)//120*120].reshape(-1,120)
    levels=np.sqrt(np.mean(bins*bins,axis=1))
    rises=np.diff(levels,prepend=0)
    onsets=[]
    for k in range(1,len(rises)-1):
        if rises[k]>=max(.012,rises[k-1],rises[k+1],4*np.median(np.abs(rises[max(0,k-20):k]))):
            onsets.append((start+k*120)/24000)
    onset_index=0
    previous=None
    for i,row in enumerate(rows):
        t=row["seconds"]
        end=rows[i+1]["seconds"] if i+1<len(rows) else t+(row["duration"] or 1/rate)
        assert end>t
        while onset_index<len(onsets) and onsets[onset_index]<t: onset_index+=1
        begin=onset_index
        while onset_index<len(onsets) and onsets[onset_index]<end: onset_index+=1
        row["transient_seconds"]=onsets[begin:onset_index]
        x=track[max(0,round(t*24000)-start):max(0,round(end*24000)-start)]
        row["rms_db"]=round(10*math.log10(max(1e-12,np.mean(x*x))),2) if len(x) else None
        spec=np.abs(np.fft.rfft(x*np.hanning(len(x)),2048)) if len(x) else np.zeros(1025)
        row["spectral_rise"]=round(float(np.maximum(0,spec-previous).mean()),4) if previous is not None else 0
        previous=spec
    folder=Path("measurements")
    folder.mkdir(exist_ok=True)
    (folder/"frames.jsonl").write_text("".join(json.dumps(row,ensure_ascii=False)+"\n" for row in rows))
    summary=dict(frames=len(rows),end_seconds=round(end,4),frames_with_words=sum(bool(r["words"]) for r in rows),
        strongest_audio_changes=[round(r["seconds"],3) for r in sorted(rows,key=lambda r:-r["spectral_rise"])[:6]],
        movement_estimates=sum(r["movement"].get("status")=="estimated" for r in rows))
    # Track only consecutive observations. OCR dropouts split a word into separate runs.
    active={}
    runs=[]
    for row in rows:
        updated={}
        for word,x,y,w,h,confidence in row["words"]:
            candidates=[k for k,v in active.items() if v["word"].casefold()==word.casefold()
                        and abs(x-v["last_box"][0])<max(22,w*.45) and abs(y-v["last_box"][1])<max(12,h*.7)]
            key=min(candidates,key=lambda k:abs(x-active[k]["last_box"][0])+abs(y-active[k]["last_box"][1])) if candidates else None
            if key is None:
                key=len(runs)
                item=dict(word=word,start=row["seconds"],first=row["index"],first_box=[x,y,w,h])
                runs.append(item)
            else: item=active.pop(key)
            item.update(last=row["index"],end=row["seconds"],last_box=[x,y,w,h])
            updated[key]=item
        active=updated
    for item in runs:
        i=item["last"]+1
        item["end"]=rows[i]["seconds"] if i<len(rows) else end
    stable=[r for r in runs if r["last"]-r["first"]>=3]
    (folder/"type-runs.json").write_text(json.dumps(stable,ensure_ascii=False))
    summary["type_runs"]=len(stable)
    summary["type_examples"]=[(r["word"],round(r["start"],3),round(r["end"],3),r["first_box"]) for r in sorted(stable,key=lambda r:r["start"]-r["end"])[:6]]
    # Preserve compact per-frame timing measurements for repository handoff.
    import io,gzip,base64
    payload=json.dumps(dict(summary=summary,runs=stable,onset_candidates=onsets,timing=[[r["pts"],r["base"],r["rms_db"],r["spectral_rise"],
        r["movement"].get("translation"),r["movement"].get("scale"),r["movement"].get("local_fraction")] for r in rows]),separators=(",",":")).encode()
    encoded=base64.b64encode(gzip.compress(payload,mtime=0)).decode()
    for pos in range(0,len(encoded),12000): print("PACK",pos,encoded[pos:pos+12000],flush=True)
    print("RESULT",json.dumps(summary),flush=True)
    (folder/"summary.json").write_text(json.dumps(summary,indent=2))
if __name__=="__main__": run(sys.argv[1])

"""Reusable cloud editor. Compose scene jobs or trimmed footage, preserve dialogue, mix optional audio."""
import argparse
import hashlib
from functools import lru_cache
import json
import math
import os
import subprocess as sp
import tempfile
from pathlib import Path
import studio
from edit_options import resolve
from engine import SIZES, authorize, digest, plan, require
from study import probe

def placed_audio(stream,gain,at,label):
    return f"[{stream}:a:0]aresample=48000,volume={gain},adelay={at}S:all=1[{label}]"


FPS=30


@lru_cache(maxsize=1)
def renderer():
    return studio.build_id()


def media(name):
    p=(Path("media")/name).resolve(strict=True)
    require(p.is_relative_to(Path("media").resolve()) and p.is_file(),"Use a file inside media/")
    return p


def fingerprint(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def seconds(frames):
    return f"{frames/FPS:.8f}"


def validate(job):
    job=resolve(job)
    require(job["mode"] in ("review","automatic"),"Choose a review mode")
    require(job["format"] in SIZES and job["clips"], "Missing clips or aspect ratio")
    require(not set(job)-{"mode","format","clips","tracks","captions","subtitles"},"Unknown option")
    require(type(job.get("captions",False)) is bool,"Invalid caption switch")
    ids=set()
    records=[]
    build=renderer()
    for c in job["clips"]:
        require(not set(c)-{"id","file","start","frames","original_audio","visual","origin"},"Unknown clip option")
        require(c["id"] not in ids and c["id"],"Each clip needs a unique ID")
        ids.add(c["id"])
        n=c["frames"]
        require(type(n) is int and n>1 and type(c.get("start",0)) is int and c.get("start",0)>=0,"Invalid range")
        require(type(c.get("original_audio",False)) is bool,"Invalid source audio switch")
        require(("file" in c)!=("visual" in c),"Choose a generated shot or footage")
        if "file" in c:
            require(bool(c.get("origin")),"Record the source of each clip")
            records.append({"sha":fingerprint(media(c["file"]))})
        else:
            require(not c.get("original_audio") and not c.get("start"),"Generated shots begin at zero and have no source audio")
            j=dict(project="cut",episode="visual",format=job["format"],mode="review",
                   shots=[dict(c["visual"],id=c["id"],frames=n)])
            records.append(plan(j,build)["shots"][0])
    total=sum(c["frames"] for c in job["clips"])
    tracks=[]
    for t in job.get("tracks",[]):
        require(not set(t)-{"file","role","start","gain","origin","enabled","sample_offset"} and t["role"] in
                ("voice","score","effect","ambience") and t["origin"],"Check audio source and role")
        require(type(t.get("enabled",True)) is bool,"Check track switch")
        if not t.get("enabled",True):
            continue
        require(type(t["start"]) is int and 0<=t["start"]<total and math.isfinite(t["gain"])
                and 0<=t["gain"]<=3,"Invalid audio placement")
        if type(t.get("sample_offset",0)) is not int or not 0<=t.get("sample_offset",0)<1600:
            raise ValueError("At 30 fps choose a sample offset from 0 through 1599")
        tracks.append(dict(t,sha=fingerprint(media(t["file"]))))
    captions=job.get("subtitles",[]) if job.get("captions") else []
    last=0
    for a,b,line in captions:
        require(type(a) is int and type(b) is int and last<=a<b<=total and line.strip(),"Invalid subtitle")
        last=b
    rev=digest([job,records,tracks,build,fingerprint(__file__)])
    return rev,records,tracks,captions,total


def run(*args):
    sp.run(["ffmpeg","-nostdin","-loglevel","error","-y",*map(str,args)],check=True)


def cut(job,out,mode,approval=None):
    job=resolve(job)
    rev,records,tracks,captions,total=validate(job)
    require(mode in ("stills","preview","final"),"Unknown output")
    if mode=="final":
        authorize(job,rev,approval)
    print("Edit revision",rev)
    folder=Path(out)/rev
    cache=Path(out)/"picture"
    folder.mkdir(parents=True,exist_ok=True)
    cache.mkdir(exist_ok=True)
    w,h=SIZES[job["format"]]
    if mode=="preview":
        w,h=w//3,h//3
    segments=[]
    sources=[]
    start=0
    changed=[]
    with tempfile.TemporaryDirectory(dir=cache) as tmp:
        tmp=Path(tmp)
        for idx,(c,s) in enumerate(zip(job["clips"],records)):
            n=c["frames"]
            src=media(c["file"]) if "file" in c else None
            scale=f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},setsar=1"
            if mode=="stills":
                jpg=folder/f"{idx+1:03}.jpg"
                if src:
                    run("-ss",seconds(c.get("start",0)+n//2),"-i",src,"-vf",scale,"-frames:v",1,jpg)
                else:
                    studio.draw(s,n//2,w,h).save(jpg,quality=94)
                require(jpg.exists(),"Source is shorter than storyboard")
                continue
            token=digest([s,n,c.get("start",0),w,h,renderer() if not src else "crop-v1",fingerprint(__file__)])
            target=cache/(token+".mp4")
            marker=target.with_suffix(".sha")
            if not (target.exists() and marker.exists() and marker.read_text()==fingerprint(target)):
                changed.append(c["id"])
                p=tmp/"shot.mp4"
                if src:
                    run("-ss",seconds(c.get("start",0)),"-i",src,"-an","-vf",scale+",fps=30",
                        "-frames:v",n,"-pix_fmt","yuv420p","-c:v","libx264","-preset","veryfast",
                        "-crf",16,"-bf",0,p)
                else:
                    studio.segment(s,0,n,(w,h),p)
                studio.verify(p,(w,h),n)
                os.replace(p,target)
                marker.write_text(fingerprint(target))
            segments.append(target)
            if c.get("original_audio"):
                sources.append((src,c.get("start",0),n,start*1600,1))
            start+=n
        if mode=="stills":
            return rev,changed
        listing=tmp/"concat.txt"
        listing.write_text("".join(f"file '../{p.name}'\n" for p in segments))
        args=["-f","concat","-safe","0","-i",listing]
        sources.extend((media(t["file"]),0,total-t["start"],t["start"]*1600+t.get("sample_offset",0),t["gain"]) for t in tracks)
        if sources:
            filters=[]
            for i,(path,seek,length,at,gain) in enumerate(sources,1):
                args+=["-ss",seconds(seek),"-t",seconds(length),"-i",path]
                filters.append(placed_audio(i,gain,at,f"a{i}"))
            labels="".join(f"[a{i}]" for i in range(1,len(sources)+1))
            filters.append(labels+f"amix=inputs={len(sources)}:normalize=0:duration=longest,apad,atrim=end_sample={total*1600},alimiter=limit=0.90:latency=1[a]")
            args+=["-filter_complex",";".join(filters),"-map","0:v","-map","[a]","-c:a","aac","-b:a","160k"]
        else:
            args+=["-map","0:v","-an"]
        if captions:
            def ts(f):
                m=round(f*1000/FPS)
                return f"{m//3600000:02}:{m//60000%60:02}:{m//1000%60:02},{m%1000:03}"
            sub=folder/"captions.srt"
            sub.write_text("".join(f"{i}\n{ts(a)} --> {ts(b)}\n{line}\n\n" for i,(a,b,line) in enumerate(captions,1)))
            args+=["-i",sub]
            # Put input options before stream maps.
            pos=args.index("-map") if not sources else args.index("-filter_complex")
            args=args[:pos]+args[-2:]+args[pos:-2]+["-map",f"{len(sources)+1}:s:0","-c:s","mov_text","-disposition:s:0","default"]
        final=tmp/"assembled.mp4"
        run(*args,"-c:v","copy","-movflags","+faststart",final)
        studio.verify(final,(w,h),total)
        streams=probe(final)["streams"]
        require(any(s["codec_type"]=="audio" for s in streams)==bool(sources),"Wrong sound layout")
        require(any(s["codec_type"]=="subtitle" for s in streams)==bool(captions),"Wrong subtitle layout")
        for stream in streams:
            if stream["codec_type"]=="audio":
                require(abs(float(stream["duration"])-total/FPS)<.055,"Audio length differs from picture")
        require(validate(job)[0]==rev,"Media changed during assembly")
        os.replace(final,folder/(mode+".mp4"))
    (folder/(mode+".json")).write_text(json.dumps(dict(revision=rev,encoded=changed,frames=total,job=job,inputs=records,tracks=tracks),indent=2))
    return rev,changed


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("job",type=Path)
    p.add_argument("mode",choices=["stills","preview","final"])
    p.add_argument("--out",default="out/edit")
    p.add_argument("--approved")
    a=p.parse_args()
    print(cut(json.loads(a.job.read_text()),a.out,a.mode,a.approved))

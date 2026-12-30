"""Cloud CLI for contact frames, previews and incremental export."""
import argparse
import json
import os
import subprocess as sp
import tempfile
from pathlib import Path
from engine import ROOT, FPS, plan, authorize, digest, require
from study import probe
from tram import draw as tram, FONT
from layers import draw as layers
from eclipse import draw as eclipse, SERIF, SANS
import numpy as np
import PIL


def draw(s, f, w, h):
    return {"tram": tram, "eclipse": eclipse, "layers": layers}[s["scene"]](s, f, w, h)


def build_id():
    return digest([PIL.__version__, np.__version__, *[Path(font).read_bytes().hex() for font in (FONT,SERIF,SANS)],
                   sp.check_output(["ffmpeg","-version"],text=True).splitlines()[0],
                   *[(ROOT/p).read_text() for p in ("engine.py","tram.py","studio.py","eclipse.py","optics.py","layers.py","stage_controls.py","mechanics.py")]])


def verify(path, size, n):
    v = next(v for v in probe(path)["streams"] if v["codec_type"] == "video")
    require([v["width"],v["height"]] == list(size) and int(v["nb_frames"]) == n
            and v["avg_frame_rate"] == "30/1", "Wrong output resolution, speed or length")
    sp.run(["ffmpeg","-v","error","-xerror","-i",str(path),"-f","null","-"],check=True)


def segment(s, a, b, size, dest):
    w,h = size
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        part = Path(tmp)/"part.mp4"
        cmd = ["ffmpeg","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{w}x{h}",
               "-r",str(FPS),"-i","-","-an","-c:v","libx264","-pix_fmt","yuv420p",
               "-preset","veryfast","-crf","16","-threads","3","-bf","0",str(part)]
        with sp.Popen(cmd, stdin=sp.PIPE) as p:
            with p.stdin as pipe:
                for f in range(a,b):
                    pipe.write(draw(s,f,w,h).tobytes())
            require(p.wait()==0, "Encoding failed")
        verify(part,size,b-a)
        os.replace(part,dest)


def make(job, mode, out, approval=None, limit=None, start=0):
    p = plan(job, build_id())
    if mode == "final":
        authorize(job,p["revision"],approval)
        require(start == 0 and limit is None,"Final export must cover the complete timeline")
    require(mode in ("stills","preview","final"),"Unknown mode")
    folder = Path(out)/job["project"]/job["episode"]
    work = folder/p["revision"]
    work.mkdir(parents=True,exist_ok=True)
    (work/"plan.json").write_text(json.dumps(p,indent=2))
    print("Revision",p["revision"],flush=True)
    shots = {s["id"]:s for s in p["shots"]}
    w,h = p["shots"][0]["size"]
    if mode=="stills":
        for s in shots.values():
            for f in sorted({0,s["frames"]//4,s["frames"]//2,3*s["frames"]//4,s["frames"]-1}):
                draw(s,f,w,h).save(work/f"{s['id']}-{f:06d}.jpg",quality=94)
        return work
    size = (w,h) if mode=="final" else (w//3,h//3)
    cache = folder/"chunks"
    cache.mkdir(exist_ok=True)
    files, new, offset = [], 0, 0
    require(start>=0 and (limit is None or limit>0),"Invalid preview interval")
    for c in p["chunks"]:
        length = c["end"]-c["start"]
        a = c["start"]+max(0,start-offset)
        b = c["end"] if limit is None else min(c["end"],c["start"]+start+limit-offset)
        offset += length
        if a>=b:
            continue
        dest = cache/(digest([c["key"],size,a,b])+".mp4")
        if dest.exists():
            try:
                verify(dest,size,b-a)
            except (ValueError,KeyError,sp.CalledProcessError):
                dest.unlink()
        if not dest.exists():
            segment(shots[c["shot"]],a,b,size,dest)
            new += 1
        files.append((dest.name,b-a))
    require(files,"Preview lies outside the timeline")
    label = "final" if mode=="final" else f"preview-{start}-{limit or 'end'}"
    dest = work/(label+".mp4")
    with tempfile.TemporaryDirectory(dir=cache) as tmp:
        manifest = Path(tmp)/"list.txt"
        manifest.write_text("".join(f"file '../{name}'\n" for name,_ in files))
        temp = Path(tmp)/"export.mp4"
        sp.run(["ffmpeg","-v","error","-f","concat","-safe","0","-i",str(manifest),
                "-c","copy","-movflags","+faststart",str(temp)],check=True)
        verify(temp,size,sum(n for _,n in files))
        os.replace(temp,dest)
    print(dest,"encoded",new,"reused",len(files)-new)
    return dest


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("job",type=Path)
    p.add_argument("mode",choices=["stills","preview","final"])
    p.add_argument("--out",default="out")
    p.add_argument("--approved")
    p.add_argument("--start",type=int,default=0)
    p.add_argument("--limit",type=int)
    a=p.parse_args()
    make(json.loads(a.job.read_text()),a.mode,a.out,a.approved,a.limit,a.start)

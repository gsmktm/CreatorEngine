"""Distributed integration test. Inputs are isolated from the main branch."""
import copy, hashlib, json, os, re, shutil, subprocess as sp, sys, time
from pathlib import Path
from PIL import Image, ImageDraw
import imageio_ffmpeg
from art import frame, font, WHITE, GOLD, INK

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from engine import balance, digest
D=Path("build")
OUT=Path("delivery")
PART=Path("parts")
FF=imageio_ffmpeg.get_ffmpeg_exe()
REV=hashlib.sha256(Path("rain/art.py").read_bytes()+Path(__file__).read_bytes()).hexdigest()


def save(path,data):
    path.write_text(json.dumps(data,indent=2))


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def cmd(*args):
    return sp.run([FF,"-hide_banner","-y",*map(str,args)],capture_output=True,text=True,check=True)


def load():
    return json.loads((D/"timeline.json").read_text())


def key(s,job):
    return digest([REV,s,job["art"],job["frames"],job["seed"],job["captions"],job["format"]])


def benchmark():
    job=load()
    assert job["fps"]==30 and job["format"]=="portrait"
    chunks=[]
    costs={}
    for i,s in enumerate(job["shots"]):
        s["number"]=i
        assert i==0 or s["start"]==prev
        prev=s["start"]+s["frames"]
        assert 1<s["frames"] and s["cues"][-1][1]<=s["frames"]/30
        frame(s,0,job)
        start=time.perf_counter()
        for j in (.24,.57,.87):
            im=frame(s,int(j*s["frames"]),job)
            assert im.size==(1080,1920)
        elapsed=(time.perf_counter()-start)/3
        code=key(s,job)
        # Distribute costly shots over workers while keeping short scenes together.
        n=max(1,round(s["frames"]/(55 if elapsed>.022 else 100)))
        for j in range(n):
            a,b=j*s["frames"]//n,(j+1)*s["frames"]//n
            item=dict(shot=i,a=a,b=b,key=digest([code,a,b]))
            costs[item["key"]]=(elapsed+.009)*(b-a)+.18
            chunks.append(item)
    assert prev==job["frames"]
    save(D/"timeline.json",job)
    bins=balance(chunks,costs,4)
    save(D/"schedule.json",dict(revision=digest(job),chunks=chunks,bins=bins))
    print("Predicted worker load",[round(w["cost"],2) for w in bins])


def encode(s,job,c,root):
    root.mkdir(exist_ok=True)
    target=root/(c["key"]+".mp4")
    temp=target.with_suffix(".tmp.mp4")
    start=time.perf_counter()
    args=[FF,"-hide_banner","-loglevel","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","1080x1920",
          "-framerate","30","-i","-","-an","-c:v","libx264","-threads","3","-crf","16","-preset","veryfast",
          "-pix_fmt","yuv420p","-bf","0","-video_track_timescale","30000",str(temp)]
    with sp.Popen(args, stdin=sp.PIPE) as proc:
        with proc.stdin as pipe:
            for f in range(c["a"],c["b"]):
                pipe.write(frame(s,f,job).tobytes())
        assert proc.wait()==0
    temp.replace(target)
    meta=dict(**c,sha=sha(target),seconds=round(time.perf_counter()-start,3))
    save(target.with_suffix(".json"),meta)
    return meta


def worker(index):
    job=load()
    schedule=json.loads((D/"schedule.json").read_text())
    assert digest(job)==schedule["revision"]
    for c in schedule["bins"][index]["chunks"]:
        s=job["shots"][c["shot"]]
        assert digest([key(s,job),c["a"],c["b"]])==c["key"]
        for attempt in range(2):
            try:
                print(index,encode(s,job,c,PART),flush=True)
                break
            except (BrokenPipeError,OSError,sp.SubprocessError):
                if attempt: raise


def collect(job,schedule):
    assert schedule["revision"]==digest(job)
    total=0
    ordered=[]
    for c in schedule["chunks"]:
        s=job["shots"][c["shot"]]
        assert total==s["start"]+c["a"] and c["b"]<=s["frames"] and c["a"]<c["b"]
        assert digest([key(s,job),c["a"],c["b"]])==c["key"]
        path=PART/(c["key"]+".mp4")
        item=json.loads(path.with_suffix(".json").read_text())
        assert item["sha"]==sha(path) and all(item[k]==v for k,v in c.items())
        total+=c["b"]-c["a"]
        ordered.append(item)
    assert total==job["frames"]
    return ordered


def mux(rows,name):
    listing=PART/"concat.txt"
    listing.write_text("".join("file '"+r["key"]+".mp4'\n" for r in rows))
    cmd("-loglevel","error","-f","concat","-safe","1","-i",listing,"-i",D/"mix.wav",
        "-map","0:v","-map","1:a","-c:v","copy","-af","loudnorm=I=-16:TP=-1.7:LRA=9,aresample=48000",
        "-c:a","aac","-b:a","160k","-movflags","+faststart",name)


def verify(path,job):
    info=cmd("-xerror","-i",path,"-map","0:v","-map","0:a","-af","volumedetect",
             "-progress","pipe:1","-f","null","-")
    count=int(re.findall(r"(?m)^frame=(\d+)",info.stdout)[-1])
    assert count==job["frames"] and "1080x1920" in info.stderr and "30 fps" in info.stderr
    assert "Audio: aac" in info.stderr
    peak=float(re.findall(r"max_volume: ([\-\d.]+) dB",info.stderr)[-1])
    assert -15<peak<0,peak
    # Decode mono samples independently to catch missing or truncated audio.
    audio=sp.check_output([FF,"-v","error","-i",str(path),"-map","0:a","-f","s16le","-ac","1","-ar","24000","-"])
    drift=len(audio)/48000-count/30
    assert abs(drift)<.05,drift
    return dict(frames=count,audio_delta_s=round(drift,4),peak_db=peak,sha256=sha(path))


def stamp(t):
    k=round(t*1000)
    return f"{k//3600000:02}:{k//60000%60:02}:{k//1000%60:02},{k%1000:03}"


def deliver():
    OUT.mkdir(exist_ok=True)
    job=load()
    sched=json.loads((D/"schedule.json").read_text())
    rows=collect(job,sched)
    master=OUT/"The-Eight-Ten.mp4"
    mux(rows,master)
    report=verify(master,job)
    report["per_worker_s"]=[round(sum(r["seconds"] for r in rows if r["key"] in {c["key"] for c in w["chunks"]}),2)
                            for w in sched["bins"]]
    # Actually edit, encode and check a replacement title. Keep the original master.
    edit=copy.deepcopy(job)
    target=3
    edit["shots"][target]["title"]="LOST UMBRELLA"
    revised=[]
    for c in rows:
        s=edit["shots"][c["shot"]]
        token=digest([key(s,edit),c["a"],c["b"]])
        if token==c["key"]:
            assert c["shot"]!=target
            revised.append(c)
        else:
            assert c["shot"]==target
            revised.append(encode(s,edit,dict(shot=target,a=c["a"],b=c["b"],key=token),PART))
    alt=PART/"revised.mp4"
    mux(revised,alt)
    assert verify(alt,edit)["sha256"]!=report["sha256"]
    report["edit_test"]={"reused_shots":7,"edited_shots":1,"changed_chunks":sum(a!=b for a,b in zip(rows,revised))}
    sheet=Image.new("RGB",(4*270,2*480),INK)
    srt=[]
    for i,s in enumerate(job["shots"]):
        t=(s["start"]+round(dict(book=.90,clerk=.38,returning=.86).get("returning" if s["id"]=="return" else s["id"],.57)*s["frames"]))/30
        cmd("-loglevel","error","-ss",t,"-i",master,"-frames:v","1","-vf","scale=270:480",PART/"sample.png")
        with Image.open(PART/"sample.png") as img:
            sheet.paste(img,((i%4)*270,(i//4)*480))
        for a,b,line in s["cues"]:
            off=s["start"]/30
            srt.append(f"{len(srt)+1}\n{stamp(a+off)} --> {stamp(b+off)}\n{line}\n")
    # Review the entry and release around each composition as well.
    book=Image.new("RGB",(8*135,3*240),INK)
    for i,s in enumerate(job["shots"]):
        for j,u in enumerate((.09,.43,.82)):
            t=(s["start"]+round(u*s["frames"]))/30
            cmd("-loglevel","error","-ss",t,"-i",master,"-frames:v","1","-vf","scale=135:240",PART/"sample.png")
            with Image.open(PART/"sample.png") as img:
                book.paste(img,(i*135,j*240))
    book.save(OUT/"Motion.jpg",quality=90)
    import base64
    print("MOTION",base64.b64encode((OUT/"Motion.jpg").read_bytes()).decode())
    sheet.save(OUT/"Storyboard.jpg",quality=92)
    (OUT/"Dialogue.srt").write_text("\n".join(srt))
    save(OUT/"QA.json",report)
    save(OUT/"Timeline.json",job)
    print("QA",json.dumps(report))
    import base64, io
    b=io.BytesIO()
    sheet.resize((880,782)).save(b,format="JPEG",quality=88)
    print("CONTACT",base64.b64encode(b.getvalue()).decode())
    clip=sp.check_output([FF,"-v","error","-i",str(master),"-t","40","-ar","16000","-ac","1","-f","mp3","-b:a","40k","-"])
    print("SPEECH",base64.b64encode(clip).decode())


if __name__=="__main__":
    try:
        if sys.argv[1]=="plan": benchmark()
        elif sys.argv[1]=="render": worker(int(sys.argv[2]))
        elif sys.argv[1]=="join": deliver()
        else: raise ValueError("Unknown command")
    except sp.CalledProcessError as e:
        print(str(e.stderr)[-1600:])
        raise

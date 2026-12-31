"""Select explicit replacement intervals once, then default to a fresh render."""
import json, os, subprocess, sys
from pathlib import Path

def query(path):
    return json.loads(subprocess.check_output(["gh","api","repos/"+os.environ["GITHUB_REPOSITORY"]+"/actions/"+path]))

def select(spec):
    ranges=spec["ranges"]
    prior=""
    selected=ranges
    if spec.get("base") and spec.get("parent",spec["base"])==os.environ.get("PARENT"):
        run=str(int(spec["run"]))
        info=query("runs/"+run)
        assets=query("runs/"+run+"/artifacts?per_page=100")["artifacts"]
        names={a["name"] for a in assets if not a["expired"]}
        if (info["conclusion"]=="success" and info["head_sha"]==spec["base"]
                and info["head_branch"]==os.environ["GITHUB_REF_NAME"]
                and {"chunk-"+k for k in ranges}<=names):
            prior=run
            selected=spec["replace"]
            if not selected or not set(selected)<=set(ranges): raise ValueError("Invalid pickup")
    print("Reuse from",prior or "none","render",selected)
    with open(os.environ["GITHUB_OUTPUT"],"a") as result:
        print("ranges="+json.dumps(selected),file=result)
        print("prior="+prior,file=result)

def verify(spec,folder):
    import av
    end=0
    expected=set()
    for key in spec["ranges"]:
        a,b=map(int,key.split())
        assert end==a and b>a
        path=folder/f"{a:04d}.mp4"
        expected.add(path)
        with av.open(str(path)) as media:
            v=media.streams.video[0]
            assert (v.frames,v.width,v.height,v.average_rate)==(b-a,spec["width"],spec["height"],spec["fps"])
        end=b
    assert set(folder.glob("*.mp4"))==expected and end==spec["frames"]

if __name__=="__main__":
    spec=json.loads(Path(sys.argv[1]).read_text())
    if len(sys.argv)==2: select(spec)
    else: verify(spec,Path(sys.argv[2]))

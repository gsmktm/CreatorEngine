"""Optional preflight on delivered artwork. Content and style still require review."""
from pathlib import Path
import json, sys
from PIL import Image
import numpy as np

def inspect(image,request):
    issues=[]
    rgba=np.asarray(image.convert("RGBA"))
    alpha=rgba[:,:,3]
    bounds=image.convert("RGBA").getchannel("A").getbbox()
    if bounds is None: return ["empty"]
    x,y,r,b=bounds
    w,h=request["minimumContentPixels"]
    if r-x<w or b-y<h: issues.append("insufficient content resolution")
    if request["transparent"]:
        if alpha.min()!=0: issues.append("missing transparent backing")
        if x*y==0 or r==image.width or b==image.height: issues.append("check clipped edge")
        red,green,blue=rgba[:,:,:3].astype(np.int16).transpose(2,0,1)
        if np.count_nonzero((alpha>8)&(alpha<247)&(green>np.maximum(red,blue)+36))>8:
            issues.append("inspect green edge pixels, including intentional green")
    elif alpha.min()<255: issues.append("hole in background")
    return issues

if __name__=="__main__":
    plan=json.loads(Path(sys.argv[1]).read_text())
    folder=Path(sys.argv[2]).resolve()
    failures={}
    for job in plan["jobs"]:
        if not job["request"]: continue
        path=(folder/(job["id"]+".png")).resolve()
        if not path.is_relative_to(folder): raise ValueError("Outside artwork folder")
        if not path.exists(): failures[job["id"]]=["missing"]
        else:
            with Image.open(path) as image:
                issues=inspect(image,job["request"])
                if issues: failures[job["id"]]=issues
    print(json.dumps(failures,indent=2))
    sys.exit(int(bool(failures)))

"""Camera-facing artwork in world space. A layer has independent motion and a fixed Z."""
import json
from bisect import bisect_right
import stage_controls
import hashlib
import math
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from optics import Camera, slide

MEDIA = Path("media")


def asset(name):
    path = (MEDIA / name).resolve(strict=True)
    if not path.is_relative_to(MEDIA.resolve()) or path.suffix.lower() not in (".png",".jpg",".jpeg"):
        raise ValueError("Choose a PNG or JPEG under media/")
    return path


def fingerprint(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def numbers(values, count):
    return (isinstance(values,list) and len(values)==count and
            all(type(x) in (int,float) and math.isfinite(x) for x in values))


CURVES=json.loads(Path(__file__).with_name("motion-curves.json").read_text())


def measured_progress(samples,t):
    index=bisect_right(samples,[t,float("inf")])
    if index==0: return samples[0][1]
    if index==len(samples): return samples[-1][1]
    a,b=samples[index-1:index+1]
    return a[1]+(b[1]-a[1])*(t-a[0])/(b[0]-a[0])


def prepare(s):
    if not isinstance(s["layers"],list) or not s["layers"]:
        raise ValueError("Provide at least one layer")
    for key in ("camera_from","camera_to"):
        if not numbers(s[key],4):
            raise ValueError("Camera requires x, y, z and roll degrees")
    items=[]
    for p in s["layers"]:
        if set(p)-{"position_curve","controls","screen_window"} != {"file","z","width","from","to"}:
            raise ValueError("Expected file, z, width, from and to")
        if not numbers([p["z"],p["width"]],2) or p["width"]<=0:
            raise ValueError("Check layer depth and positive width")
        if not all(numbers(p[k],4) and 0<=p[k][3]<=1 for k in ("from","to")):
            raise ValueError("Layer keys require x, y, rotation degrees, opacity 0 to 1")
        if p["z"] <= max(s[k][2] for k in ("camera_from","camera_to")):
            raise ValueError("Layer intersects camera plane")
        item=dict(p,sha256=fingerprint(asset(p["file"])))
        if "controls" in p:
            item["controls"]=stage_controls.prepare(p["controls"])
        if "position_curve" in p:
            name=p["position_curve"]
            if isinstance(name,str) and name in CURVES:
                samples=CURVES[name]["samples"]
            elif isinstance(name,dict) and name.get("source"):
                samples=name.get("samples")
            else:
                raise ValueError("Choose a known curve or include a sourced curve")
            if (not isinstance(samples,list) or len(samples)<2 or
                not all(numbers(pair,2) for pair in samples) or samples[0][0]!=0 or
                samples[-1][0]!=1 or any(a[0]>=b[0] for a,b in zip(samples,samples[1:]))):
                raise ValueError("Curve times must increase from zero to one")
            item["samples"]=samples
        items.append(item)
    return sorted(items,key=lambda p:-p["z"])


@lru_cache(maxsize=12)
def artwork(path, sha):
    if fingerprint(path)!=sha:
        raise ValueError("Artwork changed after planning")
    with Image.open(path) as img:
        return img.convert("RGBA")


def mix(a,b,t):
    return [v+(w-v)*t for v,w in zip(a,b)]


def draw(s,f,w,h):
    tech = s["settings"]["techniques"]
    t = slide(f/(s["frames"]-1),ease="ease" in tech)
    x,y,z,roll = mix(s["camera_from"],s["camera_to"],t if "depth" in tech else 0)
    cam=Camera(w,h,x,y,z,math.radians(roll))
    result=Image.new("RGBA",(w,h),s["sky"])
    for p in s["layers"]:
        a,b,angle,alpha = mix(p["from"],p["to"],t)
        if "samples" in p:
            position=measured_progress(p["samples"],f/(s["frames"]-1))
            a,b=mix(p["from"][:2],p["to"][:2],position)
        if alpha==0:
            continue
        u,v,width=cam.project(a,b,p["z"],p["width"])
        img=artwork(asset(p["file"]),p["sha256"])
        if p.get("controls"):
            img=stage_controls.decorate(img,p["controls"],f)
        # Inverse affine sampling projects the original artwork directly into the viewport.
        rad=math.radians(angle+roll)
        c=math.cos(rad)*img.width/width
        d=math.sin(rad)*img.width/width
        mat=(c,d,img.width/2-c*u-d*v,-d,c,img.height/2+d*u-c*v)
        tile=img.transform((w,h),Image.Transform.AFFINE,mat,Image.Resampling.BICUBIC)
        if alpha!=1:
            tile.putalpha(tile.getchannel("A").point(lambda k: k*alpha))
        if "screen_window" in p:
            bounds=[stage_controls.track(value,f) for value in p["screen_window"]]
            if len(bounds)!=4 or not all(math.isfinite(v) for v in bounds):
                raise ValueError("Screen window needs four finite normalized bounds")
            left,top,right,bottom=[max(0,min(1,v)) for v in bounds]
            box=(round(left*w),round(top*h),round(right*w),round(bottom*h))
            if box[2]>box[0] and box[3]>box[1]:
                result.alpha_composite(tile.crop(box),dest=box[:2])
        else:
            result.alpha_composite(tile)
    if s["settings"]["captions"]:
        d=ImageDraw.Draw(result)
        font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",round(min(w,h)*.05))
        if d.textlength(s["caption"],font=font)>.9*w:
            raise ValueError("Caption overflows. Split the line.")
        d.text((w/2,.86*h),s["caption"],font=font,anchor="mm",fill="white",
               stroke_width=max(1,round(min(w,h)*.003)),stroke_fill="#051222")
    return result.convert("RGB")

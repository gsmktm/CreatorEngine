"""Animate a layer in its own pixel coordinates before projecting it through the camera."""
from functools import lru_cache
from math import cos, sin, radians, atan2, hypot, acos
from pathlib import Path
import hashlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageColor

def track(keys,frame):
    if isinstance(keys,(float,int)): return keys
    if not keys: raise ValueError("Empty keyframe track")
    for (a,x),(b,y) in zip(keys,keys[1:]):
        if b<=a: raise ValueError("Keyframes must increase")
        if frame<=b:
            t=max(0,(frame-a)/(b-a))
            return x+(y-x)*t
    return keys[-1][1]

def points(parts,frame,contacts=()):
    joints={}
    overrides={}
    active={c["first"]:c for c in contacts if c["in"]<=frame<c["out"]}
    by_id={p["id"]:p for p in parts}
    for piece in parts:
        name=piece["id"]
        if name in joints: raise ValueError("Duplicate joint")
        px,py,rotation=joints[piece["parent"]] if piece.get("parent") else (0,0,0)
        dx,dy=piece["anchor"]
        x=px+cos(rotation)*dx-sin(rotation)*dy
        y=py+sin(rotation)*dx+cos(rotation)*dy
        angle=overrides.get(name,radians(track(piece["angle"],frame)))
        if name in active:
            cue=active[name]
            child=by_id[cue["second"]]
            if child["parent"]!=name: raise ValueError("Contact requires adjacent joints")
            dx,dy=child["anchor"]
            ex,ey=cue["tip"]
            a,b=hypot(dx,dy),hypot(ex,ey)
            tx,ty=track(cue["x"],frame)-x,track(cue["y"],frame)-y
            distance=hypot(tx,ty)
            if min(a,b,distance)<=0 or distance>a+b+1e-7 or distance<abs(a-b)-1e-7:
                raise ValueError("Contact target outside the chain's reach")
            bend=acos(max(-1,min(1,(distance**2-a*a-b*b)/(2*a*b))))*cue.get("bend",1)
            heading=atan2(ty,tx)-atan2(b*sin(bend),a+b*cos(bend))
            angle=heading-atan2(dy,dx)-rotation
            overrides[child["id"]]=heading+bend-atan2(ey,ex)-(rotation+angle)
        joints[name]=(x,y,rotation+angle)
    return joints

def rig(atlas,spec,frame):
    result=Image.new("RGBA",tuple(spec["canvas"]))
    joints=points(spec["parts"],frame,spec.get("contacts",[]))
    for part in spec["parts"]:
        if not part.get("in",0)<=frame<part.get("out",float("inf")): continue
        x,y,a=joints[part["id"]]
        sprite=atlas.crop(tuple(part["crop"]))
        ox,oy=part["pivot"]
        c,s=cos(a),sin(a)
        matrix=(c,s,ox-c*x-s*y,-s,c,oy+s*x-c*y)
        result.alpha_composite(sprite.transform(result.size,Image.Transform.AFFINE,matrix,Image.Resampling.BICUBIC))
    return result

def font_path(name):
    root=Path("media").resolve()
    p=(root/name).resolve(strict=True)
    if not p.is_relative_to(root) or p.suffix.lower() not in (".ttf",".otf"):
        raise ValueError("Choose a project font under media/")
    return p

def font_digest(name):
    return hashlib.sha256(font_path(name).read_bytes()).hexdigest()

@lru_cache(maxsize=32)
def font(name,digest,size):
    if font_digest(name)!=digest: raise ValueError("Project font changed")
    return ImageFont.truetype(str(font_path(name)),size)

def decorate(image,spec,frame):
    if "rig" in spec: image=rig(image,spec["rig"],frame)
    else: image=image.copy()
    for cue in spec.get("type",[]):
        if not cue["in"]<=frame<cue["out"]: continue
        face=font(cue["font"],cue["font_sha"],cue["size"])
        label=cue["text"]
        reveal=cue.get("reveal_frames",0)
        if reveal: label=label[:min(len(label),int(len(label)*(frame-cue["in"]+1)/reveal))]
        d=ImageDraw.Draw(image)
        x,y=cue["baseline"]
        spacing=cue.get("tracking",0)
        if not spacing: d.text((x,y),label,font=face,fill=cue["color"],anchor="ls")
        else:
            for i,char in enumerate(label):
                d.text((x+face.getlength(label[:i])+i*spacing,y),char,font=face,fill=cue["color"],anchor="ls")
    if spec.get("lights"):
        data=np.asarray(image)
        h,w=data.shape[:2]
        y,x=np.ogrid[:h,:w]
        gain=np.full((h,w,3),spec.get("ambient",1.0),dtype=np.float32)
        for light in spec["lights"]:
            cx,cy=[track(light[k],frame) for k in ("x","y")]
            radius=track(light["radius"],frame)
            if radius<=0: raise ValueError("Light radius must be positive")
            field=np.exp(-((x-cx)**2+(y-cy)**2)/(2*radius**2))*track(light["strength"],frame)
            gain+=field[:,:,None]*(np.array(ImageColor.getrgb(light["color"]))/255)
        result=data.copy()
        result[:,:,:3]=np.clip(data[:,:,:3]*gain,0,255)
        image=Image.fromarray(result)
    return image

def prepare(spec):
    if set(spec)-{"rig","type","lights","ambient"}: raise ValueError("Unknown layer control")
    result=dict(spec)
    if "type" in spec:
        result["type"]=[dict(c,font_sha=font_digest(c["font"])) for c in spec["type"]]
        for c in result["type"]:
            if not 0<=c["in"]<c["out"] or c["size"]<1: raise ValueError("Invalid type cue")
    if "rig" in spec: points(spec["rig"]["parts"],0)
    return result

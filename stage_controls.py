"""Animate a layer in its own pixel coordinates before projecting it through the camera."""
from functools import lru_cache
from math import cos, sin, radians, atan2, hypot, acos
from pathlib import Path
import hashlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageColor, ImageFilter, ImageChops

from mechanics import loop, cable

def track(keys,frame):
    if isinstance(keys,dict): return loop(keys,frame)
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
        dx,dy=xy(piece["anchor"],frame)
        x=px+cos(rotation)*dx-sin(rotation)*dy
        y=py+sin(rotation)*dx+cos(rotation)*dy
        angle=overrides.get(name,radians(track(piece["angle"],frame)))
        if name in active:
            cue=active[name]
            child=by_id[cue["second"]]
            if child["parent"]!=name: raise ValueError("Contact requires adjacent joints")
            dx,dy=xy(child["anchor"],frame)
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
    for link in spec.get("links",[]):
        ends=[]
        for endpoint in (link["left"],link["right"]):
            x,y,angle=joints[endpoint["part"]]
            dx,dy=endpoint["offset"]
            ends.append((x+cos(angle)*dx-sin(angle)*dy,y+sin(angle)*dx+cos(angle)*dy))
        path=cable(*ends,track(link["length"],frame),link.get("links",24),track(link.get("wind",0),frame))
        ImageDraw.Draw(result).line(path,link["color"],link.get("width",2))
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

def xy(pair,frame):
    return tuple(track(channel,frame) for channel in pair)


def cord_points(cue,frame):
    """Analytic damped impulse, evaluated independently at any frame."""
    left,right=(np.array(xy(cue[key],frame)) for key in ("left","right"))
    if "length" in cue:
        return cable(left,right,track(cue["length"],frame),cue["links"],track(cue.get("wind",0),frame))
    offset=np.array([0.,track(cue["sag"],frame)])
    for hit in cue.get("impulses",[]):
        age=(frame-hit["frame"])/30
        if age>=0:
            offset+=np.array(hit["amplitude"])*np.exp(-age*hit["decay"])*np.sin(2*np.pi*hit["hz"]*age)
    return [tuple((1-u)*left+u*right+4*u*(1-u)*offset) for u in np.linspace(0,1,cue["links"]+1)]


def perspective(image,corners,frame):
    """Map the plane boundaries to clockwise destination corners."""
    dest=np.array([xy(pair,frame) for pair in corners],dtype=float)
    if dest.shape!=(4,2): raise ValueError("Four corners required")
    edges=np.roll(dest,-1,axis=0)-dest
    following=np.roll(edges,-1,axis=0)
    if np.any(edges[:,0]*following[:,1]-edges[:,1]*following[:,0]<=1e-6):
        raise ValueError("Corner pin folded or edge-on")
    w,h=image.size
    system=[]
    target=[]
    for (x,y),(u,v) in zip(dest,[(0,0),(w,0),(w,h),(0,h)]):
        system.extend(([x,y,1,0,0,0,-x*u,-y*u],[0,0,0,x,y,1,-x*v,-y*v]))
        target.extend((u,v))
    inverse=np.linalg.solve(system,target)
    return image.transform(image.size,Image.Transform.PERSPECTIVE,inverse,Image.Resampling.BICUBIC)


def finish_plane(image,spec,frame):
    if "corners" in spec:
        image=perspective(image,spec["corners"],frame)
    if "focus_radius" in spec:
        radius=track(spec["focus_radius"],frame)
        if radius<0: raise ValueError("Focus radius must be nonnegative")
        if radius:
            image=image.convert("RGBa").filter(ImageFilter.GaussianBlur(radius)).convert("RGBA")
    if "streak" in spec:
        dx,dy=xy(spec["streak"],frame)
        if dx or dy:
            source=image.convert("RGBa")
            total=np.zeros((image.height,image.width,4),np.float32)
            for fraction in np.linspace(-.5,.5,9):
                sampling=(1,0,dx*fraction,0,1,dy*fraction)
                total+=np.asarray(source.transform(image.size,Image.Transform.AFFINE,sampling,Image.Resampling.BILINEAR))
            image=Image.fromarray(np.uint8(np.rint(total/9)),"RGBa").convert("RGBA")
    if "window" in spec:
        x0,y0,x1,y1=[track(v,frame) for v in spec["window"]]
        mask=Image.new("L",image.size)
        if x1>x0 and y1>y0:
            ImageDraw.Draw(mask).rectangle((x0,y0,x1-1,y1-1),fill=255)
        image.putalpha(ImageChops.multiply(image.getchannel("A"),mask))
    return image


def decorate(image,spec,frame):
    if "rig" in spec: image=rig(image,spec["rig"],frame)
    else: image=image.copy()
    for cord in spec.get("cords",[]):
        coords=cord_points(cord,frame)
        pen=ImageDraw.Draw(image)
        pen.line(coords,fill=cord["color"],width=cord.get("width",2))
        radius=cord.get("bead_radius",0)
        if radius:
            for x,y in coords:
                pen.ellipse((x-radius,y-radius,x+radius,y+radius),fill=cord.get("bead_color",cord["color"]))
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
    return finish_plane(image,spec,frame)

def prepare(spec):
    if set(spec)-{"rig","type","lights","ambient","cords","corners","focus_radius","streak","window"}: raise ValueError("Unknown layer control")
    for cord in spec.get("cords",[]):
        if not 2<=cord["links"]<=256 or any(h["decay"]<=0 or h["hz"]<=0 for h in cord.get("impulses",[])): raise ValueError("Invalid cord sampling or damping")
    result=dict(spec)
    if "type" in spec:
        result["type"]=[dict(c,font_sha=font_digest(c["font"])) for c in spec["type"]]
        for c in result["type"]:
            if not 0<=c["in"]<c["out"] or c["size"]<1: raise ValueError("Invalid type cue")
    if "rig" in spec: points(spec["rig"]["parts"],0)
    return result

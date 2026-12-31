"""Side-view equine rig. Positions use atlas pixels. All poses support random access."""
from pathlib import Path
from functools import lru_cache
from math import sin,cos,radians,tau,pi
import numpy as np
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from mechanics import cycle as periodic, cable
from PIL import Image, ImageDraw, ImageEnhance

from workshop.motion import despill, ribbon, joint_patch

@lru_cache(None)
def atlas():
    original = Image.open(Path(__file__).with_name("parts.png"))
    y,x = np.indices((original.height, original.width))
    cleaned = despill(original,(y>550)&(x>=432)&(x<1140))
    hair = np.asarray(cleaned,dtype=np.int16)[:534,920:]
    visible = hair[:,:,3] > 10
    spill = (hair[:,:,1] - np.maximum(hair[:,:,0],hair[:,:,2]))[visible]
    assert len(spill) and spill.max() <= 1, "Green spill in tail matte"
    return cleaned

@lru_cache(None)
def cut(box):
    return atlas().crop(box)

def turn(point,angle):
    x,y=point
    a=radians(angle)
    return np.array((x*cos(a)-y*sin(a),x*sin(a)+y*cos(a)))

def attach(canvas,image,root,pivot,angle=0,scale=1,shade=1):
    if shade!=1: image=ImageEnhance.Brightness(image).enhance(shade)
    w,h=image.size
    bounds=np.array([turn((x-pivot[0],y-pivot[1]),angle)*scale for x in (0,w) for y in (0,h)])
    corner=np.floor(bounds.min(0))
    size=tuple(np.ceil(bounds.max(0)-corner).astype(int))
    c,s=cos(radians(angle))/scale,sin(radians(angle))/scale
    x,y=turn(corner,-angle)/scale+pivot
    tile=image.transform(size,Image.Transform.AFFINE,(c,s,x,-s,c,y),Image.Resampling.BICUBIC)
    canvas.alpha_composite(tile,tuple(np.rint(root+corner).astype(int)))

# Absolute angles of upper segment, cannon and hoof at eight stride phases.
FRONT=[(45,32,10),(40,43,16),(19,26,8),(-4,2,-10),(-30,-32,-30),(-26,-65,-56),(4,-68,-71),(31,-24,-24)]
BACK=[(-26,-38,-24),(-18,-26,-12),(0,12,7),(23,40,31),(36,50,35),(31,27,10),(1,-5,-22),(-19,-27,-30)]
@lru_cache(None)
def rounded(box, a, b, i):
    def local(joint,r):
        return (joint[0]-box[0],joint[1]-box[1],r)
    return joint_patch(cut(box),local(a,35) if i else None,local(b,35) if i<2 else None)

def pose(keys,phase):
    return tuple(periodic(axis,phase) for axis in zip(*keys))

def limb(surface,base,phase,hind,shade):
    if hind:
        joints=[(331,602),(371,751),(328,900),(280,985)]
        sections=[(225,539,427,778),(280,724,427,925),(228,871,389,1008)]
    else:
        joints=[(134,598),(112,730),(104,885),(52,983)]
        sections=[(60,539,211,759),(58,705,162,909),(6,858,155,1008)]
    angles=pose(BACK if hind else FRONT,phase)
    root=np.array(base,dtype=float)
    scale=1.0
    for i,box in enumerate(sections):
        pivot=np.subtract(joints[i],box[:2])
        attach(surface,rounded(box,joints[i],joints[i+1],i),root,pivot,angles[i],scale,shade)
        step=turn(np.subtract(joints[i+1],joints[i]),angles[i])*scale
        assert abs(np.linalg.norm(step)-scale*np.linalg.norm(np.subtract(joints[i+1],joints[i])))<.001
        root+=step
    return root

@lru_cache(48)
def horse(phase):
    surface=Image.new("RGBA",(1830,1210))
    for hind,x in [(True,960),(False,450)]:
        limb(surface,(x,540),phase+.205,hind,.62)
    body=cut((0,0,1536,534))
    tail=Image.new("RGBA",(640,635))
    tail.paste(body.crop((920,0,1536,534)),(0,50))
    attach(surface,body.crop((0,0,920,534)),np.array([110,82]),(0,0))
    # Keep the hip at full scale and fit the free hair inside its clearance.
    flowing = ribbon(tail,80,608,phase,39)
    trimmed = Image.new("RGBA",(422,635))
    trimmed.paste(flowing.crop((0,0,128,635)),(0,0))
    trimmed.paste(flowing.crop((128,0,640,635)).resize((294,635),Image.Resampling.LANCZOS),(128,0))
    attach(surface,trimmed,np.array([1030,32]),(0,0))
    for hind,x in [(True,1000),(False,485)]:
        limb(surface,(x,551),phase,hind,1)
    return surface

def rig(phase, swing=0):
    surface=Image.new("RGBA",(2600,1400))
    anchor=np.array([1560,260+23*sin(tau*phase-.8)])
    attach(surface,cut((432,539,1140,1010)),anchor,(0,0),0,1.23)
    wheel=cut((1144,605,1528,990))
    for point,scale in [((187,554),.56),((684,542),1.03)]:
        attach(surface,wheel,anchor+point,(192,192),-360*phase,scale)
    # Flower strand shares the moving roof anchors.
    d=ImageDraw.Draw(surface)
    flowers=cable(anchor+[248,76],anchor+[423,76],205,26,swing+.28*sin(tau*phase-.65))
    for i,(x,y) in enumerate(flowers):
        d.ellipse((x-7,y-7,x+7,y+7),fill=("#ce531f" if i%2 else "#ffbf49"),outline="#844618",width=2)
    hand=anchor+np.array([277,239])
    for offset,depth,lag in [(36,.91,.31),(318,1,0)]:
        cycle=phase+lag
        root=np.array([offset,137+110*(depth-.88)*6+28*sin(tau*cycle-.6)])
        angle=2.2*sin(tau*cycle+.4)-3
        def world(p): return root+turn(p,angle)*depth
        if world((1452,100))[0] >= hand[0]-15:
            raise ValueError("Tail clearance at driver")
        attach(surface,horse(cycle),root,(0,0),angle,depth,.82 if lag else 1)
        d=ImageDraw.Draw(surface)
        for point,end in [((266,322),hand),((505,422),anchor+[50,428])]:
            start=world(point)
            pts=cable(start,end,np.linalg.norm(end-start)+1.2,32)
            d.line(pts,fill="#49261c",width=12)
            d.line(pts,fill="#ae4924",width=5)
    return surface

if __name__=="__main__":
    import io,base64
    art = Image.open(Path(__file__).with_name("theatre.png")).convert("RGBA")
    print("ALPHA",art.getchannel("A").getextrema(),art.getpixel((0,0)))
    flat=Image.new("RGB",art.size,"#10273c")
    flat.paste(art,mask=art.getchannel("A"))
    flat.thumbnail((600,400))
    test=io.BytesIO()
    flat.save(test,"JPEG")
    print("THEATRE",base64.b64encode(test.getvalue()).decode())
    board=Image.new("RGB",(1350,1080),"#384654")
    for i in range(8):
        scene=rig(i/8)
        scene.thumbnail((675,270),Image.Resampling.LANCZOS)
        board.paste(scene,(i%2*675+80,i//2*270),scene)
    sky=Image.open(Path(__file__).with_name("sky.png")).convert("RGB").resize((720,1280))
    group=rig(.03)
    group.thumbnail((765,440),Image.Resampling.LANCZOS)
    sky.paste(group,(-24,345),group)
    detail=io.BytesIO()
    sky.save(detail,"JPEG",quality=91)
    print("DETAIL",base64.b64encode(detail.getvalue()).decode())
    buffer=io.BytesIO()
    board.save(buffer,"JPEG",quality=87)
    print("POSES",base64.b64encode(buffer.getvalue()).decode())

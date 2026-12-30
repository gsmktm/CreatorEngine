"""Side-view equine rig. Positions use atlas pixels. All poses support random access."""
from pathlib import Path
from functools import lru_cache
from math import sin,cos,radians,tau,pi
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance

@lru_cache(None)
def atlas():
    a=np.asarray(Image.open(Path(__file__).with_name("parts.png")).convert("RGB"),dtype=float)
    red,green,blue=a.transpose(2,0,1)
    other=np.maximum(red,blue)
    alpha=np.clip((118-green+other)*2.65,0,255)
    # Preserve the dark green paint on the carriage.
    a[:,:,1]=np.where(green-other>55,other,green)
    return Image.fromarray(np.dstack((a,alpha)).astype(np.uint8))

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
FRONT=[(43,41,35),(22,29,24),(-11,8,4),(-33,-22,-31),(-16,-64,-74),(12,-86,-69),(46,-61,-36),(58,0,9)]
BACK=[(-28,-21,-18),(-17,-10,-5),(5,32,38),(29,53,48),(31,26,14),(12,2,-1),(-12,-6,-4),(-24,-16,-12)]
def pose(keys,phase):
    x=phase%1*len(keys)
    n=int(x)
    t=x-n
    a,b,c,d=[np.array(keys[(n+i)%len(keys)]) for i in (-1,0,1,2)]
    return .5*(2*b+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3)

def limb(surface,base,phase,hind,shade):
    if hind:
        joints=[(331,602),(371,751),(328,900),(280,985)]
        sections=[(225,539,427,778),(280,724,427,925),(228,871,389,1008)]
    else:
        joints=[(134,598),(112,730),(104,885),(52,983)]
        sections=[(60,539,211,759),(58,705,162,909),(6,858,155,1008)]
    angles=pose(BACK if hind else FRONT,phase)
    root=np.array(base,dtype=float)
    scale=1.19
    for i,box in enumerate(sections):
        pivot=np.subtract(joints[i],box[:2])
        attach(surface,cut(box),root,pivot,angles[i],scale,shade)
        step=turn(np.subtract(joints[i+1],joints[i]),angles[i])*scale
        assert abs(np.linalg.norm(step)-scale*np.linalg.norm(np.subtract(joints[i+1],joints[i])))<.001
        root+=step
    return root

def horse(phase):
    surface=Image.new("RGBA",(1830,1210))
    for hind,x in [(True,960),(False,450)]:
        limb(surface,(x,540),phase+.135,hind,.62)
    attach(surface,cut((0,0,1536,534)),np.array([110,82]),(0,0))
    for hind,x in [(True,1000),(False,485)]:
        limb(surface,(x,551),phase,hind,1)
    return surface

def rig(phase):
    surface=Image.new("RGBA",(2600,1400))
    anchor=np.array([1560,260+23*sin(tau*phase-.8)])
    attach(surface,cut((432,539,1140,1010)),anchor,(0,0),0,1.23)
    wheel=cut((1144,605,1528,990))
    for point,scale in [((187,554),.56),((684,542),1.03)]:
        attach(surface,wheel,anchor+point,(192,192),-360*phase,scale)
    # Flower strand shares the moving roof anchors.
    d=ImageDraw.Draw(surface)
    for i in range(27):
        u=i/26
        x,y=anchor+[236+347*u+17*sin(tau*phase)*sin(pi*u),94+87*sin(pi*u)+10*cos(tau*phase)*sin(pi*u)]
        d.ellipse((x-10,y-10,x+10,y+10),fill=("#ce531f" if i%2 else "#ffbf49"),outline="#844618",width=2)
    hand=anchor+np.array([277,239])
    for offset,depth,lag in [(0,.88,.18),(280,1,0)]:
        cycle=phase+lag
        root=np.array([offset,125+130*(depth-.88)*6+34*sin(tau*cycle)])
        angle=3*sin(tau*cycle+.4)-4
        def world(p): return root+turn(p,angle)*depth
        attach(surface,horse(cycle),root,(0,0),angle,depth,.82 if lag else 1)
        d=ImageDraw.Draw(surface)
        for point,end in [((260,333),hand),((505,422),anchor+[50,428])]:
            start=world(point)
            pts=[tuple(start*(1-t)+end*t+[0,48*t*(1-t)]) for t in np.linspace(0,1,32)]
            d.line(pts,fill="#49261c",width=12)
            d.line(pts,fill="#ae4924",width=5)
    return surface

if __name__=="__main__":
    import io,base64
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

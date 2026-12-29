"""A photographic paper theatre. Coordinates use 1080 x 1920 screen pixels."""
from PIL import Image,ImageDraw,ImageFilter,ImageFont,ImageOps,ImageChops
from functools import lru_cache
from pathlib import Path
from math import sin,cos,pi,exp
import numpy as np
W,H=1080,1920
INK="#1e2526"
WHITE="#fff5d9"
GOLD="#f8cf80"
RED="#af231f"
def ease(u,a=0,b=1):
    u=max(0,min(1,(u-a)/(b-a)))
    return u*u*(3-2*u)
def out(u,a,b): return 1-(1-max(0,min(1,(u-a)/(b-a))))**4
@lru_cache(None)
def font(size,name="specialelite"):
    return ImageFont.truetype("build/"+name+".ttf",size)
def word(im,x,y,msg,sz,color=INK,face="specialelite",anchor="mm",stroke=0):
    ImageDraw.Draw(im).text((x,y),msg,font=font(sz,face),fill=color,anchor=anchor,stroke_width=stroke,stroke_fill=color)
@lru_cache(None)
def plate(i):
    with Image.open(Path("rain",("atlas" if i<4 else "props")+".png")) as src:
        a=src.width//2
        x=i%2*a
        y=i//2%2*a
        im=src.convert("RGB").crop((x+3,y+3,x+a-3,y+a-3))
    if i in (1,4,5):
        rgb=np.array(im,dtype=float)
        r,g,b=rgb.transpose(2,0,1)
        alpha=np.clip((94-(g-np.maximum(r,b)))*3.9,0,255)
        rgb[:,:,1]=np.minimum(g,np.maximum(r,b)+7)
        im=Image.fromarray(np.dstack([rgb,alpha]).astype("uint8"))
        if i==1: im=im.crop((232,4,385,618))
    return im

def view(bg,side,x=.5,y=.5):
    v=bg.width/side
    a=bg.width*x-W*v/2
    b=bg.height*y-H*v/2
    a=min(max(a,0),bg.width-W*v)
    b=min(max(b,0),bg.height-H*v)
    return bg.transform((W,H),Image.Transform.AFFINE,(v,0,a,0,v,b),Image.Resampling.BICUBIC)

def pin(im,pic,x,y,h,angle=0,shadow=0):
    k=h/pic.height
    p=pic.resize((max(1,round(k*pic.width)),round(h)),Image.Resampling.BICUBIC)
    if angle: p=p.rotate(angle,resample=Image.Resampling.BICUBIC,expand=True)
    pos=(round(x-p.width/2),round(y-p.height/2))
    if shadow:
        mask=Image.new("L",(W//4,H//4))
        mask.paste(p.getchannel("A").resize((max(1,p.width//4),max(1,p.height//4))),((pos[0]+shadow)//4,(pos[1]+shadow*2)//4))
        im.paste("#06090b",(0,0,W,H),mask.filter(ImageFilter.GaussianBlur(shadow/3)).point(lambda z:z*.61).resize((W,H)))
    im.paste(p,pos,p)

@lru_cache(None)
def canopy(blue):
    p=plate(1)
    if not blue: return p
    z=np.array(p)
    red=z[:,:,0]>z[:,:,1].astype(float)*1.6
    red[:130]=False
    z[red,:3]=z[red,:3][:,[2,1,0]]*[.78,1,.82]+[8,36,9]
    return Image.fromarray(z)

@lru_cache(None)
def pillar():
    a=Image.new("RGB",(250,240),(9,15,18))
    d=ImageDraw.Draw(a)
    for x in range(250):
        v=int(8+42*exp(-((x-34)/8)**2)+22*exp(-((x-190)/16)**2))
        d.line((x,0,x,239),(v,v+7,v+8))
    return a.resize((250,H)).filter(ImageFilter.GaussianBlur(9))

def pass_by(im,x):
    im.paste(pillar(),(int(x),0))

def carriage(u,last=False,cue=.65):
    move=out(u,0,.45)
    z=ease(u,.48,1)
    side=2140+380*(1-move)+290*z if not last else 2500-500*ease(u,.22,.96)
    drift=360*(1-move) if not last else 0
    im=view(plate(0),side,.50+drift/side,.5+.085*z)
    h=side*.715
    x=540-drift+side*.012
    if last: x=540-.077*side
    # Keep the ferrules on the seat as the whole set moves.
    floor=H/2+(.425-.085*z)*side
    y=floor-.451*h
    def contact(x,y):
        a=Image.new("L",(236,68))
        ImageDraw.Draw(a).ellipse((27,23,209,46),205)
        im.paste("#020607",(int(x-118),int(y-34),int(x-118)+236,int(y-34)+68),a.filter(ImageFilter.GaussianBlur(11)))
    contact(x-.171*h,floor)
    pin(im,canopy(False),x,y,h,-18,17)
    if last:
        t=out(u,cue-.035,cue+.088)
        bx=540+.085*side+830*(1-t)
        by=floor-.456*h+32*sin(t*pi)
        contact(bx+.104*h,floor)
        pin(im,canopy(True),bx,by,h*.93,15,16)
    else:
        pass_by(im,-290+4*360*move)
    return im

@lru_cache(None)
def stamp():
    a=Image.new("RGBA",(676,202))
    d=ImageDraw.Draw(a)
    for n in (4,15): d.rounded_rectangle((n,n,675-n,201-n),10,outline=RED,width=6 if n==4 else 2)
    word(a,338,94,"RETURNED",127,RED,"anton")
    z=np.array(a)
    z[:,:,3]=(z[:,:,3]*np.random.default_rng(12).uniform(.31,1.14,z.shape[:2])).clip(0,255)
    return Image.fromarray(z)

def ledger(u,title):
    im=view(plate(7),1990,.464,.51)
    word(im,95,373,"LOST PROPERTY",94,INK,"anton","lm")
    word(im,95,474,"PLATFORM  04    /    REGISTER",38,RED,"specialelite","lm")
    for k in range(6):
        v=out(u,.08+.119*k,.148+.119*k)
        if v==0: continue
        y=612+108*k
        word(im,90,y,"0"+str(k+1),48,RED,"specialelite","lm")
        word(im,218,y+18*(1-v),title[:round(len(title)*v)],55,INK,"specialelite","lm")
        if v>.9:
            ImageDraw.Draw(im).line((869,y,888,y+14,923,y-26),INK,6)
    if u>.80:
        p=out(u,.80,.864)
        pin(im,stamp(),538,1310,213+380*(1-p),9,round(22*(1-p)))
    return im

@lru_cache(None)
def tag():
    hand=plate(5).resize((1863,1863),Image.Resampling.LANCZOS)
    word(hand,578,789,"Caught in the rain?",91,INK,"caveat",stroke=1)
    word(hand,578,904,"Take me.",117,RED,"caveat",stroke=1)
    word(hand,578,1020,"Back on Monday.",87,INK,"caveat")
    return hand

def office(u,clerk):
    if clerk:
        p=out(u,0,.29)
        im=view(plate(2),2200,.48,.5).filter(ImageFilter.GaussianBlur(7))
        pin(im,plate(4),600-65*p,1242-48*p,1730+180*p,0,20)
        v=out(u,.46,.97)
        pin(im,tag(),2310-1310*v,1420-90*v,1600,-20+13*v,18)
    else:
        im=view(plate(2),2240+320*ease(u),.30+.31*ease(u),.48)
        pin(im,plate(1),832-651*ease(u),903,1440+65*u,5-7*u,15)
        pass_by(im,1400-2410*ease(u,.27,.7))
    return im

@lru_cache(None)
def light():
    y,x=np.mgrid[0:480,0:270]
    return Image.fromarray((158*np.clip(((x-135)/165)**2+((y-228)/286)**2-.33,0,1)**2).astype("uint8")).resize((W,H))

def frame(s,f,job):
    u=f/(s["frames"]-1)
    t=(f+s["start"])/30
    k=s["id"]
    if k=="seat": im=carriage(u)
    elif k=="clock":
        im=view(plate(6),2060+730*out(u,0,.85),.535,.50)
        x=round(540+58*(1-out(u,0,.38)))
        # A ticking second hand shares the photographed pivot.
        d=ImageDraw.Draw(im)
        q=-1.98+.10472*int(f/18)
        length=(2060+730*out(u,0,.85))*.209
        d.line((540,960,540+length*cos(q),960+length*sin(q)),RED,7)
        d.ellipse((520,940,560,980),INK,RED,4)
    elif k=="shelf": im=office(u,False)
    elif k=="book": im=ledger(u,s["title"])
    elif k=="clerk": im=office(u,True)
    elif k=="note":
        im=view(plate(2),2460,.38,.52).filter(ImageFilter.GaussianBlur(19))
        im=Image.blend(Image.new("RGB",im.size,"#050c10"),im,.37+.56*ease(u,.04,.35))
        pin(im,tag(),862+48*ease(u),986-60*ease(u),1610+184*ease(u),-5+9*ease(u),21)
    elif k=="rain":
        im=view(plate(3),2560-575*ease(u),.491,.514)
        d=ImageDraw.Draw(im,"RGBA")
        for j in range(470):
            y=(j*511.31+t*(1220+137*(j%9)))%2020-50
            x=(j*612.45-y*.16)%1110
            d.line((x,y,x-6,y+37),(204,231,244,23+j%36),1+j%2)
        pass_by(im,-360+1620*ease(u,.74,1))
    elif k=="return": im=carriage(u,True,s["cues"][1][0]*30/s["frames"])
    else: raise ValueError(k)
    im.paste("#04090d",(0,0,W,H),light())
    if k=="return" and u>.91:
        im=Image.blend(im,Image.new("RGB",im.size,"#070c0d"),ease(u,.91,1))
    return im

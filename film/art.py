"""Original art direction for the observatory episode. Camera units are 1080-wide."""
import math
from functools import lru_cache
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
from math import sin,cos,pi,exp

ROOT=Path("build")
WHITE="#fff6e6"
GOLD="#ffb267"
AQUA="#82eee1"
INK="#06111e"
FONT="/usr/share/fonts/truetype/dejavu/DejaVu"
W,H=1080,1920


def ramp(x,a=0,b=1):
    u=max(0,min(1,(x-a)/(b-a)))
    return u*u*(3-2*u)


@lru_cache(maxsize=90)
def font(px,face="Sans"):
    return ImageFont.truetype(FONT+face+".ttf",int(px))


def word(d,x,y,label,px,colour=WHITE,face="Sans",width=962,stroke=0):
    f=font(px,face)
    while d.textlength(label,font=f)>width and px>24:
        px-=2
        f=font(px,face)
    if d.textlength(label,font=f)>width:
        raise ValueError("Text overflows safe margin: "+label)
    d.text((round(x),round(y)),label,font=f,anchor="mm",fill=colour,
           stroke_width=stroke,stroke_fill=INK)


def disk(d,x,y,r,fill=None,edge=None,width=2):
    d.ellipse((x-r,y-r,x+r,y+r),fill,edge,width)


def noise(rng,n,w,h):
    return np.asarray(Image.fromarray(rng.normal(size=(max(2,round(n*h/w)),n)).astype("f")).resize((w,h),Image.Resampling.BICUBIC))


@lru_cache(maxsize=5)
def space(seed):
    rng=np.random.default_rng(seed)
    w,h=W+120,H+120
    y,x=np.ogrid[-1:1:complex(h),-1:1:complex(w)]
    n=sum(noise(rng,k,w,h)*v for k,v in ((4,.47),(12,.23),(24,.17),(72,.07),(250,.035)))
    nebula=np.exp(-((y+.54*x+n*.5)/.32)**2)*np.maximum(.03,.53+n*.48)
    hsv=np.array([3,8,20])+nebula[:,:,None]*[19,53,75]+np.maximum(0,n[:,:,None])*[6,7,17]
    sky=Image.fromarray(np.clip(hsv+rng.normal(0,1.9,(h,w,1)),0,255).astype("uint8"))
    d=ImageDraw.Draw(sky)
    for _ in range(1900):
        x,y=rng.integers(1,w),rng.integers(1,h)
        r=rng.random()**7*2.3
        c=int(53+70*rng.random()+49*r)
        disk(d,x,y,r,(c,c,min(255,c+16)))
        if r>2.1:
            d.line((x-6,y,x+6,y),WHITE,1)
            d.line((x,y-6,x,y+6),WHITE,1)
    return sky


@lru_cache(maxsize=10)
def body(name):
    n=1200
    y,x=np.ogrid[-1:1:complex(n),-1:1:complex(n)]
    x,y=x.astype("f"),y.astype("f")
    r=np.hypot(x,y)
    z=np.sqrt(np.maximum(0,1-r*r))
    rng=np.random.default_rng(501)
    if name=="sun":
        gran=sum(noise(rng,k,n,n)*v for k,v in ((8,.14),(35,.12),(105,.10),(400,.11)))
        pixels=[243,75,14]+((.15+.77*z+gran)[:,:,None])*[48,145,124]
    elif name=="dark":
        pixels=[2,5,13]+np.exp(-np.maximum(0,1-r[:,:,None])*28)*[8,13,18]
    else:
        land=name=="earth"
        src=np.asarray(Image.open(ROOT/("earth.jpg" if land else "moon.jpg")).convert("RGB"))
        hh,ww=src.shape[:2]
        lon=np.arctan2(x,z)/(2*pi)+(.53 if land else .5)
        lat=.5+np.arcsin(np.clip(y,-1,1))/pi
        base=src[np.minimum(hh-1,(lat*hh).astype(int)),(lon*ww).astype(int)%ww].astype("f")
        light=np.clip(.75*z-.60*x-.42*y,0,1)**.65
        if land:
            clouds=np.clip(noise(rng,20,n,n)*.21+noise(rng,120,n,n)*.11-.10,0,.6)
            base=base*(1-clouds[:,:,None])+clouds[:,:,None]*250
        else:
            base*=1.42
        pixels=base*(.095+.99*light[:,:,None])+(1-z[:,:,None])**3*([19,100,175] if land else [20,24,31])
    img=Image.fromarray(np.clip(pixels,0,255).astype("uint8"))
    img.putalpha(Image.fromarray(np.clip((1-r)*n*128,0,255).astype("uint8")))
    return img


@lru_cache(maxsize=4)
def radiance(kind):
    n=1300
    y,x=np.ogrid[-2.7:2.7:complex(n),-2.7:2.7:complex(n)]
    r=np.hypot(x,y)
    q=np.arctan2(y,x)
    t=np.maximum(0,r-1)
    corona=kind=="corona"
    rays=sum(sin(k)*np.sin(q*k+np.sqrt(t)*.48)/10 for k in (4,6,13,22,35,73,152,312))
    intensity=.8*np.exp(-t*35)+(.5+rays)*np.exp(-t*3.8)+.6*np.exp(-t*13)
    if corona:
        intensity+=np.maximum(0,.27+rays)**2*np.exp(-t*2)
    pixels=intensity[:,:,None]*([163,216,255] if corona else [240,103,32])
    return Image.fromarray(np.clip(pixels,0,255).astype("uint8"))


def paste(img,obj,x,y,r,light=False):
    size=round(2*r)
    if size<2:
        return
    p=(round(x-r),round(y-r))
    obj=obj.resize((size,size),Image.Resampling.BILINEAR)
    if light:
        box=(*p,p[0]+size,p[1]+size)
        img.paste(ImageChops.add(img.crop(box),obj),p)
    else:
        img.paste(obj,p,obj)


def planet(img,name,x,y,r):
    if name=="sun":
        paste(img,radiance("sun"),x,y,r*2.7,True)
    paste(img,body(name),x,y,r)


def marks(d,x,y,r,u,col="#607c91"):
    for i in range(120):
        q=(i/120+.025*u)*2*pi
        length=19 if i%10==0 else 9 if i%5==0 else 4
        d.line((x+r*cos(q),y+r*sin(q),x+(r+length)*cos(q),y+(r+length)*sin(q)),col,2)


def eclipse(img,key,u):
    d=ImageDraw.Draw(img)
    x,y=540,875
    ring=key=="ring"
    r=325+54*ramp(u)
    travel=ramp(u,.01,.53 if ring else .84)
    p=1.58*(1-travel)
    if key=="corona":
        p=.18*(1-ramp(u,0,.43))
        paste(img,radiance("corona"),x,y,r*2.7,True)
        paste(img,body("sun"),x,y,r)
    else:
        planet(img,"sun",x,y,r)
    moon=r*(.878 if ring else 1.025)
    planet(img,"dark",x-r*p,y+r*p*.26,moon)
    if key=="corona":
        glint=exp(-((p-.024)/.013)**2)*ramp(p,.004,.015)
        if glint>.001:
            gx,gy=x+.97*r,y-.245*r
            light=Image.new("RGB",img.size)
            e=ImageDraw.Draw(light)
            disk(e,gx,gy,50*glint,WHITE)
            e.line((gx-290*glint,gy,gx+290*glint,gy),WHITE,4)
            img.paste(ImageChops.add(img,light.filter(ImageFilter.GaussianBlur(19))))
        if u>.52:
            t=ramp(u,.52,.7)
            d.line((779,565,779+84*t,565-102*t),AQUA,3)
            if t>.85:
                word(d,782,426,"CORONA",32,AQUA,"Sans-Bold")
    if ring:
        marks(d,x,y,r+34,u)
    if key=="cover":
        word(d,540,1330,"SUN   /   MOON",33,GOLD,"Sans-Bold")


def comparison(img,key,u):
    d=ImageDraw.Draw(img)
    if key=="size":
        x=85-110*u
        planet(img,"sun",x,864,518)
        planet(img,"moon",825,862,79)
        marks(d,825,862,102,u)
        word(d,825,1033,"MOON",32)
        word(d,540,1340,"DIAMETER  ·  ILLUSTRATION",27,AQUA,"Sans-Bold",stroke=2)
        word(d,339,850,"400×",132,INK,"Serif",515)
    elif key=="distance":
        for r in range(160,1060,115):
            d.arc((540-r,1300-r,540+r,1300+r),215,325,"#455870",2)
        d.line((540,496,540,1320),AQUA,3)
        planet(img,"sun",540,521,132)
        planet(img,"moon",540,1080-54*u,54)
        planet(img,"earth",540,1360,181)
        word(d,540,793,"400×",116,WHITE,"Serif",stroke=3)
        word(d,540,900,"FARTHER AWAY",32,AQUA,"Sans-Bold",stroke=2)
    elif key=="tilt":
        x,y=540,882
        a=-.27
        d.line((50,y,1030,y),"#8395aa",3)
        def point(t):
            dx,dy=470*cos(t),144*sin(t)
            return (x+dx*cos(a)-dy*sin(a),y+dx*sin(a)+dy*cos(a))
        for k in [0,1]:
            if k:
                planet(img,"earth",x,y,220)
            d.line([point(pi*(1-k)+i*pi/150) for i in range(151)],AQUA,4)
        t=-2.84+5.61*u
        if sin(t)>0 or abs(cos(t))>.46:
            planet(img,"moon",*point(t),49)
        word(d,540,1282,"≈ 5°",115,WHITE,"Serif")
        word(d,540,1390,"TILT EXAGGERATED",26,AQUA,"Sans-Bold")
    elif key=="path":
        x,y,r=540,914,439
        planet(img,"earth",x,y,r)
        pts=[(x-367+722*i/100,y-15-137*sin(i*pi/100)) for i in range(101)]
        k=round(99*ramp(u,.05,.96))+1
        d.line(pts[:k+1],GOLD,6)
        px,py=pts[k]
        disk(d,px,py,32,"#030918",GOLD,3)
        d.line((px,py+41,px,py+110),WHITE,2)
        word(d,min(870,max(210,px)),py+142,"UMBRA",32,WHITE,"Sans-Bold",stroke=2)


@lru_cache(maxsize=2)
def city():
    rng=np.random.default_rng(441)
    bg=Image.new("RGBA",(W,1190))
    d=ImageDraw.Draw(bg)
    for k in range(3):
        for x in range(-10,W,95):
            y=int(501+rng.integers(-130,130)+k*100)
            d.rectangle((x,y,x+99,1189),["#384463","#23304a","#121a31"][k])
            for i in range(x+8,x+92,18):
                for j in range(y+12,1040,28):
                    if rng.random()<.4:
                        d.rectangle((i,j,i+7,j+13),rng.choice(["#688796","#ffa667","#bcd8e1"]).item())
    for w,top in [(123,358),(99,246),(71,197),(37,168),(8,132)]:
        d.rectangle((540-w,top,540+w,991),"#526580","#91b1c7",3)
        for x in range(546-w,539+w,13):
            d.line((x,top+5,x,982),"#162331",6)
    return bg


def coin(img,u):
    img.paste(city(),(0,352),city())
    d=ImageDraw.Draw(img)
    t=ramp(u,.61,.96)
    x=540-262*t
    y=935+216*t
    r=469-333*t
    disk(d,x,y+12,r,"#854123")
    disk(d,x,y,r,"#eea14b","#ffe7a3",6)
    disk(d,x,y,r*.88,"#b66025","#883a14",4)
    disk(d,x,y,r*.85,"#df8a3d","#ffce7b",5)
    for j in range(72):
        q=2*pi*j/72+.34*t
        d.line((x+r*.90*cos(q),y+r*.90*sin(q),x+r*.98*cos(q),y+r*.98*sin(q)),"#9a4c23",4)
    word(d,x,y,"1",round(r*1.18),"#ffe9a8","Serif",stroke=2)


def subtitle(d,s,f):
    for a,b,line in s["cues"]:
        if a<=f/30<b:
            words=line.split()
            groups=[]
            group=[]
            for w in words:
                if d.textlength(" ".join(group+[w]),font=font(49,"Sans-Bold"))>874:
                    groups.append(" ".join(group))
                    group=[]
                group.append(w)
            groups.append(" ".join(group))
            if len(groups)>3:
                raise ValueError("Split caption")
            y=1611-(len(groups)-1)*33
            d.rounded_rectangle((58,y-47,1022,y+66*(len(groups)-1)+47),23,"#050c19")
            for j,line in enumerate(groups):
                word(d,540,y+j*66,line,49,WHITE,"Sans-Bold",892)


def frame(s,f,job):
    key=s["id"]
    u=f/(s["frames"]-1)
    p=round(94*ramp(u))
    sky=space(job["seed"]+s["number"]//3)
    img=sky.crop((p,105-p,p+W,105-p+H))
    if key in ("cover","ring","corona"):
        eclipse(img,key,u)
    elif key=="angle":
        coin(img,u)
    else:
        comparison(img,key,u)
    d=ImageDraw.Draw(img)
    colour=s.get("label_color",AQUA)
    d.line((81,137,994,137),"#476373",2)
    d.line((81,137,81+round(913*(s["start"]+f)/job["frames"]),137),colour,4)
    word(d,540,91,"S K Y   N O T E S      /      %02d"%(s["number"]+1),26,colour,"Sans-Bold")
    word(d,540,259-28*ramp(u,0,.18),s["title"],96,WHITE,"Serif",930,1)
    if s.get("captions",job["captions"]):
        subtitle(d,s,f)
    if s["number"]==0 and f<5:
        img=Image.blend(Image.new("RGB",img.size,INK),img,.35+.13*f)
    if key=="corona" and f>s["frames"]-16:
        img=Image.blend(img,Image.new("RGB",img.size,INK),ramp(f,s["frames"]-16,s["frames"]-1))
    return img

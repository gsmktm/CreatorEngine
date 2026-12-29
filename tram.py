"""Original alpine tram fixture. All coordinates depend on absolute shot time."""
import math
import random
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont, ImageColor

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def pose(s, f, w, h):
    tech = s["settings"]["techniques"]
    u = f/(s["frames"]-1)
    t = u*u*(3-2*u) if "ease" in tech else u
    # Hinge underneath the wheel carriage. Cabin stays tangent to the joint.
    x = w*(.22+.56*t)
    y = (.47-.19*x/w)*h
    angle = -.12*math.sin(2*math.pi*u)*math.sin(math.pi*u) if "lag" in tech else 0
    return x, y, angle, t


@lru_cache(maxsize=2)
def background(w, h, sky, horizon, seed):
    rng = random.Random(seed)
    start, end = map(ImageColor.getrgb, (sky, horizon))
    img = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(img)
    for y in range(h):
        v = min(1, (y/h)**.85*1.35)
        d.line((0,y,w,y), tuple(round(a+(b-a)*v) for a,b in zip(start,end)))
    for _ in range(105):
        x,y = rng.random()*w,rng.random()*h*.48
        r = rng.uniform(.00045,.0015)*min(w,h)
        d.ellipse((x-r,y-r,x+r,y+r), fill="#d0eaf1")
    r = min(w,h)*.064
    x,y = w*.76,h*.175
    d.ellipse((x-r,y-r,x+r,y+r),fill="#f2f8e9")
    return img


def draw(s, f, w, h):
    z = min(w,h)
    img = background(w,h,s["sky"],s["horizon"],s["seed"]).copy()
    d = ImageDraw.Draw(img)
    x,y,angle,t = pose(s,f,w,h)
    depth = "depth" in s["settings"]["techniques"]
    for i,(base,color) in enumerate([(.62,"#53749a"),(.73,"#304976"),(.84,"#192e52"),(.96,"#0d1c37")]):
        rng = random.Random(s["seed"]+i)
        offset = w*t*(.018,.06,.14,.30)[i] if depth else 0
        dx = w/7
        pts = [(j*dx-offset, h*(base+rng.uniform(-.11,.08))) for j in range(-1,12)]
        d.polygon([(-w,h),*pts,(2*w,h)], color)
        for j in range(1,len(pts)-1):
            a,b,c = pts[j-1:j+2]
            if b[1] < min(a[1],c[1]) and i < 2:
                d.polygon([b, (b[0]-.48*dx,b[1]+.48*(a[1]-b[1])),
                           (b[0]-.12*dx,b[1]+.13*(a[1]-b[1])),
                           (b[0]+.1*dx,b[1]+.23*(c[1]-b[1])),
                           (b[0]+.45*dx,b[1]+.45*(c[1]-b[1]))], "#bbd6df" if i==0 else "#809dbb")
            if i >= 2:
                for k in range(16):
                    q = k/16
                    bx,by = b[0]+dx*q,b[1]+(c[1]-b[1])*q+z*.008
                    size = rng.uniform(.02,.095)*z
                    d.polygon([(bx-size*.23,by),(bx,by-size),(bx+size*.23,by)],color)
    ink = "#081a2e"
    d.line((0,.47*h,w,.28*h), ink, max(1,round(z*.005)))
    def point(a,b):
        return (x+z*(a*math.cos(angle)-b*math.sin(angle)), y+z*(a*math.sin(angle)+b*math.cos(angle)))
    def poly(points,color):
        d.polygon([point(*p) for p in points],color)
    def box(a,b,c,e,color):
        poly([(a,b),(c,b),(c,e),(a,e)],color)
    d.ellipse((x-z*.014,y-z*.014,x+z*.014,y+z*.014),ink)
    for side in (-1,1):
        d.line([point(0,0),point(.064*side,.083)],ink,max(2,round(.008*z)))
    poly([(-.118,.08),(.118,.08),(.134,.18),(.109,.238),(-.109,.238),(-.134,.18)],ink)
    poly([(-.112,.088),(.112,.088),(.126,.178),(.103,.227),(-.103,.227),(-.126,.178)],s["accent"])
    box(-.12,.076,.12,.09,ink)
    for a in (-.105,-.032,.041):
        box(a,.105,a+.064,.176,ink)
        box(a+.005,.11,a+.059,.17,"#bddfeb")
        poly([(a+.005,.11),(a+.05,.11),(a+.005,.155)],"#effaff")
    box(-.11,.19,.11,.197,"#f0f6e7")
    box(-.073,.227,.073,.239,ink)
    if s["settings"]["captions"]:
        font = ImageFont.truetype(FONT, round(z*.053))
        label = s["caption"]
        if d.textlength(label,font=font) > .9*w:
            raise ValueError("Caption too wide. Shorten or split it.")
        d.text((w*.5,h*.86), label, font=font, anchor="mm", fill="#f7fcff",
               stroke_width=max(1,round(.003*z)), stroke_fill=ink)
    return img

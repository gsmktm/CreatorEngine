"""Stylized occultation study. Apparent sizes and timing are artistic choices."""
from functools import lru_cache
from math import sin, cos, pi, exp
import numpy as np
from PIL import Image, ImageColor, ImageDraw, ImageFont
from optics import Camera, slide

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def rgb(code):
    return np.array(ImageColor.getrgb(code), dtype=np.float32)


def noise(rng, w, h, cells):
    field = rng.normal(size=(max(2, round(cells*h/w)), cells)).astype("f")
    return np.asarray(Image.fromarray(field).resize((w,h), Image.Resampling.BICUBIC))


@lru_cache(maxsize=2)
def backdrop(w, h, seed, sky, horizon):
    rng = np.random.default_rng(seed)
    y, x = np.ogrid[:h,:w]
    cloud = sum(noise(rng,w,h,k)*v for k,v in ((6,.9),(15,.6),(31,.33),(72,.17),(160,.1)))
    fog = np.exp(-((y/h-.5+.34*(x/w-.5)+cloud*.065)/.16)**2).astype("f")
    value = np.clip(.06+(.18+.09*cloud)*fog+.68*(y/h)**3,0,1).astype("f")
    field = rgb(sky) + value[:,:,None]*(rgb(horizon)-rgb(sky))
    dust = rng.normal(0,1.7,(h,w)).astype("f")
    stars = rng.random((480,4))
    return field, dust, stars


def layout(s, f, w, h):
    u = f/(s["frames"]-1)
    tech = s["settings"]["techniques"]
    progress = slide(u,0,.86,"ease" in tech)
    transit = slide(u,.02,.79,"ease" in tech) if "action" in tech else 0.
    cam = Camera(w,h,.64*(progress-1),.0,2.5*progress if "depth" in tech else 0.,
                 .18*(1-progress),49 if w>=h else 39)
    sun = cam.project(0,-.48,12,2.14)
    # Express the lunar silhouette in the nearer plane along the solar sightline.
    distance = 7. if "depth" in tech else 12.
    ratio = (distance-cam.z)/(12-cam.z)
    moon = cam.project(cam.x*(1-ratio)-3.8*(1-transit)*ratio,
                       ratio*(-.48+.58*(1-transit)),distance,2.22*ratio)
    return cam, sun, moon, transit


def draw(s, f, w, h):
    tech = s["settings"]["techniques"]
    z = min(w,h)
    cam,(sx,sy,r),(mx,my,rm),v = layout(s,f,w,h)
    u = f/(s["frames"]-1)
    field, grain, stars = backdrop(w,h,s["seed"],s["sky"],s["horizon"])
    col = rgb(s["accent"] if "accent" in tech else "#96bbd5")
    lit = "light" in tech
    total = slide(v,.87,.983)
    base = field*(1-.51*total)
    for a,b,d,p in stars:
        x,y,_ = cam.project((a-.5)*34,(b-.5)*62,26+12*d if "depth" in tech else 26)
        i,j = int(x),int(y)
        if 1<=i<w-1 and 1<=j<h-1:
            base[j,i] += (80+155*p)*(.72+.28*sin(8*u+25*d))
            if p>.82:
                base[j-1:j+2,i-1:i+2] += 22
    y,x = np.ogrid[:h,:w]
    x,y = x.astype("f"), y.astype("f")
    dx,dy = (x-sx)/r,(y-sy)/r
    rho = np.hypot(dx,dy)
    angle = np.arctan2(dy,dx)
    limb = np.clip((1-rho)*r+.5,0,1)
    outside = np.maximum(rho-1,0)
    lunar = np.hypot(x-mx,y-my)
    mask = np.clip(rm-lunar+.5,0,1)
    if lit:
        stream = (.54+.17*np.sin(5*angle+u)+.13*np.cos(13*angle+outside*2)
                  +.08*np.sin(37*angle+u)+.06*np.sin(89*angle)+.04*np.cos(151*angle))
        halo = (.22*np.exp(-outside*2.5)+.48*np.exp(-outside*10))
        glow = (1-total)*col + total*rgb("#97d9ff")
        base += (halo*(.8+stream)+total*stream**3*np.exp(-outside*3))[:,:,None]*glow
    surface = np.sqrt(np.maximum(0,1-rho*rho))
    solar = col + (255-col)*(.42+.55*surface[:,:,None])
    solar += grain[:,:,None]*3
    base += (solar-base)*limb[:,:,None]
    dark = rgb("#040914") + (1-total)*np.maximum((lunar/rm)**3,0).clip(0,1)[:,:,None]*rgb("#0c1120")
    base += (dark-base)*mask[:,:,None]
    if lit:
        rim = np.exp(-abs(lunar-rm)/max(.9,z*.003))*np.exp(-abs(rho-1)*12)
        base += rim[:,:,None]*rgb("#bbddff")
        # Last point of light follows the direction opposite the Moon's offset.
        phase = cam.roll-.1515
        fx,fy = x-sx-r*cos(phase),y-sy-r*sin(phase)
        flash = exp(-((v-.978)/.018)**2)*(1-slide(v,.979,1.))
        flare = np.exp(-np.hypot(fx,fy)/(.09*z))*1.7 + np.exp(-abs(fy)/(.002*z)-abs(fx)/(.19*z))
        base += (flash*flare)[:,:,None]*rgb("#fff4e5")
    img = Image.fromarray(np.clip(base+grain[:,:,None],0,255).astype("uint8"))
    d = ImageDraw.Draw(img)
    # Near silhouettes move farther across the frame than distant ridges.
    for k,colour in enumerate(("#182742","#101c33","#070e1d")):
        rng = np.random.default_rng(s["seed"]+k)
        ratio = s.get("parallax_ratio",1.65) if "depth" in tech else 1.
        plane = cam.z + (10-cam.z)/(ratio**(k/2))
        shift = cam.project(0,0,plane)[0]-w/2
        pts = []
        for j in range(-80,185):
            xx = j/100
            yy = (.85+.053*k+.032*sin(11*xx+k)+.014*sin(35*xx)+rng.normal(0,.005))
            pts.append((xx*w+shift,yy*h))
        d.polygon([(-w,2*h),*pts,(2*w,2*h)],fill=colour)
    if s["settings"]["captions"]:
        wide = w>=h
        yy = h*(.81 if wide else .745)
        size = round(z*(.069 if wide else .117))
        title = ImageFont.truetype(SERIF,size)
        if d.textlength(s["caption"],font=title)>.9*w:
            raise ValueError("Shorten the title")
        small = ImageFont.truetype(SANS,round(z*.023))
        label = "S O L A R    E C L I P S E"
        d.text((w*.5,yy-size*.85),label,font=small,anchor="mm",fill="#cce1f2")
        if u>.06:
            val = slide(u,.06,.23)
            d.text((w*.5,yy+size*(1-val)*.23),s["caption"],font=title,anchor="mm",
                   fill=tuple(int(t) for t in (rgb("#21304a")+val*rgb("#d8cbc0"))))
    return img

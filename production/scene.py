"""Deterministic renderer for a directed shot. Positions in normalized screen space."""
from functools import lru_cache
import math,cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageColor
from pathlib import Path
from vision.ik import solve
from stage_controls import rig

def asset(path):
    base=Path('channel').resolve()
    f=(base/path).resolve(strict=True)
    if not f.is_relative_to(base): raise ValueError(path)
    return f

def ease(t):
    p=max(0,min(1,t))
    return p*p*(3-2*p)

def track(keys,i):
    if i<=keys[0][0]: return np.array(keys[0][1:],float)
    for a,b in zip(keys,keys[1:]):
        if i<=b[0]:
            p=ease((i-a[0])/(b[0]-a[0]))
            return np.array(a[1:])*(1-p)+np.array(b[1:])*p
    return np.array(keys[-1][1:],float)

@lru_cache(18)
def plate(file,crop,flip,component):
    im=Image.open(asset(file)).convert("RGBA")
    if crop:
        im=im.crop(tuple(round(v*d) for v,d in zip(crop,im.size*2)))
    if component:
        a=np.array(im)
        n,labels,stats,_=cv2.connectedComponentsWithStats(np.uint8(a[:,:,3]>127))
        if n<=1: raise ValueError("Empty asset "+file)
        chosen=1+np.argmax(stats[1:,4])
        # Retain antialiasing along the selected component.
        visible=cv2.dilate(np.uint8(labels==chosen),np.ones((5,5),np.uint8))
        a[:,:,3]*=visible
        im=Image.fromarray(a)
        im=im.crop(im.getbbox())
    return im.transpose(Image.Transpose.FLIP_LEFT_RIGHT) if flip else im

def fontpath(name):
    if name in ('Serif','Sans','Sans-Bold','SansMono'):
        return Path('/usr/share/fonts/truetype/dejavu/DejaVu'+name+'.ttf')
    return asset(name)

@lru_cache(256)
def font(name,size):
    return ImageFont.truetype(str(fontpath(name)),size)

def letter(draw,entry,t,w,h):
    x,y=entry['at']
    px=x*w
    py=y*h
    align=entry.get('align','left')
    gap=entry.get('tracking',0)*w
    size=int(w*entry['size'])
    for size in range(size,7,-1):
        face=font(entry['font'],size)
        length=(face.getlength(entry['text']) if not gap else sum(face.getlength(c) for c in entry['text'])+gap*(len(entry['text'])-1))
        if length<w*entry.get('max',.86): break
    if length>w*entry.get('max',.86): raise ValueError('Label cannot fit')
    if align=='center': px-=length*.5
    if px<0 or px+length>w+1 or py-size<0 or py+size*.32>h: raise ValueError('Unsafe text '+entry['text'])
    p=ease(t/max(1,entry.get('enter',7)))
    if abs(gap)<.001:
        face=font(entry['font'],size)
        draw.text((px,py+(1-p)*.012*h),entry['text'],font=face,anchor='ls',fill=(*ImageColor.getrgb(entry['ink']),round(255*p)))
        return
    for c in entry['text']:
        draw.text((px,py+(1-p)*.012*h),c,font=face,anchor='ls',fill=(*ImageColor.getrgb(entry['ink']),round(255*p)))
        px+=face.getlength(c)+gap

@lru_cache(8)
def field(w,h,palette):
    base,key=map(ImageColor.getrgb,palette)
    yy,xx=np.mgrid[0:1:160j,0:1:120j]
    weight=np.exp(-((xx-.46)**2/.20+(yy-.39)**2/.20))
    art=np.uint8(np.array(base)+(np.array(key)-base)*weight[:,:,None])
    return cv2.resize(art,(w,h),interpolation=cv2.INTER_CUBIC)

def compose(s,i,w,h,options):
    base=field(w,h,tuple(s['palette'])).copy()
    zoom,pan=track(s.get('camera',[[0,1,0]]),i)
    if options.get('lighting',True):
        x,y,strength=track(s['light'],i)
        yy,xx=np.mgrid[0:1:100j,0:1:90j]
        k=np.exp(-((xx-x)**2+(yy-y)**2)/.054)
        glow=np.uint8(np.clip(k[:,:,None]*np.array(s['tint'])*strength,0,255))
        cv2.add(base,cv2.resize(glow,(w,h)),dst=base)
    canvas=Image.fromarray(base)
    for layer in sorted(s['layers'],key=lambda l:l.get('depth',1)):
        if not layer.get('in',0)<=i<layer.get('out',s['frames']): continue
        if layer['kind']=='arm':
            root=np.array(layer['root'])*[w,h]
            target=track(layer['path'],i)*[w,h]
            chain=solve(root,target,np.array(layer['pole'])*[w,h],np.array(layer['lengths'])*w)
            if i in layer['contacts'] and np.linalg.norm(chain[2]-target)>.01: raise ValueError("Missed contact")
            draw=ImageDraw.Draw(canvas)
            for n,(p,q) in enumerate(zip(chain,chain[1:])):
                draw.line([tuple(p),tuple(q)],fill=layer['ink'],width=max(2,int(w*.014)))
                for xy in (p,q): draw.ellipse((*list(xy-w*.016),*list(xy+w*.016)),fill=layer['accent'])
            continue
        x,y,width,angle=track(layer['path'],i)
        depth=layer.get('depth',1)
        factor=1+(zoom-1)*depth
        x=(.5+(x-.5)*factor+pan*depth)*w
        y=(.5+(y-.5)*factor)*h
        size=max(2,round(width*w*factor))
        if layer['kind']=='disc':
            d=ImageDraw.Draw(canvas)
            r=size/2
            d.ellipse((x-r,y-r,x+r,y+r),fill=layer.get('fill'),outline=layer['ink'],width=max(1,int(.003*w)))
            continue
        src=plate(layer['file'],tuple(layer.get('crop',[])),layer.get('mirror',False),layer.get('isolate',False))
        if layer['kind']=='rig': src=rig(src,layer['rig'],i)
        elif layer['kind']!='sprite': raise ValueError('Unsupported layer')
        item=src.resize((size,max(1,round(size*src.height/src.width))),Image.Resampling.LANCZOS)
        if angle: item=item.rotate(angle,resample=Image.Resampling.BICUBIC,expand=True)
        xy=(round(x-item.width/2),round(y-item.height/2))
        if not layer.get('bleed') and (min(xy)<0 or xy[0]+item.width>w or xy[1]+item.height>h): raise ValueError('Unexpected crop')
        if options.get('lighting',True):
            alpha=np.array(item.getchannel('A'))
            shadow=cv2.GaussianBlur(cv2.resize(alpha,(max(1,item.width//4),max(1,item.height//4))),(0,0),max(1,w*.004))
            canvas.paste((0,0,0),(xy[0]+int(.012*w),xy[1]+int(.014*h),xy[0]+item.width+int(.012*w),xy[1]+item.height+int(.014*h)),Image.fromarray(np.uint8(.5*cv2.resize(shadow,item.size))))
        canvas.paste(item,xy,item.getchannel('A'))
    draw=ImageDraw.Draw(canvas,'RGBA')
    for entry in s.get('type',[]):
        if entry.get('caption') and not options.get('captions',True): continue
        if entry.get('in',0)<=i<entry.get('out',s['frames']): letter(draw,entry,i-entry.get('in',0),w,h)
    return np.array(canvas)

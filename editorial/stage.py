"""Pixel-space collage tools. Art direction stays with each caller."""
from PIL import Image,ImageFont,ImageDraw
import cv2 as c,numpy as np, math
from functools import lru_cache
c.setNumThreads(2)

def ramp(f,a,b):
    return max(0,min(1,(f-a)/(b-a)))
def ease(f,a,b):
    t=ramp(f,a,b)
    return t*t*(3-2*t)
def pop(f,a):
    t=max(0,(f-a)/4)
    return 1-math.exp(-2*t)*math.cos(3*t)
def scale(x,w,h=None):
    return c.resize(x,(max(1,int(w)),max(1,int(h or w*x.shape[0]/x.shape[1]))),interpolation=c.INTER_CUBIC)
def blur(x,b):
    if b<.6:return x
    r=int(1+b*.5)
    return scale(c.GaussianBlur(scale(x,x.shape[1]//r,x.shape[0]//r),(0,0),b/r),x.shape[1],x.shape[0])
def put(dst,x,u,v,w=None,angle=0,shade=0,focus=0):
    if w is not None:
        if w<2:return
        x=scale(x,w)
    if angle:
        x=np.array(Image.fromarray(x).rotate(angle,resample=2,expand=True))
    h,b=x.shape[:2]
    i,j=round(u-b/2),round(v-h/2)
    if shade:
        shadow=np.zeros((h+shade*4,b+shade*4,4),np.uint8)
        shadow[2*shade:-2*shade,2*shade:-2*shade,3]=x[:,:,3]*.78
        put(dst,shadow,u-shade*.4,v+shade*1.35,focus=shade)
    x=blur(x,focus)
    l,t=max(i,0),max(j,0)
    r,d=min(dst.shape[1],i+b),min(dst.shape[0],j+h)
    if l>=r or t>=d:return
    patch=x[t-j:d-j,l-i:r-i]
    a=patch[:,:,3:4].astype('f')/255
    target=dst[t:d,l:r,:3]
    target[:]=target*(1-a)+patch[:,:,:3]*a

@lru_cache(200)
def typeface(word,size,ink='#30190d',bold=False):
    font=ImageFont.truetype('DejaVuSerif'+('-Bold' if bold else '')+'.ttf',size)
    l,t,r,b=font.getbbox(word)
    im=Image.new('RGBA',(r-l+8,b-t+8))
    ImageDraw.Draw(im).text((4-l,4-t),word,font=font,fill=ink)
    return np.array(im)

def leaf(x,phase):
    h,w=x.shape[:2]
    bend=math.sin(phase*math.pi)
    end=w*math.cos(phase*math.pi)
    corners=np.float32([[w,h*.13],[w+end,h*.13-.13*h*bend],[w+end,h*.87+.13*h*bend],[w,h*.87]])
    m=c.getPerspectiveTransform(np.float32([[0,0],[w,0],[w,h],[0,h]]),corners)
    return c.warpPerspective(c.convertScaleAbs(x,alpha=1-bend*.25),m,(2*w,h))

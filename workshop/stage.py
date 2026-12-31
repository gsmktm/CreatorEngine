"""Frame-addressable camera, compositing and type for independent scenes."""
from functools import lru_cache
import math
import cv2
import numpy as np
from PIL import Image, ImageFont, ImageDraw
from workshop.motion import smooth

@lru_cache(96)
def font(size, serif=False):
    name = "DejaVuSerif" if serif else "DejaVuSans-Bold"
    return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/"+name+".ttf",size)

def place(canvas, asset, cx, cy, width, angle=0, opacity=1):
    h,w = asset.shape[:2]
    scale=width/w
    matrix=cv2.getRotationMatrix2D((w/2,h/2),angle,scale)
    matrix[:,2]+=(cx-w/2,cy-h/2)
    x,y,bw,bh=cv2.boundingRect(cv2.transform(np.float32([[[0,0],[w,0],[w,h],[0,h]]]),matrix))
    r,b=min(canvas.shape[1],x+bw),min(canvas.shape[0],y+bh)
    l,t=max(0,x),max(0,y)
    if l>=r or t>=b or opacity<=0: return
    matrix[:,2]-=(l,t)
    sample=cv2.warpAffine(asset,matrix,(r-l,b-t),flags=cv2.INTER_LINEAR)
    region=canvas[t:b,l:r]
    if sample.shape[2]==3:
        region[:]=cv2.addWeighted(region,1-opacity,sample,opacity,0)
        return
    alpha=sample[:,:,3:4].astype(np.float32)*(opacity/255)
    region[:]=sample[:,:,:3]*alpha+region*(1-alpha)

def label(canvas,text,x,y,size,color="#ffffff",box=None,serif=False,width=985):
    if not text: return
    face=font(size,serif)
    while size>12 and face.getlength(text)>width:
        size-=1
        face=font(size,serif)
    l,t,r,b=face.getbbox(text,anchor="mm")
    pad=max(6,round(size*.25))
    layer=Image.new("RGBA",(r-l+2*pad,b-t+2*pad))
    draw=ImageDraw.Draw(layer)
    if box:
        draw.rounded_rectangle((0,0,layer.width-1,layer.height-1),radius=pad//2,fill=box)
    draw.text((pad-l,pad-t),text,fill=color,font=face,anchor="mm")
    place(canvas,np.asarray(layer),x,y,layer.width)

def captions(canvas,i,cues,y=1254):
    for start,end,text in cues:
        if start<=i<end:
            enter=smooth(start-1,start+3,i)
            label(canvas,text,540,y+round(26*(1-enter)),round(52+5*enter),"#10130b","#d6ff00",width=968)
            break

def split(top,bottom,first,second):
    result=np.vstack((top,bottom))
    y=len(top)
    result[y-5:y+5]=8
    label(result,first,116,y-53,29,box="#121214",width=199)
    label(result,second,116,y+52,29,box="#121214",width=199)
    return result

def overshoot(t):
    return 1-math.exp(-5*t)*(math.cos(9*t)+.55*math.sin(9*t))

def crop(image,w,h,fx=.5,fy=.5,zoom=1):
    scale=max(w/image.shape[1],h/image.shape[0])*zoom
    mat=np.float32([[scale,0,(w-scale*image.shape[1])*fx],[0,scale,(h-scale*image.shape[0])*fy]])
    return cv2.warpAffine(image,mat,(w,h),borderMode=cv2.BORDER_REFLECT)

"""Scene operations evaluated at absolute frames for repeatable parallel cuts."""
import cv2
import numpy as np
from workshop.stage import place

def track(frame, keys):
    """Cubic interpolation across (frame, *channels) marks. Clamp outside."""
    if frame<=keys[0][0]: return keys[0][1:]
    for a,b in zip(keys,keys[1:]):
        if frame<=b[0]:
            t=(frame-a[0])/(b[0]-a[0])
            p=t*t*(3-2*t)
            return tuple(x+(y-x)*p for x,y in zip(a[1:],b[1:]))
    return keys[-1][1:]

def glow(scene,center,radius,colour):
    """Add light at a fixed world landmark before foreground placement."""
    h,w=scene.shape[:2]
    y,x=np.ogrid[:h:8,:w:8]
    weight=np.exp(-((x-center[0])**2+(y-center[1])**2)/radius**2)
    light=(weight[:,:,None]*np.array(colour)).astype(np.uint8)
    cv2.add(scene,cv2.resize(light,(w,h)),dst=scene)

def falloff(img,start,end,level):
    """Reduce exposure below a subject with a smooth transition."""
    a=np.clip((np.arange(len(img))-start)/(end-start),0,1)
    gain=1-(1-level)*a*a*(3-2*a)
    img[:]=(img*gain.astype(np.float32)[:,None,None]).astype(np.uint8)

def inset(scene,image,hand,cx,cy,width,angle,contact,hand_ratio):
    """Hand pivot relative to a moving prop. Contact and scale are in prop widths."""
    a=np.radians(angle)
    dx,dy=contact
    place(scene,image,cx,cy,width,angle)
    place(scene,hand,cx+width*(dx*np.cos(a)+dy*np.sin(a)),
          cy+width*(dy*np.cos(a)-dx*np.sin(a)),width*hand_ratio,angle)

def streak(scene,center,amount):
    """Accumulate discrete shutter samples about the camera's optical centre."""
    if amount<.002: return scene
    h,w=scene.shape[:2]
    result=scene.copy()
    for n in range(1,6):
        mat=cv2.getRotationMatrix2D(center,0,1+n*amount/5)
        layer=cv2.warpAffine(scene,mat,(w,h))
        cv2.addWeighted(result,n/(n+1),layer,1/(n+1),0,dst=result)
    return result

def require_visible(point,source_size,center,width,viewport,margin=0):
    """Assert a local landmark is visible in a straight-on camera crop."""
    x,y=(point[n]-source_size[n]/2 for n in (0,1))
    scale=width/source_size[0]
    px,py=center[0]+x*scale,center[1]+y*scale
    if not (margin<=px<viewport[0]-margin and margin<=py<viewport[1]-margin):
        raise ValueError(f"Landmark outside shot at {px:.1f},{py:.1f}")

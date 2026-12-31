"""Raster controls in local coordinates. All animation is seekable in integer frames."""
import cv2
import numpy as np
from PIL import Image


def despill(rgb, protected=None):
    pixels = np.asarray(rgb.convert("RGB"), np.float32)
    red, green, blue = pixels.transpose(2,0,1)
    neutral = np.maximum(red,blue)
    excess = green-neutral
    alpha = np.clip((135-excess)/109,0,1)
    alpha = alpha*alpha*(3-2*alpha)
    # Reconstruct mixed foreground colour from nearby opaque fibres.
    # Limit chroma even on isolated strands with no interior sample.
    opaque = ((excess<0)&(alpha>.99)).astype(np.float32)
    weight = cv2.GaussianBlur(opaque,(13,13),3)
    mixed = np.clip((excess+2)/36,0,1)*np.clip(weight*10,0,1)
    colour = cv2.GaussianBlur(pixels*opaque[:,:,None],(13,13),3)
    target = colour/np.maximum(.001,weight[:,:,None])
    pixels[:] = pixels*(1-mixed[:,:,None])+target*mixed[:,:,None]
    limit = np.maximum(red,blue)
    limit = np.where(excess>0,np.minimum(limit,.67*red+.33*blue),limit)
    if protected is not None:
        # Only preserve explicitly painted dark surfaces, never bright backing.
        keep = protected & (green<125) & (excess<50)
        limit = np.where(keep, green, limit)
        alpha = np.where(keep,1,alpha)
    pixels[:,:,1] = np.minimum(green,limit)
    return Image.fromarray(np.dstack((pixels,255*alpha)).astype(np.uint8))


def ribbon(image, start, end, phase, amplitude):
    """Deflect loose fibres with a delayed travelling wave. The base stays fixed."""
    from math import tau
    data = np.asarray(image.convert("RGBa"))
    y,x = np.indices(data.shape[:2],np.float32)
    u = np.clip((x-start)/(end-start),0,1)
    offset = amplitude*u*u*np.sin(tau*(phase-.35*u))
    sampled = cv2.remap(data,x,y-offset,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
    return Image.fromarray(sampled,"RGBa").convert("RGBA")


def joint_patch(image, top, bottom):
    """Round each overlapping end inside its hinge radius to avoid square joint corners."""
    data = np.array(image)
    y,x = np.indices(data.shape[:2])
    for end,sign in [(top,-1),(bottom,1)]:
        if end is None:
            continue
        cx,cy,r = end
        distance = np.hypot(x-cx,y-cy)
        amount = np.where(sign*(y-cy)>0,np.clip((r+1-distance)/3,0,1),1)
        data[:,:,3] = (data[:,:,3]*amount).astype(np.uint8)
    return Image.fromarray(data)


def smooth(a,b,value):
    p = min(1,max(0,(value-a)/(b-a)))
    return p*p*(3-2*p)


def whip(image, distance):
    size = int(abs(distance))
    if size<2:
        return image
    return cv2.blur(image,(size,1),borderType=cv2.BORDER_REFLECT)

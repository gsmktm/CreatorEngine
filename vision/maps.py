"""CPU reference analysis at reduced resolution. BGR images, pixel units."""
import numpy as np, cv2, onnxruntime as ort

class Maps:
    def __init__(self):
        opts=ort.SessionOptions()
        opts.intra_op_num_threads=3
        for key in ("foreground","depth"):
            setattr(self,key,ort.InferenceSession("models/"+key+".onnx",opts,providers=["CPUExecutionProvider"]))
    def predict(self,img,depth=False):
        model=self.depth if depth else self.foreground
        h,w=img.shape[:2]
        size=tuple(max(28,14*round(23*v/max(w,h))) for v in (w,h)) if depth else (320,320)
        assert max(size)<=322
        rgb=cv2.resize(img,size)[:,:,::-1].astype(np.float32)
        rgb/=255 if depth else max(1,float(rgb.max()))
        x=(rgb-np.float32([.485,.456,.406]))/np.float32([.229,.224,.225])
        raw=model.run([model.get_outputs()[0].name],{model.get_inputs()[0].name:x.transpose(2,0,1)[None]})[0].squeeze()
        if not np.isfinite(raw).all(): raise ValueError("invalid inference")
        return cv2.resize(cv2.normalize(raw,None,0,1,cv2.NORM_MINMAX),(w,h)).clip(0,1)

def propagate(previous,now,mask):
    # Inverse flow samples the prior mask in current screen coordinates.
    flow=cv2.calcOpticalFlowFarneback(now,previous,None,.5,3,15,3,5,1.2,0)
    y,x=np.indices(now.shape,np.float32)
    return cv2.remap(mask,x+flow[:,:,0],y+flow[:,:,1],cv2.INTER_LINEAR)

def overlap(a,b):
    return float(np.count_nonzero(a&b)/max(1,np.count_nonzero(a|b)))

def light(image):
    # Quadratic low-frequency illumination proxy. Never infer physical lamp positions.
    small=cv2.resize(image,(24,24),interpolation=cv2.INTER_AREA)
    y,x=np.mgrid[-1:1:24j,-1:1:24j]
    terms=np.stack([np.ones_like(x),x,y,x*x,y*y,x*y],axis=-1).reshape(-1,6)
    pixels=small.reshape(-1,3).astype(float)
    coef=np.linalg.lstsq(terms,pixels,rcond=None)[0]
    field=(terms@coef).reshape(24,24,3)
    return coef.round(3).tolist(),cv2.resize(np.clip(field,0,255).astype(np.uint8),image.shape[1::-1])

def camera(prev,cur,mask):
    pts=cv2.goodFeaturesToTrack(prev,250,.01,6,mask=np.uint8(mask<.35)*255)
    if pts is None or len(pts)<12: return None
    q,ok,_=cv2.calcOpticalFlowPyrLK(prev,cur,pts,None)
    r,back,_=cv2.calcOpticalFlowPyrLK(cur,prev,q,None)
    use=(ok[:,0]*back[:,0]>0)&(np.linalg.norm(r[:,0]-pts[:,0],axis=1)<1.1)
    a,b=pts[use,0],q[use,0]
    if len(a)<12: return None
    m,keep=cv2.estimateAffinePartial2D(a,b,ransacReprojThreshold=1.6)
    if m is None or keep.mean()<.6: return None
    good=a[keep.ravel()>0]
    if cv2.contourArea(cv2.convexHull(good))<.12*prev.size: return None
    error=np.linalg.norm(good@m[:,:2].T+m[:,2]-b[keep.ravel()>0],axis=1)
    return dict(matrix=m.round(6).tolist(),support=float(keep.mean()),median_px=float(np.median(error)))

def planes(img,mask,depth,shift):
    # Use a filled background where a moving subject would expose a gap.
    h,w=img.shape[:2]
    fg=np.uint8(mask>.5)*255
    bg=cv2.inpaint(img,cv2.dilate(fg,np.ones((5,5),np.uint8)),4,cv2.INPAINT_TELEA)
    y,x=np.indices((h,w),np.float32)
    back=cv2.remap(bg,x-shift*(.15+.45*depth),y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    subject=cv2.remap(img,x-shift,y,cv2.INTER_LINEAR)
    alpha=cv2.remap(mask,x-shift,y,cv2.INTER_LINEAR)[:,:,None]
    return bg,np.uint8(subject*alpha+back*(1-alpha))

def quality(img):
    g=cv2.cvtColor(img,cv2.COLOR_BGR2GRAY)
    return dict(luma=round(float(g.mean()),2),detail=round(float(cv2.Laplacian(g,cv2.CV_32F).var()),2),
        clipped=round(float(((g<3)|(g>252)).mean()),4))

def compare_asset(ref,asset):
    if asset.ndim!=3 or asset.shape[2]!=4: raise ValueError("Expected RGBA")
    alpha=asset[:,:,3]
    x,y,w,h=cv2.boundingRect(np.uint8(alpha>127))
    if not w or not h: raise ValueError("Empty cutout")
    crop=asset[y:y+h,x:x+w]
    base=cv2.resize(ref,(128,128))
    obj=cv2.resize(crop,(128,128))
    visible=obj[:,:,3]>127
    ratio=w/h/(ref.shape[1]/ref.shape[0])
    gap=float(np.abs(obj[:,:,:3].astype(float)[visible]-base[visible]).mean())
    delta=float(cv2.cvtColor(obj[:,:,:3],cv2.COLOR_BGR2GRAY)[visible].mean()-cv2.cvtColor(base,cv2.COLOR_BGR2GRAY)[visible].mean())
    flags=[]
    if abs(np.log(ratio))>.2: flags.append("aspect")
    if abs(delta)>25: flags.append("exposure")
    if gap>60: flags.append("colour or layout")
    if min(x,y,asset.shape[1]-x-w,asset.shape[0]-y-h)<=0: flags.append("edge contact")
    if w<ref.shape[1] or h<ref.shape[0]: flags.append("insufficient pixels for analysis crop")
    return dict(box=[x,y,w,h],aspect_factor=round(ratio,3),colour_gap=round(gap,2),signed_luma=round(delta,2),review=flags),obj

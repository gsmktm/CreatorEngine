"""Known-answer checks for the shared engine. Run before inspecting source media."""
import cv2, numpy as np
from maps import camera,light,propagate,overlap,planes,quality,compare_asset
from skeleton import solve

rng=np.random.default_rng(22)
im=rng.integers(40,210,(192,256),dtype=np.uint8)
im=cv2.GaussianBlur(im,(3,3),.8)
im[50:140,100:160]=230
mask=np.zeros(im.shape,np.float32)
mask[50:140,100:160]=1
shift=np.float32([[1,0,4],[0,1,-2]])
def move(a): return cv2.warpAffine(a,shift,(256,192),borderMode=cv2.BORDER_REFLECT)
fit=camera(im,move(im),mask)
assert fit and np.max(abs(np.asarray(fit['matrix'])-shift))<.3,fit
assert camera(im,im,np.ones_like(mask)) is None
aligned=overlap(propagate(im,move(im),mask)>.5,move(mask)>.5)
assert aligned>.88,aligned
print('PASS tracking overlap',aligned,'camera',fit)
ramp=np.broadcast_to(np.arange(256,dtype=np.uint8),(192,256))
rgb=cv2.cvtColor(ramp,cv2.COLOR_GRAY2BGR)
_,field=light(rgb)
assert cv2.absdiff(field,rgb).mean()<2
back,warp=planes(rgb,mask,mask,6)
assert np.array_equal(warp[90,113],rgb[90,107])
assert abs(int(warp[90,40,0])-39)<=1
print('PASS light recovery, foreground and background displacement')
for angle in np.linspace(-np.pi,np.pi,65):
    for distance in (0,12,36,64,92,180):
        end=distance*np.array([np.cos(angle),np.sin(angle)])
        for pole in [[0,40],[0,-40]]:
            bones=solve(np.zeros(2),end,np.array(pole),(50,38))
            assert np.allclose(np.linalg.norm(np.diff(bones,axis=0),axis=1),[50,38])
            assert np.isclose(np.linalg.norm(bones[-1]),np.clip(distance,12,88))
print('PASS 780 IK cases')
color=cv2.cvtColor(im,cv2.COLOR_GRAY2BGR)
asset=cv2.copyMakeBorder(cv2.cvtColor(color,cv2.COLOR_BGR2BGRA),5,5,5,5,cv2.BORDER_CONSTANT)
assert not compare_asset(color,asset)[0]['review']
asset[:,:,:3]=0
assert 'exposure' in compare_asset(color,asset)[0]['review']
assert quality(color)['detail']>quality(cv2.GaussianBlur(color,(15,15),4))['detail']
assert quality(np.zeros_like(color))['clipped']==1
print('PASS identical asset, exposure, blur and clipping controls')

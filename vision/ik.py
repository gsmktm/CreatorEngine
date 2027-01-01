"""2-D projected landmarks, confidence gating and fixed-length retargeting."""
import numpy as np

def solve(root,target,pole,lengths):
    a,b=lengths
    if min(a,b)<=0: raise ValueError("Nonpositive bone length")
    delta=target-root
    d=np.linalg.norm(delta)
    axis=delta/d if d>1e-8 else np.array([1.,0.])
    reach=np.clip(d,max(1e-7,abs(a-b)),a+b)
    along=(a*a-b*b+reach*reach)/(2*reach)
    normal=np.array([-axis[1],axis[0]])
    sign=-1 if normal@(pole-root)<0 else 1
    mid=root+along*axis+normal*sign*np.sqrt(max(0,a*a-along*along))
    return np.array([root,mid,root+reach*axis])


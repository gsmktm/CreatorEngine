"""Use annotated 2D tracks, with one observation per frame of the action."""
from math import dist,isfinite
import numpy as np
def grip(samples,tolerance):
    """Positions must come from the same frame and coordinate system."""
    if not samples or not isfinite(tolerance) or tolerance<0: raise ValueError("missing measurements")
    return [i for i,(hand,handle) in enumerate(samples) if hand is None or handle is None
            or not dist(hand,handle)<=tolerance]

def relative_motion(samples):
    delta=[np.subtract(a,b) for a,b in samples]
    return max(dist(d,delta[0]) for d in delta)


def in_set_coordinates(point,left,right):
    """Cancel translation, uniform zoom and roll using two stationary set markers."""
    a,b,p=(complex(*v) for v in (left,right,point))
    if abs(b-a)<1e-6: raise ValueError("collapsed landmarks")
    z=(p-a)/(b-a)
    if not isfinite(abs(z)): raise ValueError("invalid position")
    return z.real,z.imag

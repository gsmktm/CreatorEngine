"""Random-access periodic motion and fixed-length flexible links in image coordinates."""
from math import hypot, isfinite

def cycle(values, phase):
    if len(values)<4 or not all(isfinite(x) for x in values):
        raise ValueError("Provide four or more finite cyclic samples")
    position=(phase%1)*len(values)
    index=int(position)
    u=position-index
    a,b,c,d=(values[(index+j)%len(values)] for j in (-1,0,1,2))
    return b+.5*u*((c-a)+u*((2*a-5*b+4*c-d)+u*(3*(b-c)+d-a)))

def loop(spec,frame):
    if spec["period"]<=0 or not isfinite(spec["period"]):
        raise ValueError("Cycle duration must be positive")
    return cycle(spec["values"],frame/spec["period"]+spec.get("phase",0))

def cable(left,right,length,links=24,wind=0):
    """Solve a discrete hanging strand with exact endpoints and bounded length error."""
    if type(links)!=int or not 2<=links<=256:
        raise ValueError("Choose 2 to 256 links")
    dx,dy=right[0]-left[0],right[1]-left[1]
    distance=hypot(dx,dy)
    if not all(isfinite(v) for v in (distance,length,wind)) or distance<1e-6 or length<distance-1e-6:
        raise ValueError("Cable endpoints coincide or exceed the available length")
    def sample(depth):
        return [(left[0]+dx*u+wind*depth*4*u*(1-u),
                 left[1]+dy*u+depth*4*u*(1-u)) for u in (i/links for i in range(links+1))]
    def span(points):
        return sum(hypot(x2-x1,y2-y1) for (x1,y1),(x2,y2) in zip(points,points[1:]))
    lo,hi=0.,2*length
    for _ in range(26):
        mid=(lo+hi)/2
        if span(sample(mid))<length: lo=mid
        else: hi=mid
    result=sample((lo+hi)/2)
    result[0],result[-1]=tuple(left),tuple(right)
    return result

"""Render diagnostic frames only, including a non-equine two-part fixture."""
from math import dist
from PIL import Image
from stage_controls import rig,track
from mechanics import cable
import json
import hashlib

motion={"period":24,"values":[0,9,0,-9]}
spec=dict(canvas=[220,140],parts=[
    dict(id="handle",crop=[0,0,10,10],anchor=[35,32],pivot=[5,5],angle=motion),
    dict(id="hook",crop=[0,0,10,10],anchor=[175,47],pivot=[5,5],angle=0)],
    links=[dict(left=dict(part="handle",offset=[0,0]),right=dict(part="hook",offset=[0,0]),
                length=165,color="white",width=3,wind=motion|{"values":[0,.1,0,-.1]})])
atlas=Image.new("RGBA",(10,10),"red")
def sample(frame):
    return hashlib.sha256(rig(atlas,spec,frame).tobytes()).hexdigest()
assert sample(0)==sample(24) and sample(6)!=sample(18)
assert sample(37)==sample(13)
for i in range(48):
    a,b=(35,32),(175,47)
    pts=cable(a,b,165,wind=track(motion,i)/90)
    assert pts[0]==a and pts[-1]==b
    assert abs(sum(dist(x,y) for x,y in zip(pts,pts[1:]))-165)<.001
try: cable(a,b,50)
except ValueError: pass
else: raise AssertionError("Overstretched connection accepted")
print("48 length checks, cycle seam, out-of-order evaluation and impossible reach passed")

"""Check stills and uncompressed audio fixtures without exporting a film."""
import os,shutil,tempfile,subprocess
from pathlib import Path
import numpy as np
from PIL import Image
from hand_rig import build
from stage_controls import points,prepare,decorate
from cut import placed_audio
from engine import plan
import studio

with tempfile.TemporaryDirectory() as tmp:
    os.chdir(tmp)
    rig=build("media")
    atlas=Image.open("media/hand-atlas.png")
    assert len(points(rig["parts"],0))==16
    from math import cos,sin,dist
    chain=[dict(id="a",anchor=[0,0],angle=0),dict(id="b",parent="a",anchor=[10,0],angle=0)]
    contact=dict(first="a",second="b",tip=[10,0],x=[[1,10],[3,14]],y=8,**{"in":1,"out":4})
    for frame in (1,2,3):
        x,y,angle=points(chain,frame,[contact])["b"]
        assert dist((x+10*cos(angle),y+10*sin(angle)),(8+frame*2,8))<1e-6
    assert points(chain,4,[contact])==points(chain,4)
    first=points(rig["parts"],0)
    last=points(rig["parts"],22)
    for name in ("thumb","index","middle","ring","little"):
        assert first[name+"2"]!=last[name+"2"]
        assert first[name+"0"][:2]==last[name+"0"][:2]
    shot=dict(id="pose",scene="layers",frames=38,sky="#000000",camera_from=[0,0,0,0],camera_to=[0,0,0,0],
        layers=[dict(file="hand-atlas.png",z=4,width=2,controls={"rig":rig},**{"from":[0,0,0,1],"to":[0,0,0,1]})])
    scene=plan(dict(project="other",episode="sample",mode="review",format="portrait",shots=[shot]),"check")["shots"][0]
    frames=[np.array(studio.draw(scene,f,240,400)) for f in (0,22,36)]
    assert np.array_equal(frames[0],frames[2]) and np.any(frames[0]!=frames[1])
    shutil.copy("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf","media/sign.ttf")
    spec=prepare({"type":[dict(text="Label",font="sign.ttf",size=20,baseline=[10,40],color="white",**{"in":2,"out":6})]})
    plate=Image.new("RGBA",(128,80),(45,45,45,255))
    assert decorate(plate,spec,1).tobytes()==decorate(plate,spec,6).tobytes()==plate.tobytes()
    assert decorate(plate,spec,3).tobytes()!=plate.tobytes()
    lit=decorate(plate,{"ambient":.5,"lights":[dict(x=15,y=15,radius=9,strength=1,color="#ffaa55")]},2)
    assert lit.getpixel((15,15))[0]>lit.getpixel((100,65))[0] and lit.getchannel("A").getextrema()==(255,255)
    pulse=np.zeros(160,dtype="<i2")
    pulse[0]=3276
    out=subprocess.check_output(["ffmpeg","-v","error","-f","s16le","-ar","48000","-ac","1","-i","pipe:0",
        "-filter_complex",placed_audio(0,1,1840,"out"),"-map","[out]","-f","s16le","pipe:1"],input=pulse.tobytes())
    assert np.flatnonzero(np.frombuffer(out,dtype="<i2")).tolist()==[1840]
    print("Five digit chains and 15 joints, rendered pose return, type dwell, light falloff and sample 1840 passed")

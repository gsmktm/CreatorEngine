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

    from stage_controls import cord_points
    cord=dict(left=[12,18],right=[108,18],sag=20,links=8,color="#ffbc50",
              impulses=[dict(frame=9,amplitude=[20,0],decay=3,hz=1.25)])
    for tick in (0,9,15,75):
        pts=cord_points(cord,tick)
        assert pts[0]==(12,18) and pts[-1]==(108,18)
    assert cord_points(cord,15)[4][0]>65
    assert abs(cord_points(cord,75)[4][0]-60)<.05
    panel=Image.new("RGBA",(120,80))
    from PIL import ImageDraw
    ImageDraw.Draw(panel).rectangle((10,10,29,29),fill="red")
    identity=[[0,0],[120,0],[120,80],[0,80]]
    assert decorate(panel,{"corners":identity},0).getpixel((15,15))==(255,0,0,255)
    tilt=[[20,10],[105,3],[118,76],[4,68]]
    moved=decorate(panel,{"corners":tilt},0)
    assert moved.getpixel((12,12))[3]==0 and moved.getbbox()!=panel.getbbox()
    try: decorate(panel,{"corners":tilt[::-1]},0)
    except ValueError: pass
    else: raise AssertionError("folded paper accepted")
    blur=decorate(panel,{"streak":[18,0]},0)
    assert blur.getbbox()[0]<10 and blur.getbbox()[1]==10
    rack=decorate(panel,{"focus_radius":[[0,0],[12,3]]},12)
    assert rack.getpixel((8,20))[3]>0 and rack.getpixel((8,20))[0]>240
    masked=decorate(panel,{"window":[0,0,[[0,0],[10,20]],80]},10)
    assert masked.getbbox()==(10,10,20,30)
    print("Anchored follow-through, paper projection, directional blur, focus and timed matte passed")

    # A camera or moving panel cannot drag its viewport over a fixed overlay.
    shot["layers"][0]["screen_window"]=[0,0,.5,1]
    cropped=plan(dict(project="other",episode="panel",mode="review",format="portrait",shots=[shot]),"check")["shots"][0]
    for f in (0,22):
        im=np.array(studio.draw(cropped,f,240,400))
        assert im[:,:120].any() and not im[:,120:].any()

import tempfile
from native import *
from math import dist

from contacts import grip,relative_motion,in_set_coordinates
assert in_set_coordinates((1,1),(0,0),(2,0))==in_set_coordinates((3,7),(5,5),(5,9))
assert grip([((8,3),(8,3)),((9,2),(12,2)),(None,(1,2))],1)==[1,2]
assert relative_motion([((3,3),(1,2)),((10,5),(8,4))])==0
assert relative_motion([((3,3),(1,2)),((10,8),(8,4))])==3
with tempfile.TemporaryDirectory() as tmp:
    src=Path(tmp)/"clock.mkv"
    with av.open(str(src),"w") as mux:
        v=mux.add_stream("ffv1",rate=25)
        v.width=v.height=64
        v.pix_fmt="yuv420p"
        a=mux.add_stream("pcm_s16le",rate=8000)
        a.layout="mono"
        for p in (0,1,4):
            im=av.VideoFrame.from_ndarray(np.full((64,64,3),80,np.uint8),format="rgb24")
            im.pts=p
            im.time_base=Fraction(1,25)
            mux.mux(v.encode(im))
        mux.mux(v.encode())
        sound=av.AudioFrame.from_ndarray(np.full((1,800),8192,np.int16),format="s16",layout="mono")
        sound.sample_rate=8000
        sound.time_base=Fraction(1,8000)
        sound.pts=400
        mux.mux(a.encode(sound))
        mux.mux(a.encode())
    rows=list(decode(src))
    assert [r["seconds"] for r in rows if r["kind"]=="video"]==[0,.04,.16],rows
    audio=next(r for r in rows if r["kind"]=="audio")
    assert audio["seconds"]==.05 and audio["rms"]==.25,rows
    print("Variable frame spacing, delayed audio, anchor separation and relative motion passed")

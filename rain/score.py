import numpy as np
from scipy.signal import butter,sosfilt
from audio import D, save, speak, SR, SPF
def compile_audio(job):
    stream=speak(job)
    start=0
    clips=[]
    for j,s in enumerate(job["shots"]):
        s["start"]=start
        s["cues"]=[]
        pos=(9 if j==0 else 5)*SPF
        for line in s["lines"]:
            x=next(stream)
            clips.append((start*SPF+pos,x))
            s["cues"].append([round(pos/SR,4),round((pos+len(x))/SR,4),line])
            pos+=len(x)+int(.17*SR)
        s["frames"]=(pos+SPF-1)//SPF+(28 if j==7 else 6)
        start+=s["frames"]
    job["frames"]=start
    n=start*SPF
    voice=np.zeros(n)
    for i,x in clips:
        voice[i:i+len(x)]=x
    music=np.zeros(n)
    fx=np.zeros(n)
    rng=np.random.default_rng(job["seed"])

    def hit(dst,at,freq,life,gain,kind='felt'):
        i=int(at*SR)
        t=np.arange(min(n-i,round(SR*life)))/SR
        if not len(t): return
        z=rng.standard_normal(len(t))
        def tone(r): return np.sin(2*np.pi*freq*r*t)
        if kind=='drop':
            a=sosfilt(butter(2,freq,fs=SR,output='sos'),z)*np.exp(-75*t)
        elif kind=='wood':
            a=(tone(1)+.64*tone(2.32)+1.8*z*np.exp(-140*t))*np.exp(-45*t)
        elif kind=='bell':
            a=(tone(1)+.52*tone(2.67)+.18*tone(3.8))*np.exp(-4*t)
        else:
            a=(tone(1)+.36*tone(2.002)+.18*tone(3.005)*np.exp(-6*t))*(1-np.exp(-90*t))*np.exp(-3.8*t/life)
        dst[i:i+len(t)]+=gain*a
    # Sparse minor ninth chords resolve to major as the spare appears.
    for j,s in enumerate(job["shots"]):
        at=s["start"]/30
        dur=s["frames"]/30
        chord=[[50,57,65,76],[45,64],[46,53,62,69],[43,58,65],[45,60,64],[53,60,69,72],[46,53,62,69],[41,60,65,69,76]][j]
        for k,note in enumerate(chord):
            hit(music,at+k*(.26 if j!=7 else .41),440*2**((note-69)/12),3.8,.036 if k else .052)
        if j==0:
            for q in np.arange(0,dur,.61):
                for p in [0,.108]: hit(fx,q+p,84,.22,.052,'wood')
        if j==1:
            for q in [0,.6,1.2]: hit(fx,at+q,1070,.15,.042,'wood')
        if j==2: hit(fx,at+.12,1232,1.9,.046,'bell')
        if j==3:
            for k in range(6): hit(fx,at+dur*(.08+k*.119),247+k*16,.21,.084,'wood')
            hit(fx,at+dur*.81,101,.28,.17,'wood')
        if j==4: hit(fx,at+dur*.54,480,.2,.067,'wood')
        if j==5:
            for q in rng.uniform(.2,dur-.3,24): hit(fx,at+q,3600,.1,.022,'drop')
        if j==7:
            hit(fx,s["cues"][1][0]+at+.18,128,.27,.14,'wood')
    t=np.arange(n)/SR
    wet=job["shots"][6]["start"]/30
    bed=sosfilt(butter(2,[600,7200],btype="bandpass",fs=SR,output="sos"),rng.normal(size=n))
    fx+=bed*(.005+.021*np.exp(-((t-wet-1.3)/1.7)**2)+.007*np.exp(-t/3))
    for at in list(rng.uniform(0,3,52))+list(rng.uniform(wet-.3,wet+2.7,94)):
        hit(fx,at,rng.uniform(2000,6300),.09,.026,"drop")
    tail=np.minimum(1,np.arange(n)[::-1]/SR)
    mix=voice+tail*(job["music"]*music+job["effects"]*fx)
    save(D/"mix.wav",mix)
    print("DURATIONS",[(s["id"],s["frames"]) for s in job["shots"]])

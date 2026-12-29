"""Frame-aligned dialogue, independent stems and original score. No hosted inference."""
import json, hashlib, subprocess, wave
from pathlib import Path
import numpy as np
from scipy.signal import butter, sosfilt

SR=24000
SPF=SR//30
D=Path("build")
CACHE=Path(".film-cache")
MODELS={
 "kokoro-v1.0.int8.onnx":"ae315a79b623f244700e4afb9246c46a26066782e049ba174bf3ba433970ee9c",
 "voices-v1.0.bin":"bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d"}


def fetch(path,url,expected):
    path.parent.mkdir(parents=True,exist_ok=True)
    if not path.exists():
        subprocess.run(["curl","--fail","-LsS","--retry","3","--max-time","140",url,"-o",str(path)],check=True)
    raw=path.read_bytes()
    actual=(hashlib.sha256(raw).hexdigest() if len(expected)==64 else
            hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest())
    if actual!=expected:
        path.unlink()
        raise ValueError(f"Source changed: {path}")


def save(path,x):
    with wave.open(str(path),"wb") as f:
        f.setparams((1,2,SR,0,"NONE",""))
        f.writeframes((np.clip(x,-.999,.999)*32767).astype("<i2").tobytes())


class TypedSession:
    """Match model-declared input types across Kokoro ONNX exports."""
    def __init__(self,session):
        self.base=session
        self.types={i.name:i.type for i in session.get_inputs()}

    def __getattr__(self,name):
        return getattr(self.base,name)

    def run(self,names,inputs):
        types={"tensor(float)":np.float32,"tensor(int32)":np.int32,"tensor(int64)":np.int64}
        return self.base.run(names,{k:np.asarray(v,dtype=types[self.types[k]]) for k,v in inputs.items()})


def speak(job):
    model=None
    for s in job["shots"]:
        for line in s["lines"]:
            if not job["narration"]:
                yield np.zeros(int(SR*max(1,len(line.split())/2.6)),dtype="f")
                continue
            key=hashlib.sha256(json.dumps([job["voice"],job["speed"],line,MODELS],sort_keys=True).encode()).hexdigest()
            path=CACHE/(key+".npy")
            if not path.exists():
                if model is None:
                    from kokoro_onnx import Kokoro
                    for name,sha in MODELS.items():
                        fetch(CACHE/name,"https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.1/"+name,sha)
                    model=Kokoro(*(str(CACHE/name) for name in MODELS))
                    model.sess=TypedSession(model.sess)
                x,sr=model.create(line,voice=job["voice"],speed=job["speed"],lang="en-us")
                assert sr==SR
                voiced=np.flatnonzero(abs(x)>.004)
                x=x[max(0,voiced[0]-1200):voiced[-1]+2400]
                np.save(path,x)
            x=np.load(path,allow_pickle=False)
            assert np.isfinite(x).all() and np.max(abs(x))>.01
            yield .72*x/np.max(abs(x))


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
        s["frames"]=(pos+SPF-1)//SPF+(17 if j==len(job["shots"])-1 else 3)
        start+=s["frames"]
    job["frames"]=start
    n=start*SPF
    voice=np.zeros(n)
    for i,x in clips:
        voice[i:i+len(x)]=x
    music=np.zeros(n)
    fx=np.zeros(n)
    rng=np.random.default_rng(job["seed"])
    # An original eight-chord progression with glassy, decaying overtones.
    for k,i in enumerate(range(0,n,int(SR*.72))):
        root=[38,34,41,36,38,34,43,45][(k//6)%8]
        note=root+[0,19,24,31,19,26][k%6]
        freq=440*2**((note-69)/12)
        t=np.arange(min(n-i,SR*5))/SR
        a=2*np.pi*freq*t
        tone=np.sin(a)+.34*np.sin(a*1.002)+.15*np.sin(2.001*a)*np.exp(-t*3)
        music[i:i+len(t)]+=(.063 if k%6==0 else .026)*tone*(1-np.exp(-t*15))*np.exp(-t*.94)
    for j,s in enumerate(job["shots"]):
        i=max(0,s["start"]*SPF-SR//3)
        t=np.arange(min(n-i,SR*2))/SR
        air=sosfilt(butter(2,1300,fs=SR,output="sos"),rng.normal(size=len(t)))
        fx[i:i+len(t)]+=.07*air*np.exp(-((t-.3)/.18)**2)
        i=s["start"]*SPF+round(s["cues"][-1][0]*SR)
        t=np.arange(min(n-i,SR*2))/SR
        fx[i:i+len(t)]+=.037*np.sin(t*2*np.pi*[440,660,880,550][j%4])*np.exp(-t*3)*(1-np.exp(-t*90))
    # Reduce the bed smoothly under each voice clip.
    envelope=np.zeros(n)
    for i,x in clips:
        envelope[i:i+len(x)]=1
    bed=music*(1-.52*sosfilt(butter(1,3,fs=SR,output="sos"),envelope)) if job["narration"] else music
    tail=np.minimum(1,np.arange(n)[::-1]/SR)
    mixed=voice+tail*(bed*job["music"]+fx*job["effects"])
    for name,x in (("voice",voice),("score",music),("effects",fx),("mix",mixed)):
        save(D/(name+".wav"),x)
    print("Speech timeline",[(s["id"],s["frames"]) for s in job["shots"]],n/SR,"seconds",flush=True)

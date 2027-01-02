import numpy as np, subprocess as sp, json, base64
from film.audio import speak,SR,SPF,save
from scipy.ndimage import maximum_filter1d,uniform_filter1d
from scipy.io.wavfile import write

def mix(x,notes,events,music,effects):
    n=len(x)
    bed=np.zeros((n,2))
    rng=np.random.default_rng(61)
    if music:
        for f,midi,pan in notes:
            i=round(f*SPF)
            t=np.arange(min(SR,n-i))/SR
            w=2*np.pi*t*440*2**((midi-69)/12)
            pluck=(np.sin(w)+.52*np.sin(2*w+.1)+.21*np.sin(3*w)+.12*np.sin(4*w))*np.exp(-t*(4 if midi<50 else 8))*(1-np.exp(-t*130))
            bed[i:i+len(t)]+=pluck[:,None]*np.array([1-pan,1+pan])*.064
    duck=uniform_filter1d((maximum_filter1d(abs(x),6000)>.035).astype(float),3900)
    bed*=(1-.62*duck[:,None])
    if effects:
        for f,duration,pitch,amp in events:
            i=int(f*SPF)
            t=np.arange(min(int(duration*SR),n-i))/SR
            fx=(rng.normal(size=len(t))*.38+np.sin(6.28*pitch*t)*np.exp(-60*t))*amp*np.exp(-5*t/duration)
            bed[i:i+len(t)]+=fx[:,None]
    bed*=np.minimum(1,np.arange(n)[::-1,None]/7400)
    write('stereo.wav',SR,((x[:,None]+bed).clip(-1,1)*32766).astype('<i2'))

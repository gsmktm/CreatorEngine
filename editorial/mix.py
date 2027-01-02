import numpy as np, subprocess as sp, json, base64
from film.audio import speak,SR,SPF,save
from scipy.ndimage import maximum_filter1d,uniform_filter1d
from scipy.io.wavfile import write

def mix(lines,frames,notes,events,voice='am_michael',music=True,effects=True):
    n=frames*SPF
    x=np.zeros(n)
    takes=speak(dict(voice=voice,speed=1.04,narration=True,shots=[dict(lines=[r[2] for r in lines])]))
    for (start,end,line),a in zip(lines,takes):
        size=(end-start)*SPF
        speed=max(1,len(a)/size)
        print('CLOCK',line,len(a)/SR,speed)
        if speed>1.38: raise ValueError('Rewrite long line: '+line)
        if speed>1:
            raw=sp.check_output(['ffmpeg','-loglevel','error','-f','f32le','-ar',str(SR),'-i','-','-af',f'atempo={speed:.5f},apad,atrim=end_sample={size}','-f','f32le','-'],input=a.astype('<f4').tobytes())
            a=np.frombuffer(raw,'<f4')
        x[start*SPF:start*SPF+len(a)]=a
    save('voice.wav',x)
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
    raw=sp.check_output(['ffmpeg','-loglevel','error','-i','stereo.wav','-ac','1','-ar','16000','-f','wav','-'])
    print('LISTEN',base64.b64encode(raw).decode())

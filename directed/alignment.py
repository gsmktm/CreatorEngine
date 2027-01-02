"""Align the actual retimed voice using CPU CTC against the known English words."""
from film.audio import speak,SPF,SR
import numpy as np,re,subprocess as sp
def tokens(s):
    return re.findall("[A-Z']+",s.upper())
def narrate(job,lines):
    import torch,torchaudio as ta
    torch.set_num_threads(3)
    bundle=ta.pipelines.WAV2VEC2_ASR_BASE_960H
    model=bundle.get_model().eval()
    vocab={v:i for i,v in enumerate(bundle.get_labels())}
    stream=speak(dict(voice=job.get('voice','am_michael'),speed=job.get('speed',1),narration=True,shots=[dict(lines=lines)]))
    clips=list(stream)
    target=round(job['seconds']*30)
    tempo=sum(map(len,clips))/(target*SPF)
    print('CLOCK tempo',tempo,flush=True)
    if not .74<tempo<1.31:raise ValueError('Adjust script length or voice speed')
    full=np.zeros(target*SPF)
    words=[]; edges=[0]
    for idx,(clip,line) in enumerate(zip(clips,lines)):
        end=round(sum(map(len,clips[:idx+1]))/tempo/SPF)
        size=(end-edges[-1])*SPF
        raw=sp.check_output(['ffmpeg','-loglevel','error','-f','f32le','-ar',str(SR),'-i','-','-af',f'atempo={tempo},apad,atrim=end_sample={size}','-f','f32le','-'],input=clip.astype('<f4').tobytes())
        x=np.frombuffer(raw,'<f4').copy()
        full[edges[-1]*SPF:end*SPF]=x
        with torch.inference_mode():
            wave=ta.functional.resample(torch.tensor(x),SR,bundle.sample_rate)
            scores=model(wave[None])[0].log_softmax(-1)
            chars='|'.join(tokens(line))
            labels=torch.tensor([[vocab[k] for k in chars]],dtype=torch.int32)
            path,p=ta.functional.forced_align(scores,labels)
            spans=ta.functional.merge_tokens(path[0],p[0].exp())
        assert len(spans)==len(chars)
        pos=0; row=[]
        for word in tokens(line):
            sub=spans[pos:pos+len(word)]
            pos+=len(word)+1
            row.append(dict(word=word,frame=edges[-1]+round(sub[0].start*len(x)/SPF/scores.size(1)),
                confidence=round(float(np.mean([v.score for v in sub])),3)))
        words.append(row);edges.append(end)
    return full,words

"""Locate spoken words on the source clock for editorial review."""
import base64,gzip,json,sys
from pathlib import Path
import av
from faster_whisper import WhisperModel

src=sys.argv[1]
with av.open(src) as media:
    stream=media.streams.audio[0]
    import numpy as np
    res=av.AudioResampler(format="fltp",layout="mono",rate=16000)
    parts=[]
    for f in media.decode(stream):
        parts.extend(res.resample(f))
    parts.extend(res.resample(None))
    origin=float(parts[0].time)
    samples=np.zeros(round((float(parts[-1].time)-origin)*16000)+parts[-1].samples,dtype=np.float32)
    for part in parts:
        pos=round((float(part.time)-origin)*16000)
        samples[pos:pos+part.samples]=part.to_ndarray().ravel()
model=WhisperModel("base.en",device="cpu",compute_type="int8",cpu_threads=3)
segments,_=model.transcribe(samples,language="en",word_timestamps=True,beam_size=4,condition_on_previous_text=False)
words=[dict(text=w.word.strip(),start=round(origin+w.start,3),end=round(origin+w.end,3),
            confidence=round(w.probability,3)) for s in segments for w in (s.words or [])]
if not words:
    gain=min(12,.9/max(.001,np.quantile(abs(samples),.995)))
    segments,_=model.transcribe(np.clip(samples*gain,-1,1),language="en",word_timestamps=True,
        condition_on_previous_text=False,no_speech_threshold=None,beam_size=5)
    words=[dict(text=w.word.strip(),start=round(origin+w.start,3),end=round(origin+w.end,3),
            confidence=round(w.probability,3),review="low-speech fallback") for s in segments for w in (s.words or [])]
if not words: print("Speech requires manual alignment")
out=Path("measurements")
out.mkdir(exist_ok=True)
payload=json.dumps(words,ensure_ascii=False).encode()
(out/"speech.json").write_bytes(payload)
print("WORDS",len(words),"median confidence",(sorted(w["confidence"] for w in words)[len(words)//2] if words else None))
print("SPEECHPACK",base64.b64encode(gzip.compress(payload,mtime=0)).decode())

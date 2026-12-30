"""Locate spoken words on the source clock for editorial review."""
import base64,gzip,json,sys
from pathlib import Path
import av
from faster_whisper import WhisperModel

src=sys.argv[1]
with av.open(src) as media:
    stream=media.streams.audio[0]
    origin=float(next(media.decode(stream)).time)
model=WhisperModel("base.en",device="cpu",compute_type="int8",cpu_threads=3)
segments,_=model.transcribe(src,language="en",word_timestamps=True,beam_size=4,condition_on_previous_text=False)
words=[dict(text=w.word.strip(),start=round(origin+w.start,3),end=round(origin+w.end,3),
            confidence=round(w.probability,3)) for s in segments for w in (s.words or [])]
if not words: raise ValueError("No speech timing returned")
out=Path("measurements")
out.mkdir(exist_ok=True)
payload=json.dumps(words,ensure_ascii=False).encode()
(out/"speech.json").write_bytes(payload)
print("WORDS",len(words),"median confidence",sorted(w["confidence"] for w in words)[len(words)//2])
print("SPEECHPACK",base64.b64encode(gzip.compress(payload,mtime=0)).decode())

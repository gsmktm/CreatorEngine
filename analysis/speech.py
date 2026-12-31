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

from statistics import median
language = sys.argv[2] if len(sys.argv)>2 else "en"
out = Path("measurements")
out.mkdir(exist_ok=True)
attempts = []
words = []
for size, use_vad in [("base", False), ("small", True)]:
    model_name = size + ".en" if language=="en" else size
    try:
        model = WhisperModel(model_name, device="cpu", compute_type="float32", cpu_threads=3)
        segments, info = model.transcribe(samples, language=None if language=="auto" else language,
            word_timestamps=True, beam_size=3, temperature=0, condition_on_previous_text=False,
            vad_filter=use_vad, vad_parameters={"min_silence_duration_ms":400})
        result = [dict(text=w.word.strip(), start=round(origin+w.start,3),
                       end=round(origin+w.end,3), confidence=round(w.probability,3))
                  for s in segments for w in (s.words or []) if w.word.strip() and w.end>w.start]
        confidence = median(w["confidence"] for w in result) if result else 0
        attempts.append(dict(model=model_name, language=info.language, vad=use_vad,
                             words=len(result), median=confidence))
        if result:
            words = result
        if confidence>=.6:
            break
    except Exception as error:
        attempts.append(dict(model=model_name, error=type(error).__name__))
    finally:
        (out/"speech-attempts.json").write_text(json.dumps(attempts))
        print("SPEECH CHECK", attempts[-1], flush=True)

payload=json.dumps(words,ensure_ascii=False).encode()
(out/"speech.json").write_bytes(payload)
print("WORDS",len(words))
print("SPEECHPACK",base64.b64encode(gzip.compress(payload,mtime=0)).decode())

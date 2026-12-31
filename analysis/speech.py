"""Transcribe mono audio on CPU and retain the presentation clock."""
import json
import sys
from pathlib import Path
from statistics import median
import av
import torch
import whisper
from faster_whisper.audio import decode_audio

torch.set_num_threads(3)
source = sys.argv[1]
language = sys.argv[2] if len(sys.argv)>2 else "en"
out = Path("measurements")
out.mkdir(exist_ok=True)
with av.open(source) as media:
    first = next(media.decode(audio=0))
    origin = float(first.time or 0)
samples = decode_audio(source, sampling_rate=16000)
model_name = "base.en" if language=="en" else "base"
model = whisper.load_model(model_name, device="cpu")
result = model.transcribe(samples, language=None if language=="auto" else language,
                          word_timestamps=True, fp16=False, verbose=None,
                          temperature=0, condition_on_previous_text=False)
words = []
for segment in result["segments"]:
    for word in segment.get("words", []):
        if word["end"]<=word["start"] or not word["word"].strip():
            continue
        words.append(dict(text=word["word"].strip(), start=round(origin+word["start"],3),
                          end=round(origin+word["end"],3), confidence=round(word["probability"],3)))
report = dict(model=model_name, backend="openai-whisper", language=result["language"],
              words=len(words), median=median(w["confidence"] for w in words) if words else 0)
print("SPEECH CHECK",report,flush=True)
(out/"speech-attempts.json").write_text(json.dumps([report]))
(out/"speech.json").write_text(json.dumps(words, ensure_ascii=False))

import contextlib
import json
import tempfile
import unittest
from pathlib import Path
from engine import ROOT
from cut import cut,run

class EditTest(unittest.TestCase):
    def test_mixed_media_approval_and_reuse(self):
        job=json.loads((ROOT/"projects/edit.example.json").read_text())
        with tempfile.TemporaryDirectory() as d, contextlib.chdir(d):
            Path("media").mkdir()
            run("-f","lavfi","-i","color=c=teal:size=320x240:rate=30:duration=1",
                "-f","lavfi","-i","sine=frequency=400:duration=1","-c:v","libx264","-c:a","aac","media/sample.mp4")
            run("-f","lavfi","-i","sine=frequency=550:duration=0.3","media/tone.wav")
            rev,_=cut(job,"out","stills")
            self.assertEqual(len(list((Path("out")/rev).glob("*.jpg"))),2)
            self.assertEqual(cut(job,"out","preview"),(rev,["opening","interview"]))
            cut(job,"out","final",rev)
            job["tracks"][0]["enabled"]=False
            job["clips"][1]["original_audio"]=False
            with self.assertRaises(ValueError):
                cut(job,"out","final",rev)
            self.assertEqual(cut(job,"out","preview")[1],[])
            job["clips"][0]["visual"]["seed"]=7
            job["captions"]=False
            self.assertEqual(cut(job,"out","preview")[1],["opening"])
            job["mode"]="automatic"
            job["format"]="portrait"
            cut(job,"out","final")

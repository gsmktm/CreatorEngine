import copy
import json
import subprocess as sp
import tempfile
import unittest
from pathlib import Path
from engine import ROOT, resolve, plan, balance, authorize, SIZES
from studio import make
from study import study
from tram import pose


class Lab(unittest.TestCase):
    def setUp(self):
        self.job = json.loads((ROOT/"projects/demo.json").read_text())

    def test_isolation(self):
        a,b = resolve(self.job)
        self.assertTrue(a["settings"]["captions"])
        self.assertNotIn("caption",b)
        fresh = copy.deepcopy(self.job)
        fresh.pop("episode_settings")
        self.assertEqual(resolve(fresh)[0]["settings"],{"techniques":[], "captions":False})
        self.assertEqual(resolve(fresh)[0]["sky"],a["sky"])
        self.job["shots"][0]["settings"]={"techniques":[]}
        self.assertEqual(resolve(self.job)[0]["settings"]["techniques"],[])
        self.assertIn("lag", resolve(self.job)[1]["settings"]["techniques"])

    def test_reject_unbuilt(self):
        for field,value in (("techniques",["light"]),("music",True),("captions","false")):
            self.job["episode_settings"]={field:value}
            with self.assertRaises(ValueError):
                resolve(self.job)

    def test_approval_and_reuse(self):
        old=plan(self.job,"v1")
        with self.assertRaises(ValueError):
            authorize(self.job,old["revision"],None)
        self.job["shots"][0]["accent"]="#00ff88"
        new=plan(self.job,"v1")
        self.assertNotEqual(old["chunks"][0],new["chunks"][0])
        self.assertEqual(old["chunks"][3:],new["chunks"][3:])
        with self.assertRaises(ValueError):
            authorize(self.job,new["revision"],old["revision"])
        self.job["mode"]="automatic"
        authorize(self.job,new["revision"],None)

    def test_balance(self):
        chunks=plan(self.job,"v1")["chunks"]
        costs={c["key"]:n for c,n in zip(chunks,[30,25,5,3,2])}
        bins=balance(chunks,costs,2)
        self.assertEqual(sorted(b["cost"] for b in bins),[32,33])
        self.assertCountEqual([c for b in bins for c in b["chunks"]],chunks)
        self.assertEqual(len(balance(chunks,costs,20)),5)

    def test_motion(self):
        for fmt,(w,h) in SIZES.items():
            self.job["format"]=fmt
            s=resolve(self.job)[0]
            p=[pose(s,f,w,h) for f in range(s["frames"])]
            self.assertLess(p[1][0]-p[0][0],p[45][0]-p[44][0])
            self.assertLess(min(row[2] for row in p),-.02)
            self.assertGreater(max(row[2] for row in p),.02)
            self.assertAlmostEqual(p[-1][2],0)
            for x,y,_,_ in p:
                self.assertAlmostEqual(y,(.47-.19*x/w)*h)
                self.assertTrue(.15*w<x<.85*w and y+.26*min(w,h)<.8*h)

    def test_audio_cut_fixture(self):
        with tempfile.TemporaryDirectory() as tmp:
            video=Path(tmp)/"cut.mp4"
            sp.run(["ffmpeg","-v","error","-f","lavfi","-i",
                    "color=black:s=96x54:r=30:d=0.5[b];color=white:s=96x54:r=30:d=0.5[w];[b][w]concat=n=2:v=1:a=0",
                    "-f","lavfi","-i","sine=frequency=330:duration=1","-c:v","libx264","-c:a","aac",str(video)],check=True)
            report=study(video,tmp)
            self.assertEqual(report["candidate_cuts"],[15])
            self.assertEqual(report["frames"],30)
            self.assertTrue((Path(tmp)/"audio.csv").stat().st_size>40)

    def test_hd_export(self):
        with tempfile.TemporaryDirectory() as tmp:
            for s in self.job["shots"]:
                s["frames"]=6
            self.job["format"]="portrait"
            with self.assertRaises(ValueError):
                make(self.job,"final",tmp)
            review=make(self.job,"stills",tmp)
            result=make(self.job,"final",tmp,review.name)
            self.assertEqual(study(result,tmp)["dimensions"],[1080,1920])
            self.assertEqual(study(make(self.job,"preview",tmp,start=4,limit=5),tmp)["frames"],5)
            self.job["shots"][1]["seed"]+=1
            with self.assertRaises(ValueError):
                make(self.job,"final",tmp,review.name)
            self.job["mode"]="automatic"
            make(self.job,"final",tmp)
            self.assertEqual(len(list((review.parent/"chunks").glob("*.mp4"))),5)

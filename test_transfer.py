import json
import os
import tempfile
import unittest
from pathlib import Path
from PIL import Image
from engine import ROOT,plan
import studio

class Transfer(unittest.TestCase):
    def test_separate_project_artwork_and_screen_motion(self):
        old=Path.cwd()
        with tempfile.TemporaryDirectory() as tmp:
            try:
                os.chdir(tmp)
                Path("media").mkdir()
                Image.new("RGBA",(20,20),"white").save("media/subject.png")
                shot=dict(id="move",scene="layers",frames=52,sky="#000000",
                    camera_from=[0,0,0,0],camera_to=[0,0,0,0],
                    layers=[dict(file="subject.png",z=4,width=.12,
                        **{"from":[-.5,0,0,1],"to":[.5,0,0,1]},position_curve="carriage-settle")])
                job=dict(project="independent",episode="marker",mode="review",format="portrait",shots=[shot])
                def positions():
                    scene=plan(job,"test")["shots"][0]
                    result=[]
                    for f in (0,24,51):
                        box=studio.draw(scene,f,240,400).getbbox()
                        result.append((box[0]+box[2])/2)
                    return result
                start,peak,end=positions()
                self.assertGreater(peak-end,.45*(end-start))
                del shot["layers"][0]["position_curve"]
                start,mid,end=positions()
                self.assertLess(start,mid)
                self.assertLess(mid,end)
            finally: os.chdir(old)

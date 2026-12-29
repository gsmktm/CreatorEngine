import json
import unittest
from engine import ROOT, resolve
from eclipse import layout, draw
from optics import Camera


class Science(unittest.TestCase):
    def setUp(self):
        self.job=json.loads((ROOT/"projects/science.json").read_text())

    def test_occlusion(self):
        for fmt in ("landscape","portrait","square"):
            self.job["format"]=fmt
            s=resolve(self.job)[0]
            for f in (0,90,179):
                cam,(x,y,r),(mx,my,mr),_=layout(s,f,*s["size"])
                self.assertGreater(mr,r)
                if f==0:
                    self.assertLess(mx,x-r)
                if f==179:
                    self.assertAlmostEqual(x,mx)
                    self.assertAlmostEqual(y,my)
        with self.assertRaises(ValueError):
            Camera(360,640).project(0,0,-1)

    def test_no_style_leak(self):
        self.job["episode_settings"]={"techniques":["action"],"captions":False}
        s=resolve(self.job)[0]
        def pixels(s):
            return draw(s,60,144,256).tobytes()
        self.assertEqual(pixels(s),pixels(dict(s,accent="#ffe011",parallax_ratio=1)))
        self.job["episode_settings"]["techniques"]=["action","accent"]
        self.assertNotEqual(pixels(s),pixels(resolve(self.job)[0]))

    def test_end_of_flash(self):
        import numpy as np
        s=resolve(self.job)[0]
        def peak(f):
            _,(x,y,r),_,_=layout(s,f,180,320)
            patch=np.asarray(draw(s,f,180,320))[round(y)-7:round(y)+2,round(x+.76*r):round(x+.94*r)]
            return patch.mean()
        self.assertGreater(peak(126),peak(179)+10)

    def test_guard(self):
        self.job["shots"][0]["parallax_ratio"]=99
        with self.assertRaises(ValueError):
            resolve(self.job)

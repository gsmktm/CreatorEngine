from pathlib import Path
from unittest.mock import patch
import tempfile
import json
import unittest
from PIL import Image
import layers
from engine import ROOT, plan, authorize
from studio import make


class Layers(unittest.TestCase):
    def test_sort_and_invalidation(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(layers,"MEDIA",Path(tmp)):
            root=Path(tmp)
            bg=root/"background.jpg"
            Image.new("RGB",(96,96),"#113366").save(bg)
            Image.new("RGBA",(80,70),"red").save(root/"subject.png")
            Image.new("RGBA",(20,30),"#ffff0000").save(root/"foreground.png")
            job=json.loads((ROOT/"projects/layers.example.json").read_text())
            shot=job["shots"][0]
            shot["frames"]=9
            shot["layers"].reverse()
            p=plan(job,"v")
            ready=p["shots"][0]
            self.assertEqual([r["z"] for r in ready["layers"]],[10,5,3])
            self.assertEqual(layers.draw(ready,8,180,320).getpixel((90,160)),(255,0,0))
            self.assertNotEqual(layers.draw(ready,0,180,320).getpixel((90,160)),(255,0,0))
            self.assertTrue(make(job,"preview",root).exists())
            Image.new("RGB",(96,96),"green").save(bg)
            q=plan(job,"v")
            with self.assertRaises(ValueError):
                authorize(job,q["revision"],p["revision"])
            self.assertNotEqual(p["revision"],q["revision"])
            self.assertNotEqual(p["chunks"][0],q["chunks"][0])
            shot["camera_to"][2]=4
            with self.assertRaises(ValueError):
                plan(job,"v")

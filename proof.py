"""Fixture comparison only. No user projects are auto-approved."""
import json
import base64
from io import BytesIO
from pathlib import Path
from PIL import Image, ImageDraw
from studio import make, draw
from engine import resolve
from study import study

job = json.loads(Path("projects/science.json").read_text())
out = Path("out/second")
make(job,"stills",out)
preview = make(job,"preview",out)
report = study(preview,out/"analysis")
assert report["frames"]==180 and report["dimensions"]==[360,640]
s = resolve(job)[0]
sheet = Image.new("RGB",(960,2*428+52),"#080d18")
for j, features in enumerate((["action","ease"],s["settings"]["techniques"])):
    row = dict(s, settings=dict(s["settings"], techniques=features))
    y = j*454
    ImageDraw.Draw(sheet).text((8,y+4),"Position and timing" if not j else "Perspective, glow and accent",fill="white")
    for i,t in enumerate((0,72,126,166)):
        img = draw(row,t,360,640).resize((240,427),Image.Resampling.LANCZOS)
        sheet.paste(img,(240*i,y+25))
sheet.save(out/"Comparison.jpg",quality=92)
buf=BytesIO()
sheet.resize((720,681)).save(buf,format="JPEG",quality=90)
print("SCIENCE_JPG",base64.b64encode(buf.getvalue()).decode())

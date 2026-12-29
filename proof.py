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

page = Path("out/Review.html")
html = page.read_text(encoding="utf-8")
extra = """<small>CREATOR ENGINE &nbsp; / &nbsp; MOTION STUDY 02</small>
<h1>Totality</h1>
<p>Watch how the Moon crosses the light and how the near ridge moves faster than the far ridge.
This is a silent, stylized motion study. The upper strip below shows the same timing with effects disabled.</p>
<video controls loop playsinline style="height:72vh" src="data:video/mp4;base64,"""+base64.b64encode(preview.read_bytes()).decode()+'"></video>'
extra += '<img style="margin:24px 0 64px" alt="Two rows comparing the same eclipse with and without light and depth" src="data:image/jpeg;base64,'+base64.b64encode((out/"Comparison.jpg").read_bytes()).decode()+'">'
page.write_text(html.replace("<small>CREATOR ENGINE",extra+"<small>CREATOR ENGINE",1), encoding="utf-8")

# A bounded full-resolution contact test across the final glint. No full production approval.
from studio import segment
segment(s,115,145,(1080,1920),out/"Contact-1080p30.mp4")

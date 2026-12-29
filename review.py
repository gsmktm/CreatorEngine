"""Build a portable review page for the synthetic test project."""
import base64
import json
from pathlib import Path
from html import escape
from PIL import Image
from io import BytesIO


def data(content):
    return base64.b64encode(content).decode("ascii")


def sheet(out):
    video, = out.glob("alpine/last-crossing/*/preview-*.mp4")
    folder = video.parent
    plan = json.loads((folder/"plan.json").read_text())
    rows = []
    for shot in plan["shots"]:
        imgs = []
        for path in sorted(folder.glob(shot["id"]+"-*.jpg")):
            buf = BytesIO()
            with Image.open(path) as img:
                img.thumbnail((420,420))
                img.save(buf,format="JPEG",quality=90)
            if len(imgs) in (0,2,4):
                print("FIXTURE_JPG",path.stem,data(buf.getvalue()))
            f = int(path.stem.split("-")[-1])
            imgs.append(f'<figure><img alt="Frame {f}" src="data:image/jpeg;base64,{data(buf.getvalue())}"><figcaption>Frame {f}</figcaption></figure>')
        rows.append(f'<h2>{escape(shot["id"].title())}</h2><div>{"".join(imgs)}</div>')
    page = """<!doctype html><html lang=en><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1">
<title>CreatorEngine • Motion review</title>
<style>
body{background:#0d1622;color:#eef4ff;font:16px/1.5 system-ui;margin:5% auto;width:min(1100px,92%)}
small,figcaption{color:#9fe1d3}h1{font-size:clamp(30px,5vw,54px);letter-spacing:-.04em;margin:.25em 0}
video{width:100%;max-height:60vh;background:#050c15;border-radius:14px}
div{display:grid;grid-template-columns:repeat(auto-fit,minmax(148px,1fr));gap:12px}
figure{margin:0}img{width:100%;border-radius:8px}code{overflow-wrap:anywhere;color:#9fe1d3}
</style>
<small>CREATOR ENGINE &nbsp; / &nbsp; MOTION STUDY 01</small>
<h1>The last crossing</h1>
<p>Watch the wheel on the cable, the cabin as it settles and the near trees moving against distant peaks.
The second shot switches captions off. This five-second test is silent.</p>
<video controls loop playsinline src="data:video/mp4;base64,"""+data(video.read_bytes())+'"></video>'
    page += "".join(rows)
    page += "<h2>Give feedback in chat</h2><p>Name the shot or second and what to keep or change. Say whether the change is for this shot, this episode or future episodes. This page sends nothing.</p>"
    page += "<p>Review ID &nbsp; <code>"+escape(plan["revision"])+"</code></p></html>"
    (out/"Review.html").write_text(page,encoding="utf-8")


if __name__=="__main__":
    sheet(Path("out"))

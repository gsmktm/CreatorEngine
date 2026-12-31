"""Motion study of the opening, with independent artwork and supplied comparison audio."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from functools import lru_cache
import math
import subprocess
import io
import base64
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
from pose import rig

WIDTH, HEIGHT = 1080, 1920
END = 158
SKY = Image.open(Path(__file__).with_name("sky.png")).convert("RGB").resize((1296,2304))
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
CAPTIONS = [(0,"Your AI animations"),(27,"look cheap"),(46,"because you're"),
            (65,"not directing"),(81,"them well."),(105,"Here's how"),
            (118,"to make them"),(128,"look professional.")]


def ease(frame, start, end):
    p = max(0,min(1,(frame-start)/(end-start)))
    return p*p*(3-2*p)


def subject(index):
    image = rig(index/24)
    image.save(f"cycles/{index}.png",compress_level=1)


@lru_cache(maxsize=24)
def cycle(index):
    return Image.open(f"cycles/{index}.png").convert("RGBA")


def badge(image, text, center, size, fill, ink):
    font = ImageFont.truetype(FONT,size)
    d = ImageDraw.Draw(image)
    x,y = center
    l,t,r,b = d.textbbox((x,y),text,font=font,anchor="mm")
    d.rounded_rectangle((l-15,t-11,r+15,b+11),radius=7,fill=fill)
    d.text((x,y),text,fill=ink,anchor="mm",font=font)


def frame(i):
    wide = ease(i,1,29)
    close = ease(i,96,143)
    drift = math.sin(i*math.pi/54)
    x = int(24 + 1.04*i)
    y = int(94 + 50*drift)
    scene = SKY.crop((x,y,x+WIDTH,y+HEIGHT)).filter(ImageFilter.GaussianBlur(3+4*close))
    art = cycle(i%24)
    width = round(3000-1990*wide+2070*close)
    scale = width/art.width
    focus_x = 510 + wide*790 + close*695
    focus_y = 525 + wide*120 - close*165
    offset = (round(540-focus_x*scale+32*drift),round(852-focus_y*scale+28*math.sin(i*.125)))
    layer = art.resize((width,round(art.height*scale)),Image.Resampling.LANCZOS)
    scene.paste(layer,offset,layer)
    panel = round(614*(ease(i,20,44)-ease(i,89,110)))
    if panel>0:
        box = Image.new("RGB",(1080,614),"#72b4c4")
        d = ImageDraw.Draw(box)
        for j in range(9):
            xx=(j*186+i*4)%1490-250
            d.ellipse((xx,386+(j%3)*48,xx+345,780),fill="#f8ddc2",outline="#534852",width=4)
        sketch=cycle(0).resize((760,409),Image.Resampling.LANCZOS)
        tones=ImageOps.posterize(sketch.convert("RGB"),2)
        box.paste(tones,(138+round(35*drift),63),sketch)
        badge(box,"Undirected",(157,549),32,"#18191a","#ffffff")
        d.rectangle((0,602,1080,614),fill="black")
        scene.paste(box,(0,panel-614))
        badge(scene,"Directed",(127,panel+44),32,"#18191a","#ffffff")
    start,text = next(item for item in reversed(CAPTIONS) if item[0]<=i)
    badge(scene,text,(540,1244+round(25*(1-ease(i,start,start+3)))),54,"#d4ff13","#11130c")
    if i in (0,30,74,96,143,157):
        buf=io.BytesIO()
        scene.resize((360,640)).save(buf,"JPEG",quality=90)
        print("PROOF"+str(i),base64.b64encode(buf.getvalue()).decode(),flush=True)
    return scene.tobytes()


if __name__=="__main__":
    Path("cycles").mkdir(exist_ok=True)
    with ProcessPoolExecutor(3) as pool:
        list(pool.map(subject,range(24)))
        command=["ffmpeg","-loglevel","error","-f","rawvideo","-pixel_format","rgb24",
                 "-video_size","1080x1920","-framerate","30","-i","-","-i","references/carriage.mp4",
                 "-map","0:v","-map","1:a:0","-t",str(END/30),"-c:v","libx264","-threads","2",
                 "-preset","veryfast","-crf","16","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k",
                 "-ar","48000","-movflags","+faststart","opening.mp4"]
        with subprocess.Popen(command,stdin=subprocess.PIPE) as enc:
            for first in range(0, END, 12):
                for pixels in pool.map(frame,range(first,min(first+12,END))):
                    enc.stdin.write(pixels)
            enc.stdin.close()
            if enc.wait(): raise RuntimeError("Encoding failed")

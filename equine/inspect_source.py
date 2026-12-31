"""Preview the source clock and actual atlas alongside the rig checks."""
import av
import io
import base64
from PIL import Image, ImageDraw, ImageOps

def emit(image, name):
    stream = io.BytesIO()
    image.convert("RGB").save(stream, "JPEG", quality=88)
    print(name, base64.b64encode(stream.getvalue()).decode())

emit(Image.open("equine/parts.png").resize((768,512)), "ATLAS")
board = Image.new("RGB",(960,1440))
draw = ImageDraw.Draw(board)
targets = [0,30,85,143,160,215,300,354,450,518,605,740,798,829,888,925,964,1015,1045,1090,1185,1270,1320,1370,1420,1480,1500,1515,1520,1523]
with av.open("references/carriage.mp4") as media:
    for i, frame in enumerate(media.decode(video=0)):
        if i in targets:
            position = targets.index(i)
            x,y = (position%6)*160,(position//6)*288
            board.paste(ImageOps.contain(frame.to_image(),(160,266)),(x,y))
            draw.text((x,y+267),str(i),fill="white")
emit(board,"SOURCE")

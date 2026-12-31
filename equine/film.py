"""Flying carriage study. Source imagery is excluded from the renderer."""
import sys, math, json, base64
from pathlib import Path
from functools import lru_cache
import numpy as np
import cv2
from PIL import Image
from pose import rig, atlas
from workshop.stage import place, label, crop, split, captions, overshoot
from workshop.motion import smooth, whip, ribbon
from math import sin, cos, pi, exp
cv2.setNumThreads(1)
root=Path(__file__).parent
art=np.array(Image.open(root/"theatre.png").convert("RGBA"))
sky=np.array(Image.open(root/"sky.png").convert("RGB"))
city=art[491:764,20:1510,:3].copy()
cloud=art[779:1024].copy()
whale=art[:478].copy()
cues=json.loads((root/"cues.json").read_text())
lime="#d6ff00"
# Match a cool sky and a warmer backlit horizon.
sky=cv2.transform(sky,np.float32([[.74,.06,0,0],[0,.88,.03,12],[0,.12,.86,24]]))
sky=cv2.GaussianBlur(sky,(13,13),4)
rng=np.random.default_rng(53)
paper=np.clip(rng.normal(0,3,(1920,1080)), -8,8).astype(np.int16)

@lru_cache(30)
def actor(k):
    return np.array(rig(k/22))

def team(i):
    return actor(int(i)%22)

def canvas(rgb=(11,13,15),height=1920):
    return np.full((height,1080,3),rgb,np.uint8)

def skyward(i,h=1920):
    scene=crop(sky,1080,h,.5+.37*sin(i*.016),.40+.08*sin(i*.019),1.15)
    place(scene,cloud,535+190*sin(i*.017),h*.22,1930,opacity=.66)
    place(scene,cloud,420+250*sin(i*.025),h*.76,2000,opacity=.90)
    return scene

def fly(i,close=0,wide=1):
    view=skyward(i)
    width=round(2900-1830*wide+2470*close)
    x=535+(1295-(559+736*wide+704*close))*width/2600
    y=819+(700-(526+78*wide-136*close))*width/2600
    place(view,team(i+4),x+27*sin(i*.057),y+43*sin(i*.102),width,1.5*sin(i*.055))
    place(view,cloud,405+670*sin(.035*i),1620+70*sin(.049*i),2710,opacity=.91)
    return view

def sketch(image):
    small=cv2.resize(image,(540,320))
    color=cv2.bilateralFilter(small,7,65,65)
    color=(color//38)*38+16
    edges=cv2.Canny(small,70,150)
    color[edges>0]=[42,34,38]
    return color

@lru_cache(8)
def panel(number):
    board=canvas((100,173,192),640)
    for j in range(17):
        cv2.circle(board,(j*81-65,625-j%4*35),120,(241,209,188),-1)
    if number in (0,1,4):
        if number==0: place(board,team(5),540,299,995)
        if number==1: place(board,team(8),-357,536,3180)
        if number==4: place(board,team(15),1350,440,2900)
    elif number==2: board=crop(city,1080,640,.29)
    elif number==5:
        board=crop(city,1080,640,.75)
        place(board,team(11),505,355,873)
    else:
        place(board,whale,540,320,1030)
    return sketch(board)

def opening(i):
    wide=smooth(14,32,i)
    close=smooth(104,131,i)
    scene=fly(i,close,wide)
    height=round(620*(smooth(24,43,i)-smooth(93,110,i)))
    if height>5:
        top=crop(panel(0),1080,620,.5+.42*sin(i*.07),.5+.47*cos(i*.08),1.31)
        # The foreground and distant planes move at separate rates.
        place(scene,cloud,-650+21*(i-24),1441+42*sin(.075*i),1860,opacity=.55)
        scene=split(top[620-height:],scene[height:],"Not directed","Directed")
    return scene

def plate(i):
    out=canvas()
    out[::48,:]=[20,23,26]
    out[:,::48]=[20,23,26]
    return out

def card(out,image,x,y,w,angle=0):
    border=cv2.copyMakeBorder(image,6,6,6,6,cv2.BORDER_CONSTANT,value=(239,231,201))
    place(out,border,x,y,w,angle)

def tutorial(i):
    out=plate(i)
    if i<250:
        t=smooth(158,186,i)
        prev=fly(157,1)
        place(out,prev[382:1082],540,610,1080-335*t,opacity=1-t)
        if t>.15:
            y=round(635+100*(1-t))
            label(out,"Hello, night owl",570,y-163,67,"#f3e4d1",serif=True)
            for spoke in range(12):
                a=spoke*pi/6+i*.02
                cv2.line(out,(235,y-163),(235+int(32*cos(a)),y-163+int(32*sin(a))),(212,103,73),6,cv2.LINE_AA)
            cv2.rectangle(out,(70,y-45),(1010,y+255),(39,39,38),-1)
            count=round(smooth(172,236,i)*121)
            for j,line in enumerate(["Two horses pull a carriage through", "the clouds. It lands in a city, then", "flies above a whale carrying a town."]):
                label(out,line[:max(0,count-35*j)],535,y+16+61*j,42,width=860)
            cv2.circle(out,(934,y+188),33,(210,99,67),-1)
            label(out,"↑",934,y+188,43)
    elif i<334:
        label(out,"Six keyframes",540,340,67,serif=True)
        for n in range(6):
            u=smooth(250+n*4,274+n*4,i)
            if u>0:
                tile=crop(panel(n),302,331,.46,.5)
                card(out,tile,198+342*(n%3),570+359*(n//3)+210*(1-u),max(2,318*u),(-1)**n*4*(1-u))
        label(out,"Sketch it as keyframes.",540,1490,46,box="#303031")
    elif i<463:
        progress=smooth(334,388,i)
        card(out,panel(0),540,665,round(480+470*progress))
        label(out,"Sketch",180,454,35,box="#121416")
        for n,line in enumerate(["Two white horses and a carriage", "Oil painting, warm light from the left", "One subject only.", "Plain background."]):
            if i>=350+n*14:
                label(out,line,540,980+n*59,38,"#19191b" if n>=2 else "#eee7d5",lime if n>=2 else None)
    elif i<649:
        for k,title in enumerate(["Google Flow","Higgsfield","Magnific"]):
            active=k==min(2,max(0,(i-529)//26))
            label(out,title,205+338*k,376,39,"#111111" if active else "#fafafa",lime if active else "#242427",width=287)
        cv2.rectangle(out,(65,460),(1015,963),(24,98,114),-1)
        place(out,team(5),540,701,875,opacity=smooth(463,492,i))
        label(out,"Nano Banana",230,507,32,box="#121416")
        for k,img in enumerate([whale,cloud,team(13)]):
            if i>506+27*k:
                x=219+k*322
                cv2.rectangle(out,(x-149,985),(x+149,1160),(33,81,90),-1)
                place(out,img,x,1070,279,opacity=smooth(506+27*k,524+27*k,i))
    else:
        t=smooth(647,737,i)
        view=skyward(i)
        height=round(1920*smooth(675,768,i))
        out[:height]=view[:height]
        cutout=np.asarray(atlas())
        layers=[(cutout[:533],457,705,713),(cutout[540:,425:1140],795,849,394),
                (cutout[542:,:426],386,932,246),(cutout[601:,1140:],849,964,154)]
        explode=sin(pi*t)
        for k,(item,x,y,w) in enumerate(layers):
            place(out,item,x+(x-540)*.18*explode,y+(y-839)*1.43*explode,w,(k-1)*7*explode,1-smooth(703,737,i))
        if i>703:
            place(out,team(i),540,790,920+110*smooth(737,800,i),opacity=smooth(703,737,i))
            place(out,cloud,300+520*sin(i*.034),1410,2400,opacity=smooth(712,779,i))
    return out

def columns(i,directed):
    t=i-1081
    out=crop(city,1080,610,.83-t*.0032,.5,1.12)
    place(out,team(i),560,329+15*sin(t*.11),916)
    speed=49 if directed else 12
    x=int((t*speed)%1490)-206
    for center in (x,x-1490,x+1490):
        for j in range(-79,80):
            v=.58+.38*cos(j/43+.49)+.065*sin(j*.57)
            cv2.line(out,(center+j,0),(center+j,610),(int(172*v),int(101*v),int(63*v)),1)
        for y in (11,36,565,592):
            cv2.rectangle(out,(center-109,y-10),(center+110,y+10),(121,70,45),-1)
    return out

def comparison(i):
    out=skyward(i)
    top,bottom=out[:610].copy(),out[610:1220].copy()
    if i<1010:
        t=min(1,(i-812)/106) if i<923 else (i-923)/87
        t=max(0,t)
        for k,img in enumerate([top,bottom]):
            pos=t if k==0 else (smooth(0,1,t) if i<923 else overshoot(t))
            cx=960-510*pos if i<923 else 232+383*pos
            place(img,team(i),cx,300+22*sin(i*.08),832)
    elif i<1081:
        for k,img in enumerate([top,bottom]):
            amplitude=1.22*exp(-(i-1010)/40)*sin((i-1010)*.31) if k else 0
            group=np.array(rig((i%22)/22,amplitude)) if k else team(i)
            place(img,group,-351,825+25*sin(i*.1),3580)
    else:
        top=columns(i,False)
        bottom=columns(i,True)
        if i>=1185:
            t=smooth(1185,1231,i)
            pan=round(t*1080)
            incoming=skyward(i,610)
            place(incoming,whale,537,263,1010)
            bottom=whip(np.hstack((bottom,incoming))[:,pan:pan+1080],160*sin(pi*t))
    out[:1220]=split(top,bottom,"Without","With")
    return out

def finale(i):
    out=skyward(i)
    t=smooth(1235,1328,i)
    width=1070+215*t+2250*smooth(1330,1373,i)
    wave=sin(i*.101)
    body=np.array(ribbon(Image.fromarray(whale),925,1500,i/43,32))
    place(out,body,540-360*smooth(1320,1371,i),804+55*wave,width,-3+2*wave)
    place(out,cloud,515+200*sin(i*.05),1272,2130)
    if i<1314:
        h=round(585*(1-smooth(1286,1314,i)))
        if h>2:
            out=split(crop(panel(3),1080,585,.5,.5,1.06)[585-h:],out[h:],"Sketch","Final")
    if i>=1342:
        p=smooth(1342,1406,i)
        place(out,team(i),1230-752*p,120-60*sin(p*pi)+654*p,292+1070*p,19*(1-p))
        out=whip(out,85*sin(pi*p))
    if i>=1390:
        t=smooth(1390,1446,i)
        w=round(1180-311*t)
        h=int(w*1.12)
        framed=crop(out,w,h,.5,.27)
        for thickness,color in [(8,(45,23,11)),(11,(238,196,106)),(28,(121,68,30)),(9,(232,177,96))]:
            framed=cv2.copyMakeBorder(framed,thickness,thickness,thickness,thickness,cv2.BORDER_CONSTANT,value=color)
        backdrop=cv2.GaussianBlur(crop(city,270,480,.6,.5),(31,31),10)
        out=cv2.resize((backdrop*.47).astype(np.uint8),(1080,1920))
        place(out,framed,540,853,w+112,-6*t)
    if i>=1450:
        h=round(1920*smooth(1450,1478,i))
        if h: out[-h:]=(35,53,222)
        if i>=1478:
            label(out,"PEAK",540,876,round(108+114*smooth(1478,1493,i)),lime,serif=True)
            label(out,"idk",686,1036,90,lime)
    return out

def render(i):
    if i<158: out=opening(i)
    elif i<812: out=tutorial(i)
    elif i<1235: out=comparison(i)
    else: out=finale(i)
    captions(out,i,cues,1248)
    return out

if __name__=="__main__":
    import subprocess
    first,last=map(int,sys.argv[1:3])
    proc=subprocess.Popen(["ffmpeg","-loglevel","error","-f","rawvideo","-pixel_format","rgb24",
        "-video_size","1080x1920","-framerate","30","-i","-","-an","-c:v","libx264",
        "-threads","3","-crf","16","-preset","veryfast","-pix_fmt","yuv420p",f"{first:04d}.mp4"],stdin=subprocess.PIPE)
    for i in range(first,last):
        pixels=render(i)
        assert pixels.shape==(1920,1080,3)
        proc.stdin.write(pixels.tobytes())
        if i==first or i in [15,60,108,143,211,300,447,541,710,824,951,1050,1122,1280,1320,1425,1504]:
            thumb=cv2.cvtColor(cv2.resize(pixels,(270,480)),cv2.COLOR_RGB2BGR)
            print("FRAME"+str(i),base64.b64encode(cv2.imencode(".jpg",thumb)[1]).decode(),flush=True)
    proc.stdin.close()
    assert proc.wait()==0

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
from workshop.direction import require_visible,track,glow,inset,falloff,streak
from math import sin, cos, pi, exp
cv2.setNumThreads(1)
root=Path(__file__).parent
art=np.array(Image.open(root/"theatre.png").convert("RGBA"))
drawings=np.array(Image.open(root/"illustrations.png").convert("RGBA"))
hand=drawings[451:,320:1210].copy()
# Extend the cut sleeve offscreen along the forearm axis.
hand=np.pad(hand,((0,0),(330,330),(0,0)))
v,u=np.indices((440,1550),dtype=np.float32)
sleeve=cv2.remap(hand,u+.64*v,571-42*np.sin(v*.017)**2,cv2.INTER_LINEAR)
sleeve[:,:,:3]=(sleeve[:,:,:3]*np.exp(-v[:,:,None]/319)).astype(np.uint8)
hand=np.vstack((hand[:571],sleeve))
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
    width=round(2900-1800*wide+2290*close)
    x=535+(1295-(559+736*wide+704*close))*width/2600
    y=819+(700-(526+78*wide-136*close))*width/2600
    place(view,team(i+4),x+27*sin(i*.057),y+64*sin(i*.102)-104*(1-wide),width,1.5*sin(i*.055))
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
    if number in (0,3):
        x=2 if number==0 else 770
        board=canvas((93,166,174),620)
        place(board,drawings[2:443,x:x+764],540,310,1120)
        return board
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
    height=round(620*(smooth(20,33,i)-smooth(104,120,i)))
    if height>5:
        top=crop(panel(0),1080,620,.5+.42*sin(i*.07),.5+.47*cos(i*.08),1.12)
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
    if 250<=i<750:
        cmd="Sketch it as keyframes." if i<334 else "Now write one prompt per object." if i<620 else "Cut these into parts. Place them in 3D."
        cv2.rectangle(out,(39,1322),(1041,1509),(40,39,35),-1)
        label(out,cmd[:max(0,i-(250 if i<334 else 334 if i<620 else 620))],508,1412,38,width=816)
        cv2.circle(out,(968,1412),36,(196,96,74),-1)
        label(out,"↑",968,1412,35)
    if i<250:
        t=smooth(158,164,i)
        prev=fly(157,1)
        place(out,prev[382:1082],540,610,1080-335*t,opacity=1-t)
        if t>.15:
            y=round(513+100*(1-t))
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
        label(out,"Six keyframes",540,73,58,serif=True)
        for n in range(6):
            u=smooth(250+n*4,274+n*4,i)
            if u>0:
                tile=crop(panel(n),302,489,.46,.5)
                card(out,tile,198+342*(n%3),377+513*(n//3)+210*(1-u),max(2,318*u),(-1)**n*4*(1-u))

    elif i<481:
        progress=smooth(334,388,i)
        card(out,panel(0),540,542,round(480+470*progress))
        label(out,"Sketch",140,318,35,box="#121416")
        for n,line in enumerate(["Two white horses and a carriage", "Oil painting, warm light from the left", "One subject only.", "Plain background."]):
            if i>=350+n*14:
                label(out,line,540,889+n*63,38,"#19191b" if n>=2 else "#eee7d5",lime if n>=2 else None)
    elif i<649:
        for k,title in enumerate(["Google Flow","Higgsfield","Magnific"]):
            active=k==min(2,max(0,(i-529)//26))
            label(out,title,205+338*k,156,39,"#111111" if active else "#fafafa",lime if active else "#242427",width=287)
        cv2.rectangle(out,(35,245),(1045,815),(36,115,121),-1)
        place(out,team(5),540,541,955,opacity=smooth(481,497,i))
        label(out,"Nano Banana",168,292,32,box="#121416")
        for k,img in enumerate([whale,cloud,team(13)]):
            if i>506+27*k:
                x=219+k*322
                cv2.rectangle(out,(x-149,865),(x+149,1050),(33,81,90),-1)
                place(out,img,x,947,279,opacity=smooth(506+27*k,524+27*k,i))
    else:
        t=smooth(703,745,i)
        view=skyward(i)
        edge=round(1080*(1-smooth(737,754,i)) + 359*sin(pi*smooth(754,812,i)))
        out[:,edge:]=view[:,edge:]
        if i<704:
            cv2.rectangle(out,(40,235),(1040,806),(36,115,121),-1)
            place(out,team(5),540,522,930)
            edge=round(1080*smooth(673,704,i))
            out[235:807,:edge]=12
            place(out,team(5),540,522,930)
            return out
        cutout=np.asarray(atlas())
        layers=[(cutout[:533],457,705,713),(cutout[540:,425:1140],795,849,394),
                (cutout[542:,:426],386,932,246),(cutout[601:,1140:],849,964,154)]
        explode=sin(pi*t)
        for k,(item,x,y,w) in enumerate(layers):
            place(out,item,x+(x-540)*.18*explode,y+(y-839)*1.43*explode,w,(k-1)*7*explode,1-smooth(733,750,i))
        if i>733:
            place(out,team(i),415+270*smooth(787,811,i),815,745+260*smooth(797,811,i),opacity=smooth(733,750,i))
            place(out,cloud,300+520*sin(i*.034),1410,2400,opacity=smooth(712,779,i))
    return out

def columns(i,directed):
    t=i-1081
    out=crop(city,1080,610,.83-t*.0032,.5,1.12)
    out=cv2.GaussianBlur(out,(11,11),3)
    out=cv2.convertScaleAbs(out,alpha=.77)
    place(out,team(i),583,342+22*sin(t*.11),866)
    speed=49 if directed else 12
    x=int((t*speed)%1490)-206
    for center in (x,x-1490,x+1490):
        for j in range(-79,80):
            v=.58+.38*cos(j/43+.49)+.065*sin(j*.57)
            cv2.line(out,(center+j,0),(center+j,610),(int(135*v),int(47*v),int(42*v)),1)
        for y in (11,36,565,592):
            cv2.rectangle(out,(center-109,y-10),(center+110,y+10),(121,70,45),-1)
    return out

def night(i):
    out=skyward(i)
    out=cv2.transform(out,np.float32([[.39,0,0,5],[0,.35,0,9],[0,0,.51,16]]))
    glow(out,(336,965),570,(184,75,48))
    glow(out,(336,965),265,(105,140,61))
    return out

def ocean(i):
    out=night(i)
    for k in range(3):
        place(out,cloud,540+540*sin(i*(.006+.004*k)+k),1180+345*k,2470)
    falloff(out,1200,1920,.39)
    return out

def comparison(i):
    out=skyward(i)
    glow(out,(238,345),333,(108,69,35))
    falloff(out,1200,1920,.45)
    if i<1010:
        out=cv2.convertScaleAbs(out,alpha=1.038,beta=8)
        glow(out,(232,345),259,(67,50,11))
    top=out[:610].copy()
    bottom=top.copy()
    if i<1010:
        t=(i-812)/111 if i<923 else (i-923)/87
        for k,img in enumerate([top,bottom]):
            pos=t if k==0 else (smooth(0,1,t) if i<923 else overshoot(t))
            cx=810-336*pos if i<923 else 474+245*pos
            # Matched backgrounds isolate the change in easing.
            for offset in (-2100,0,2100):
                place(img,cloud,((i*27)%2100)-490+offset,517,1470,opacity=.82)
            place(img,team(i),cx,320+56*sin(i*.149),897,2.4*sin(i*.084))
    elif i<1081:
        for k,img in enumerate([top,bottom]):
            amplitude=1.22*exp(-(i-1010)/40)*sin((i-1010)*.31) if k else 0
            group=np.array(rig((i%22)/22,amplitude)) if k else team(i)
            require_visible((1895,380),(2600,1400),(-234,807+25*sin(i*.1)),4090,(1080,610),100)
            place(img,group,-234,807+25*sin(i*.1),4090)
        place(out,group,-234,1417+25*sin(i*.1),4090)
    else:
        top=columns(i,False)
        bottom=columns(i,True)
        out[1220:]=cv2.resize(cv2.GaussianBlur(bottom[-90:],(61,31),15),(1080,700))
        falloff(out,1220,1560,.19)
        if i>=1185:
            incoming=ocean(i)
            place(incoming,whale,523,661,1340,-4)
            for img,start,stop,off in [(top,1187,1206,0),(bottom,1194,1213,610),(out[1220:],1194,1213,1220)]:
                t=smooth(start,stop,i)
                pan=round(t*1080)
                tile=incoming[off:off+len(img)]
                img[:]=whip(np.hstack((img,tile))[:,pan:pan+1080],248*sin(pi*t))
    out[:1220]=split(top,bottom,"Without","With")
    return out

def finale(i):
    out=ocean(i) if i<1382 else night(i)
    if 1365<i<1382:
        p=smooth(1365,1382,i)
        out=cv2.addWeighted(out,1-p,night(i),p,0)
    x,y,w=track(i,[(1235,526,871,1190),(1314,547,874,1220),(1335,360,1040,2420),(1357,198,1510,4150),(1385,-570,2900,4700)])
    if i<1385:
        body=np.array(ribbon(Image.fromarray(whale),925,1500,i/43,40))
        place(out,body,x,y+28*sin(i*.101),w,-4+3*sin(i*.09))
    if i<1314:
        h=round(612*(1-smooth(1298,1314,i)))
        if h>2:
            out=split(crop(panel(3),1080,612,.5,.5,1.06)[612-h:],out[h:],"Sketch","Final")
    if i>=1342:
        x,y,w,a=track(i,[(1342,1220,1000,350,0),(1356,710,936,581,7),(1369,552,516,748,-27),(1390,537,864,1030,4),(1411,553,746,1045,0),(1429,-753,714,1280,-12)])
        place(out,team(i),x,y,w,a)
    out=streak(out,(462,930),.115*max(0,1-abs(i-1329)/13))
    if 1361<i<1384:
        out=whip(out,92*sin(pi*(i-1361)/23))
    if i>=1411:
        t=smooth(1411,1434,i)
        w=round(1550-714*t)
        h=int(w*.78)
        framed=ocean(1200+i//4)
        place(framed,whale,548,834,920,-4)
        framed=cv2.resize(framed[467:1309],(w,h))
        for thickness,color in [(8,(45,23,11)),(8,(212,174,101)),(29,(106,64,40)),(7,(174,123,64)),(7,(61,35,23))]:
            framed=cv2.copyMakeBorder(framed,thickness,thickness,thickness,thickness,cv2.BORDER_CONSTANT,value=color)
        for side in (22,framed.shape[0]-23):
            for dot in range(24,framed.shape[1]-20,20):
                cv2.circle(framed,(dot,side),5,(164,115,70),-1,cv2.LINE_AA)
                cv2.circle(framed,(dot-1,side-2),2,(235,191,123),-1,cv2.LINE_AA)
        backdrop=cv2.GaussianBlur(crop(city,270,480,.6,.5),(51,51),17)
        room=cv2.resize((backdrop*.39).astype(np.uint8),(1080,1920))
        inset(room,framed,hand,540,876,w+118,3*(1-t),(.015,.705),.86*1550/890)
        place(room,team(i),x,y,w*1.1,a)
        out=cv2.addWeighted(out,1-t,room,t,0)
    if i>=1460:
        h=round(1920*smooth(1460,1477,i))
        if h: out[-h:]=(35,53,222)
        if i>=1477:
            r=round(324*smooth(1476,1491,i))
            cv2.circle(out,(540,947),r,(83,91,232),2,cv2.LINE_AA)
            for k,ch in enumerate("PEAK"):
                p=smooth(1475+k,1487+k,i)
                if p: label(out,ch,307+143*k,942-23*k+int(100*(1-p)),round(171*p)+2,lime)
            label(out,"idk",690,1034,89,lime)
    return out

def render(i):
    if i<158: out=opening(i)
    elif i<812: out=tutorial(i)
    elif i<1235: out=comparison(i)
    else: out=finale(i)
    if i<1314: captions(out,i,cues,1248)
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
        if i==first or i in [15,60,108,143,211,300,447,541,710,824,951,1050,1122,1280,1320,1356,1370,1390,1425,1448,1504]:
            thumb=cv2.cvtColor(cv2.resize(pixels,(270,480)),cv2.COLOR_RGB2BGR)
            print("FRAME"+str(i),base64.b64encode(cv2.imencode(".jpg",thumb)[1]).decode(),flush=True)
    proc.stdin.close()
    assert proc.wait()==0

from stage import *
from source import board,marks,vid,measure
import subprocess as sp
from pathlib import Path
from math import sin,cos,pi
root=Path(__file__).parent
art=np.array(Image.open(root/'art.png').convert('RGBA'))
boot,machine,man,hand=art[:448,200:600],art[:448,782:1450],art[448:,224:524],art[478:,681:]
bg=np.array(Image.open(root/'bg.png').convert('RGBA'))
wood,green,room,stock=bg[5:760,4:508],bg[6:760,518:-4],bg[775:-3,:506],bg[772:-4,516:-4]
red='#962619'
def paper(w,h):
    s=scale(stock,w,h)
    s[:,:,:3]=c.addWeighted(s[:,:,:3],.69,np.full_like(s[:,:,:3],[255,249,214]),.31,0)
    return s
def label(s,size,color='#24170d'):
    q=typeface(s,size,color,True)
    h,w=q.shape[:2]
    p=paper(w+58,h+46)
    put(p,q,p.shape[1]/2,p.shape[0]/2)
    return p
def base(x,z,y=0,b=0):
    a=scale(x,1300*z,1970*z)
    t=int((len(a)-1920)/2+y)
    l=(a.shape[1]-1080)//2
    return blur(a[t:t+1920,l:l+1080,:3].copy(),b)

def handwriting(page,t):
    # Digit paths in pen order. Lift between strokes without drawing connecting lines.
    strokes=[[(0,42),(51,0),(51,152)],[(10,152),(98,152)],
        [(141+48*sin(a),76-76*cos(a/2)) for a in np.linspace(0,4*pi,76)],
        [(307,0),(223,0),(215,68),(243,56),(278,56),(304,76),(306,118),(288,147),(251,154),(216,143)],
        [(350,42),(400,0),(400,152)],[(359,152),(445,152)]]
    strokes[2]=[(153+47*sin(a),76-76*cos(a/2)) for a in np.linspace(0,4*pi,76)]
    paths=[np.array(s,dtype='f')+[183,145] for s in strokes]
    edges=[]
    last=paths[0][0]
    for path in paths:
        edges.append((last,path[0],False))
        edges.extend((a,b,True) for a,b in zip(path,path[1:]))
        last=path[-1]
    dist=[np.linalg.norm(a-b)*(1 if down else .37) for a,b,down in edges]
    length=t*sum(dist)
    for (a,b,down),d in zip(edges,dist):
        tip=a+(b-a)*min(1,length/max(d,.001))
        if down:c.line(page,tuple(a.astype(int)),tuple(tip.astype(int)),(40,24,16,255),9,c.LINE_AA)
        length-=d
        if length<=0:break
    return tip

def frame(f):
    if f<76:
        whip=ease(f,34,52)
        out=base(wood,1.08+f*.001,115*whip)
        p=boot.copy()
        zipy=268-248*ease(f,15,34)
        for y in range(24,266,8):
            x=95+y*.06
            gap=max(0,(zipy-y)*.115)
            for k in (-1,1):
                u=int(x+k*(gap+3))
                c.rectangle(p,(u-4,y),(u+4,y+6),(67,36,16,255),-1)
                c.rectangle(p,(u-3,y),(u+3,y+3),(232,184,100,255),-1)
        a=int(95+zipy*.06)
        c.rectangle(p,(a-10,int(zipy)-4),(a+10,int(zipy)+17),(197,144,68,255),-1)
        c.ellipse(p,(a-5,int(zipy)+24),(6,14),22,0,360,(255,201,105,255),4)
        land=pop(f+1,0)
        put(out,p,490+40*land+420*whip,590-610*(1-land)-1290*whip,900+f*2,-19*(1-land)-20*whip,24)
        yy=1360-480*whip
        sheet=paper(815,382)
        put(sheet,typeface('U.S. PATENT     /     FILED',35),408,62)
        c.line(sheet,(62,99),(752,99),(78,48,25,255),2)
        px,py=handwriting(sheet,ramp(f,24,65))
        put(out,sheet,540,yy,shade=16)
        if f>=15:
            put(out,hand,540-407+px+491+760*(1-ease(f,15,24)+ease(f,65,75)),yy-191+py-4,1010,shade=14)
    elif f<143:
        out=base(green,1.02+(f-76)*.002)
        center=625-85*ease(f,76,121)+229*ease(f,123,140)
        w=int(443+(f-76)*.78)
        p=paper(w,708)
        for k in range(12):c.line(p,(40,95+k*46),(w-40,95+k*46),(168,127,84,255),2)
        fold=ease(f,123,136)
        put(out,p,center-w/2,946,shade=19)
        if fold<.5:put(out,p,center+w/2,946,shade=19)
        if f<125:
            put(out,typeface('Only',121),center-w/2,869)
            if f>=88:put(out,typeface('on',90),center-w/2,1012,142*pop(f+1,88))
            if f>=93:put(out,typeface('paper.',104,red,True),center+w/2,950,383*pop(f+1,93))
            if 80<=f<96:put(out,leaf(p,((f-80)%8)/8),center,946,2*w)
        else:
            cover=scale(wood,w,708)
            c.rectangle(cover,(16,16),(w-18,690),(198,148,75,255),5)
            put(cover,typeface('1851',115,'#f3d28c'),w/2,345)
            put(out,leaf(cover[:,::-1],fold),center,946,2*w) if fold<1 else put(out,cover,center-w/2,946)
    elif f<245:
        push=ease(f,144,204)-.67*ease(f,208,240)
        rack=10*(1-ease(f,143,155))+5*ease(f,207,221)
        out=base(room,1+.075*push,0,3+rack)
        put(out,man,562-54*push,891+93*push,811+254*push,shade=18,focus=rack)
        y=1345+221*push
        put(out,scale(wood,1380,650),520,y+324,focus=rack)
        put(out,machine,588-142*push,y-128,540+185*push,shade=20,focus=rack)
        for i,(word,cue) in enumerate([('Elias',149),('Howe',158)]):
            if cue<=f<217:put(out,label(word,76),382+i*282-44*push,858+i*14+82*push,269*pop(f+1,cue)*(1-ease(f,206,216)),4-7*i,11)
        if 171<=f<208:
            stamp=label('PATENTED',76,red)
            put(out,stamp,526,1085,540*pop(f+1,171)*(1-ease(f,198,208)),-6,11)
        if f>=213:
            put(out,label('never built',112,red),540,1000-110*ease(f,209,236),930*pop(f+1,213),-6+10*ease(f,209,239),21)
    else:
        t=f-245
        out=base(wood,1.06+t*.002)
        page=paper(840,1150)
        put(page,typeface('THE CLASP LOCKER',56),420,152)
        put(page,typeface('1893',210,red,True),420,358)
        for j in range(10):
            y=559+j*46
            for k in [-1,1]:
                x=420+k*int(55+116*ease(j,5,10))
                c.ellipse(page,(x,y),(63,19),k*14,0,360,(66,44,22,255),5)
                c.line(page,(x,y),(x+k*136,y),(66,44,22,255),4)
        put(out,page,532+510*(1-ease(t,-5,10)),960,865+t*2,6-.15*t,20)
        if t>=18:put(out,label('W. L. Judson',82),486,1358,716*pop(t+1,18),-7,14)
        out=blur(out,9*ease(t,45,55))
    speed=max(0,1-min(abs(f-k) for k in [75,143,245])/5)
    if speed:out=c.blur(out,(1,int(speed*68)+1))
    return out

if __name__=='__main__':
    pics=[]
    enc=sp.Popen('ffmpeg -loglevel error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -i stereo.wav -af loudnorm=I=-14.28:TP=-1.5:LRA=7 -ar 48000 -c:a aac -b:a 192k -c:v libx264 -preset veryfast -crf 16 -pix_fmt yuv420p -movflags +faststart proof.mp4'.split(),stdin=sp.PIPE)
    for i in range(300):
        x=frame(i)
        if i in marks:pics.append(c.resize(x,(180,320))[:,:,::-1])
        enc.stdin.write(x.tobytes())
    enc.stdin.close()
    assert enc.wait()==0
    board('PROOF',pics)
    measure('proof.mp4')
    sp.run(['ffmpeg','-loglevel','error','-y','-t','10','-i',vid,'-i','proof.mp4','-filter_complex','[0:v]fps=30,scale=540:960,setsar=1[a];[1:v]scale=540:960,setsar=1[b];[a][b]hstack=shortest=1[v]','-map','[v]','-map','1:a','-c:a','copy','-c:v','libx264','-preset','veryfast','-crf','17','compare.mp4'],check=True)

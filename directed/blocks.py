"""Generic ordered layers. All stage positions and sizes use normalized coordinates."""
from editorial.stage import *
from PIL import ImageColor
from pathlib import Path
from math import sin,cos,pi
def rgba(value):
    return (*ImageColor.getrgb(value),255)
@lru_cache(24)
def load(path,crop):
    a=np.array(Image.open(path).convert('RGBA'))
    x,y,w,h=crop or (0,0,a.shape[1],a.shape[0])
    return a[y:y+h,x:x+w].copy()
def asset(bank,key):
    if key.startswith('#'):return np.full((128,128,4),rgba(key),np.uint8)
    path,*crop=bank[key]
    return load(path,tuple(crop))
def turn(x,t):
    # Backside faces the reader after crossing the hinge.
    return leaf(x if t<.5 else x[:,::-1],t)
@lru_cache(100)
def text(s,font,ink,paper):
    f=ImageFont.truetype(font+'.ttf',105)
    l,t,r,b=f.getbbox(s)
    img=Image.new('RGBA',(r-l+74,b-t+60))
    draw=ImageDraw.Draw(img)
    draw.text((37-l,30-t),s,font=f,fill=ink)
    if paper:
        w,h=img.size
        p=Image.new('RGBA',(w,h),paper)
        p.alpha_composite(img)
        return np.array(p)
    return np.array(img)
def stroke(points,weight,color,t):
    p=np.array(points,float)*1000
    d=np.linalg.norm(np.diff(p,axis=0),axis=1)
    a=np.zeros((1000,1000,4),np.uint8)
    left=t*d.sum()
    for start,end,length in zip(p,p[1:],d):
        q=start+(end-start)*min(1,left/max(.01,length))
        c.line(a,tuple(start.astype(int)),tuple(q.astype(int)),rgba(color),weight,c.LINE_AA)
        left-=length
        if left<=0:break
    return a
def rig(a,angle,pivot):
    h,w=a.shape[:2]
    m=c.getRotationMatrix2D((w*pivot[0],h*pivot[1]),angle,1)
    m[:,2]+=[w*.5,h*.5]
    return c.warpAffine(a,m,(w*2,h*2))
def surface(x,w,h):
    return scale(x,w,h)[:,:,:3].copy()
def render(row,f,style,bank,size):
    W,H=size; n=row['length']; unit=min(W,H)
    cam=row.get('camera','push')
    u=ease(f,0,n*(1-style['hold']))
    z=style['zoom']*({'push':u,'pull':1-u,'macro':2.3*u}.get(cam,0))
    dx=(u-.5)*.13 if cam=='truck' else 0
    b=asset(bank,row['back'])
    w,h=round(W*(1.18+z)),round(H*(1.1+z))
    x=int((w-W)*.5-W*dx);y=(h-H)//2
    out=surface(b,w,h)[y:y+H,x:x+W].copy()
    if row.get('soft'):out=blur(out,row['soft'])
    for layer in row['layers']:
        k=f-layer['cue']
        if k<0 or f>=layer.get('until',n):continue
        action=layer.get('action','hold')
        t=ease(k,0,max(1,layer.get('span',n-layer['cue'])-1))
        a,b,width=layer['at']
        tx,ty,tw=layer.get('to',layer['at'])
        depth=layer.get('depth',0 if 'text' in layer else 1)
        zoom=1+z*depth
        px=W*(.5+(a+(tx-a)*t-.5)*zoom+dx*depth)
        py=H*(.5+(b+(ty-b)*t-.5)*zoom)
        w=unit*zoom*(width+(tw-width)*t)
        angle=layer.get('angle',0)+layer.get('spin',0)*t
        if 'text' in layer:
            ink=layer.get('ink',style.get('ink','#21170f'))
            if ink=='accent':ink=style['accent']
            tile=text(layer['text'],layer.get('font',style['font']),ink,layer.get('paper',style.get('paper')))
            if 'texture' in layer:
                tile=tile.copy()
                tex=surface(asset(bank,layer['texture']),tile.shape[1],tile.shape[0])
                tile[:,:,:3]=c.addWeighted(tile[:,:,:3],.83,tex,.17,0)
        elif 'path' in layer:
            tile=stroke(layer['path'],layer.get('weight',16),layer.get('color','#c08f41'),t if action=='trace' else 1)
        else:tile=asset(bank,layer['asset'])
        if action=='slide':px+=unit*layer.get('offset',1)*(1-ease(k,0,12))
        elif action=='pop':w*=pop(k+1,0)
        elif action=='write':
            tile=tile.copy()
            tile[:,int(tile.shape[1]*ease(k+1,0,min(22,layer.get('span',22)))):,3]=0
        elif action=='turn':
            tile=turn(tile,t);w*=2
        elif action=='hinge':
            tile=rig(tile,angle,layer['pivot']);w*=2;angle=0
        elif action=='zip':
            tile=tile.copy()
            h,ww=tile.shape[:2]
            for j in range(0,h,12):
                offset=int(max(0,j-h*t)*.21)
                for sign in (-1,1):
                    mid=ww//2+sign*(offset+6)
                    c.rectangle(tile,(mid-6,j),(mid+6,j+8),(217,177,99,255),-1)
            c.circle(tile,(ww//2,int(h*t)),16,(103,68,33,255),-1)
        elif action not in ['hold','trace']:raise ValueError(action)
        put(out,tile,px,py,w,angle,int(layer.get('shadow',0)),layer.get('focus',0)*(1-t))
    transition=row.get('transition',style['transition'])
    r=1-ramp(f,0,7)
    if transition=='blur' and r:out=blur(out,r*14)
    elif transition=='whip' and r:out=c.blur(out,(int(r*101)+1,1))
    elif transition=='iris' and r:
        yy,xx=np.ogrid[:H,:W]
        out[(yy-H/2)**2+(xx-W/2)**2>((1-r)*math.hypot(H,W)*.6)**2]=0
    if style['grain']:
        noise=np.random.default_rng(f).normal(0,style['grain'],(H//3,W//3)).astype('f')
        g=c.resize(noise,(W,H))
        out=c.add(out,c.merge([g,g,g]),dtype=c.CV_8U)
    return out

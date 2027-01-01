"""Local landmark recovery. Evidence for inspection only. Never silently promote retries."""
import json,sys,base64
import av,numpy as np,cv2,mediapipe as mp
from pathlib import Path
from run import resolve,crop,sheet
import run
from maps import compare_asset

def recover(im,boxes,model):
    h,w=im.shape[:2]
    found=[]
    for box in boxes:
        area=crop(im,box)
        origin=np.rint([w*box[0],h*box[1]])
        for flip in (False,True):
            rgb=cv2.cvtColor(area,cv2.COLOR_BGR2RGB)
            if flip: rgb=cv2.flip(rgb,1)
            result=model.process(rgb)
            for hand in result.multi_hand_landmarks or []:
                pts=np.array([[(1-p.x if flip else p.x)*area.shape[1],p.y*area.shape[0]] for p in hand.landmark])+origin
                if np.any(pts<0) or np.any(pts>=[w,h]): continue
                if np.linalg.norm(pts[9]-pts[0])<w*.05: continue
                if any(np.linalg.norm(pts[9]-existing[9])<.12*w for existing in found): continue
                found.append(pts)
    return found

def track(frames,seed):
    # Use validated visible points only until the first occlusion or cycle failure.
    k=seed['frame']
    starts=np.array(seed['points'],np.float32)*np.float32(frames[k].shape[1::-1])
    output={k:starts.tolist()}
    for direction in (-1,1):
        i=k
        pts=starts.copy()
        while i+direction in frames:
            a,b=[cv2.cvtColor(frames[j],cv2.COLOR_BGR2GRAY) for j in (i,i+direction)]
            q,ok,_=cv2.calcOpticalFlowPyrLK(a,b,pts,None)
            r,back,_=cv2.calcOpticalFlowPyrLK(b,a,q,None)
            if not (ok*back).all() or np.max(np.linalg.norm(r-pts,axis=1))>1.25: break
            if np.max(np.linalg.norm(q-pts,axis=1))>.15*a.shape[1] or np.any(q<0) or np.any(q>=a.shape[::-1]): break
            i+=direction
            output[i]=q.tolist()
            pts=q
    return output

def inspect(spec,model):
    a,b=spec['span']
    data={}
    with av.open(str(resolve(spec['video']))) as src:
        for i,frame in enumerate(src.decode(video=0)):
            if i>=b: break
            if i>=a: data[i]=frame.to_ndarray(format='bgr24')
    assert len(data)==b-a
    tracks=track(data,spec['seed']) if 'seed' in spec else {}
    records={}
    for i,img in data.items():
        hands=recover(img,spec['boxes'],model)
        if hands: records[i]=[p.tolist() for p in hands]
    marks=sorted(records or tracks or data)
    chosen=[marks[round((len(marks)-1)*j/3)] for j in range(4)]
    tiles=[]
    for i in chosen:
        img=data[i].copy()
        for points in records.get(i,[]):
            for u,v in mp.solutions.hands.HAND_CONNECTIONS:
                cv2.line(img,tuple(np.int32(points[u])),tuple(np.int32(points[v])),(0,255,40),4)
        for p in tracks.get(i,[]): cv2.circle(img,tuple(np.int32(p)),9,(255,100,0),3)
        tiles.append(('Frame '+str(i),img))
    name=spec['id']
    assert name.isidentifier()
    sheet('retry-'+name,tiles)
    Path('results',name+'.json').write_text(json.dumps(dict(hand_candidates=records,seed_tracks=tracks)))
    print('RECOVER',name,len(records),len(tracks))

def check_art(spec):
    a=spec['art']
    with av.open(str(resolve(spec['video']))) as src:
        for i,frame in enumerate(src.decode(video=0)):
            if i==a['frame']: break
    assert i==a['frame']
    ref=crop(frame.to_ndarray(format='bgr24'),a['ref'])
    asset=crop(cv2.imread(str(resolve(a['file'])),cv2.IMREAD_UNCHANGED),a['crop']).copy()
    n,labels,stats,_=cv2.connectedComponentsWithStats(np.uint8(asset[:,:,3]>127))
    if n<2: raise ValueError('Blank')
    keep=np.argmax(stats[1:,4])+1
    # Only for the comparison, ignore neighbouring objects on the sheet.
    asset[labels!=keep,3]=0
    if a.get('mirror'): asset=cv2.flip(asset,1)
    result,obj=compare_asset(ref,asset)
    alpha=obj[:,:,3:]/255
    print('RECHECK',spec['id'],n-1,json.dumps(result))
    return [(spec['id']+' crop',ref),('Isolated',np.uint8(obj[:,:,:3]*alpha+128*(1-alpha)))]

if __name__=='__main__':
    run.preview='--preview' in sys.argv
    Path('results').mkdir(exist_ok=True)
    config=json.loads(resolve(sys.argv[1]).read_text())
    with mp.solutions.hands.Hands(static_image_mode=True,max_num_hands=3,min_detection_confidence=.25) as model:
        for s in config.get('hands',[]): inspect(s,model)
    tiles=[]
    for s in config.get('compare',[]): tiles.extend(check_art(s))
    if tiles:
        while len(tiles)%4: tiles.append((' ',np.zeros((20,20,3),np.uint8)))
        sheet('alignment',tiles)

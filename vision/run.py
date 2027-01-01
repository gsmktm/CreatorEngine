import sys, json, re, base64
from pathlib import Path
import cv2, av, numpy as np
from maps import Maps,light,camera,planes,quality,overlap,propagate,compare_asset
from skeleton import Skeleton

def resolve(path):
    root=Path('channel').resolve()
    file=(root/path).resolve(strict=True)
    if not file.is_relative_to(root): raise ValueError("Outside channel")
    return file

def crop(im,box):
    x,y,r,b=box
    if not 0<=x<r<=1 or not 0<=y<b<=1: raise ValueError(box)
    h,w=im.shape[:2]
    return im[round(y*h):round(b*h),round(x*w):round(r*w)]

def sheet(name,items):
    tiles=[]
    for label,img in items:
        h,w=img.shape[:2]
        s=min(182/w,292/h)
        patch=cv2.resize(img,(round(w*s),round(h*s)))
        t=np.full((320,188,3),24,np.uint8)
        a=(188-patch.shape[1])//2
        t[:len(patch),a:a+patch.shape[1]]=patch
        cv2.putText(t,label,(4,310),0,.43,(243,241,235),1,cv2.LINE_AA)
        tiles.append(t)
    panel=np.vstack([np.hstack(tiles[k:k+4]) for k in range(0,len(tiles),4)])
    cv2.imwrite('results/'+name+'.jpg',panel)
    if preview: print('BOARD',name,base64.b64encode(cv2.imencode('.jpg',panel)[1]).decode())

def analyse(source):
    name=source['id']
    if not re.fullmatch('[a-zA-Z0-9_-]+',name): raise ValueError(name)
    dest=Path('results')/name
    dest.mkdir(parents=True)
    windows=source['windows']
    targets={}
    cuts=set(source.get("cuts",[]))
    marks={segment[2] for segment in windows}
    if 'full_length' in source:
        if not marks or min(marks)<0 or max(marks)>=source['full_length']: raise ValueError('Invalid review mark')
        windows=[[0,source['full_length'],min(marks)]]
    for a,b,mark in windows:
        if not 0<=a<=mark<b: raise ValueError('Bad window')
        for i in range(a,b):
            if i in targets: raise ValueError('Overlapping windows')
            targets[i]=(a,mark)
    rows=[]
    tiles=[]
    prev=None
    comparison=None
    with av.open(str(resolve(source['video']))) as media:
        for i,frame in enumerate(media.decode(video=0)):
            if i>max(targets): break
            if i not in targets: continue
            start,mark=targets[i]
            s=480/max(frame.width,frame.height)
            img=frame.reformat(width=round(s*frame.width),height=round(s*frame.height),format='bgr24').to_ndarray()
            g=cv2.cvtColor(img,cv2.COLOR_BGR2GRAY)
            first=i==start or i in cuts
            change=None if first else float(cv2.absdiff(g,prev).mean())
            reset=first or change>36
            path=None if reset else camera(prev,g,mask)
            warped=None if reset else propagate(prev,g,mask)
            refresh=reset or (i-start)%5==0 or i in marks
            mask=maps.predict(img) if refresh else warped
            iou=overlap(warped>.5,mask>.5) if refresh and not reset else None
            if reset or (i-start)%12==0 or i in marks:
                depth=maps.predict(img,True)
                cv2.imwrite(str(dest/f'depth-{i}.png'),np.uint8(depth*255))
                depth_frame=i
            coef,field=light(img)
            # If the channel marks visible people, ignore prop-only frames.
            allowed=source.get("performers")
            active=None if allowed is None else {kind for a,b,kind in allowed if a<=i<b}
            pose=rig.inspect(img) if active is None or active else []
            if active is not None: pose=[p for p in pose if p['kind'] in active]
            row=dict(frame=i,time=frame.time,mask_source='model' if refresh else 'flow',area=float((mask>.5).mean()),
                     agreement=iou,camera=path,depth_frame=depth_frame,light_bgr=coef,quality=quality(img),delta=change,poses=pose)
            flags=[]
            if row['area']<.01 or row['area']>.9: flags.append('mask coverage')
            if iou is not None and iou<.55: flags.append('mask drift')
            if not reset and not path: flags.append('camera uncertain')
            if change==0: flags.append('repeated frame')
            if row['quality']['clipped']>.2: flags.append('check exposure')
            row['review']=flags
            rows.append(row)
            cv2.imwrite(str(dest/f'mask-{i}.png'),np.uint8(mask*255))
            if i in marks:
                bg,parallax=planes(img,mask,depth,8)
                cv2.imwrite(str(dest/f'fill-{i}.png'),bg)
                cv2.imwrite(str(dest/f'light-{i}.png'),field)
                overlay=img.copy()
                cv2.drawContours(overlay,cv2.findContours(np.uint8(mask>.5),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)[0],-1,(55,231,249),2)
                for subject in pose:
                    for chain in subject['chains']:
                        cv2.polylines(overlay,[np.int32([subject['points'][j][:2] for j in chain['ids']])],False,(109,255,76),2)
                tiles.extend([(str(i)+' original',img),('Mask / joints',overlay),('Relative depth',cv2.applyColorMap(np.uint8(depth*255),cv2.COLORMAP_MAGMA)),('8px parallax',parallax)])
                if source.get('art',{}).get('frame')==i:
                    spec=source['art']
                    art=cv2.imread(str(resolve(spec['file'])),cv2.IMREAD_UNCHANGED)
                    asset=crop(art,spec.get('crop',[0,0,1,1]))
                    if spec.get("isolate"):
                        n,labels,stats,_=cv2.connectedComponentsWithStats(np.uint8(asset[:,:,3]>127))
                        if n<2: raise ValueError("Empty component")
                        keep=1+np.argmax(stats[1:,4])
                        asset=asset.copy()
                        asset[:,:,3]*=cv2.dilate(np.uint8(labels==keep),np.ones((5,5),np.uint8))
                    if spec.get('mirror'): asset=cv2.flip(asset,1)
                    ref=crop(img,spec['ref'])
                    comparison,obj=compare_asset(ref,asset)
                    alpha=obj[:,:,3:]/255
                    tiles.extend([('Target region',ref),('On dark',np.uint8(obj[:,:,:3]*alpha+24*(1-alpha))),('On light',np.uint8(obj[:,:,:3]*alpha+237*(1-alpha))),('Light proxy',field)])
            prev=g
    assert len(rows)==len(targets) and (not source.get('art') or comparison)
    (dest/'frames.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in rows))
    sheet(name,tiles)
    summary=dict(source=name,frames=len(rows),camera=sum(r['camera'] is not None for r in rows),
        body=sum(any(o['kind']=='body' and o['chains'] for o in r['poses']) for r in rows),
        hands=sum(any(o['kind']=='hand' and o['chains'] for o in r['poses']) for r in rows),
        masks=sum(r['mask_source']=='model' for r in rows),depth=len(set(r['depth_frame'] for r in rows)),
        reviewed_flags={k:sum(k in r['review'] for r in rows) for k in sorted({v for r in rows for v in r['review']})},
        artwork=comparison)
    print("RESULT",json.dumps(summary),flush=True)
    return summary

if __name__=='__main__':
    cv2.setNumThreads(1)
    preview='--preview' in sys.argv
    config=json.loads(resolve(sys.argv[1]).read_text())
    maps=Maps()
    rig=Skeleton()
    only=sys.argv[2]
    results=[analyse(s) for s in config["sources"] if only=="all" or s["id"]==only]
    assert results
    Path('results/summary.json').write_text(json.dumps(results,indent=2))

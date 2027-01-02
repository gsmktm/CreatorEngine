"""Aggregate evidence only. Do not serialize reference shots or absolute cue times."""
import cv2 as cv,numpy as np,subprocess as sp,re,json
def extract(path,review):
    cap=cv.VideoCapture(str(path))
    fps=cap.get(5)
    prev=None
    deltas=[]; colors=[]; shifts=[]; texture=[]; glyph=[]; smear=[]
    while True:
        ok,x=cap.read()
        if not ok:break
        x=cv.resize(x,(180,320),interpolation=cv.INTER_AREA)
        gray=cv.cvtColor(x,cv.COLOR_BGR2GRAY)
        if prev is not None:
            d=cv.absdiff(gray,prev).mean()
            deltas.append(d)
            if d>1:
                shift,r=cv.phaseCorrelate(prev.astype('f'),gray.astype('f'))
                if r>.24:shifts.append(np.hypot(*shift))
        prev=gray
        sharp=cv.Laplacian(gray,cv.CV_32F).var()
        smear.append(float(sharp))
        if len(deltas)%6==0:
            texture.append(float(cv.absdiff(gray,cv.GaussianBlur(gray,(7,7),2)).mean()))
            hsv=cv.cvtColor(x,cv.COLOR_BGR2HSV)
            a=x[(hsv[:,:,1]>145)&(hsv[:,:,2]>96)]
            if len(a):colors.append(a[::7])
            bw=cv.adaptiveThreshold(gray,255,0,1,15,9)
            stats=cv.connectedComponentsWithStats(bw)[2][1:]
            glyph.extend(int(h) for u,v,w,h,n in stats if 5<h<31 and .3<w/h<1 and .22<n/(h*w)<.76)
    a=np.asarray(deltas)
    cuts=[]
    for i in np.where(a>max(19,np.percentile(a,95)))[0]:
        if i>6 and (not cuts or i-cuts[-1]>fps*.47):cuts.append(i)
    gaps=np.diff([0,*cuts,len(a)])/fps
    log=sp.run(['ffmpeg','-i',str(path),'-af','loudnorm=print_format=json','-f','null','-'],capture_output=True,text=True).stderr
    lu=re.search(r'"input_i"\s*:\s*"(-?[\d.]+)"',log)
    rgb=np.median(np.vstack(colors),axis=0).astype(int)[::-1] if colors else [128]*3
    metrics=dict(frames=len(a)+1,median_interval_s=round(float(np.median(gaps)),3),
        cut_interval_quartiles=np.percentile(gaps,[25,75]).round(3).tolist(),
        accent_candidate='#%02x%02x%02x'%tuple(rgb),detail=float(np.mean(texture)),
        glyph_candidate_fraction=float(np.median(glyph or [0]))/320,
        translation_fraction=float(np.median(shifts or [0]))/180,
        hold_fraction=float((a<.25).mean()),low_focus_fraction=float((np.array(smear)<np.median(smear)*.24).mean()),
        abrupt_changes=len(cuts),lufs=float(lu[1]) if lu else None)
    rules=dict(accent=metrics['accent_candidate'],lufs=max(-21,min(-13,metrics['lufs'] or -16)),
        zoom=min(.18,max(.035,metrics['translation_fraction']*10)),font='DejaVuSerif',
        transition='blur' if metrics['low_focus_fraction']>.08 else 'cut',
        hold=min(.55,metrics['hold_fraction']),grain=min(4,metrics['detail']*.5))
    return dict(measured=metrics,review=review,rules={**rules,**review})

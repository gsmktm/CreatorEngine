"""Compare encoded files, never compare the renderer against itself."""
import cv2 as c, csv, subprocess as sp, json, numpy as np
from source import board,vid,marks
def check(paths):
    cols=[]
    for key,path in zip(('source','render'),paths):
        cap=c.VideoCapture(path)
        assert abs(cap.get(5)-30)<.001
        frames=[]
        stills=[]
        for i in range(300):
            ok,x=cap.read()
            assert ok
            if key=='render':assert x.shape==(1920,1080,3)
            if i in marks:stills.append(c.resize(x,(180,320),interpolation=c.INTER_AREA))
            frames.append(c.cvtColor(c.resize(x,(144,256),interpolation=c.INTER_AREA),c.COLOR_BGR2GRAY))
        if key=='render':
            assert not cap.read()[0]
            board('ENCODED',stills)
        cap.release()
        delta=np.r_[0,np.abs(np.diff(np.array(frames,dtype='f'),axis=0)).mean(axis=(1,2))]
        cols.extend([np.array(frames).mean(axis=(1,2)),delta])
        log=sp.run(['ffmpeg','-t','10','-i',path,'-af','loudnorm=I=-14:TP=-1.5:LRA=7:print_format=json','-f','null','-'],capture_output=True,text=True,check=True).stderr
        stats=json.JSONDecoder().raw_decode(log[log.rindex('{'):])[0]
        print('SCORE',key,'integrated',stats['input_i'],'true_peak',stats['input_tp'],'mean luma change',np.round(delta.mean(),2),'strongest local changes',[int(np.argmax(delta[k-5:k+6]))+k-5 for k in (76,143,245)],'near still',int((delta[1:]<.25).sum()))
        if key=='render':
            assert abs(float(stats['input_i'])+14.28)<1 and float(stats['input_tp'])<0
    with open('frames.csv','w') as out:
        writer=csv.writer(out)
        writer.writerow(['frame','reference_luma','reference_delta','output_luma','output_delta'])
        writer.writerows(zip(range(300),*cols))
if __name__=='__main__':check([vid,'proof.mp4'])

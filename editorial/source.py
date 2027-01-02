import cv2,numpy as np,base64,subprocess as sp,re
vid='references/fastener.mp4'
def measure(path):
    log=sp.run(['ffmpeg','-t','10','-i',path,'-af','loudnorm=I=-14:TP=-1.5:LRA=7:print_format=json','-f','null','-'],capture_output=True,text=True,check=True).stderr
    print('METER',path,log[log.rindex('{'):].replace('\n',' '))
def board(key,frames):
    s=np.vstack([np.hstack(frames[i:i+4]) for i in range(0,len(frames),4)])
    print(key,base64.b64encode(cv2.imencode('.jpg',s)[1]).decode())
marks=[0,15,33,46,62,75,81,96,114,133,143,158,176,197,217,239,245,261,279,299]
if __name__=='__main__':
    cap=cv2.VideoCapture(vid)
    print('CLOCK',cap.get(5),cap.get(7))
    pics=[]
    for i in range(300):
        ok,x=cap.read()
        if i in marks:
            p=cv2.resize(x,(180,320))
            cv2.putText(p,str(i),(4,312),0,.46,(255,255,255),1,cv2.LINE_AA)
            pics.append(p)
    board('SOURCE',pics)
    measure(vid)

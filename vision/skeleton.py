"""2-D projected landmarks, confidence gating and fixed-length retargeting."""
import cv2, numpy as np
import mediapipe as mp

if __package__:
    from .ik import solve
else:
    from ik import solve

def transfer(pts,indices,ratios=(1,1)):
    triple=np.array([pts[i][:2] for i in indices])
    lengths=np.linalg.norm(np.diff(triple,axis=0),axis=1)*ratios
    if min(lengths)<1: return None
    out=solve(triple[0],triple[2],triple[1],lengths)
    assert np.allclose(np.linalg.norm(np.diff(out,axis=0),axis=1),lengths)
    return out

class Skeleton:
    def __init__(self):
        v=mp.tasks.vision
        base=mp.tasks.BaseOptions
        self.body=v.PoseLandmarker.create_from_options(v.PoseLandmarkerOptions(
            base_options=base(model_asset_path="models/pose.task"),num_poses=2,min_pose_detection_confidence=.4))
        self.hand=v.HandLandmarker.create_from_options(v.HandLandmarkerOptions(
            base_options=base(model_asset_path="models/hand.task"),num_hands=4,min_hand_detection_confidence=.4))
    def inspect(self,image):
        h,w=image.shape[:2]
        data=mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(image,cv2.COLOR_BGR2RGB))
        records=[]
        for kind,sets,chains in [
            ("body",self.body.detect(data).pose_landmarks,[(11,13,15),(12,14,16),(23,25,27),(24,26,28)]),
            ("hand",self.hand.detect(data).hand_landmarks,[(i,i+1,i+2) for i in (2,6,10,14,18)])]:
            for landmarks in sets:
                points=[[p.x*w,p.y*h,p.visibility if p.visibility is not None else 1.] for p in landmarks]
                active=[]
                for chain in chains:
                    if any(points[i][2]<.55 or not (0<=points[i][0]<w and 0<=points[i][1]<h) for i in chain): continue
                    test=transfer(points,chain,(1.06,.96))
                    if test is not None: active.append(dict(ids=chain,retarget=test.round(2).tolist()))
                records.append(dict(kind=kind,points=points,chains=active))
        return records

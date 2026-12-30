"""Build the component specification for a planar hand with five independently posed digits."""
from pathlib import Path
from PIL import Image,ImageDraw
import json

def build(folder,poses=None):
    folder=Path(folder)
    folder.mkdir(exist_ok=True,parents=True)
    atlas=Image.new("RGBA",(256,220))
    draw=ImageDraw.Draw(atlas)
    draw.rounded_rectangle((4,4,109,111),radius=32,fill="#a6654a",outline="#56362c",width=3)
    draw.line((24,78,49,62,84,59),fill="#814d3c",width=2)
    crops=[(120,0,152,28),(120,32,147,57),(120,64,145,85)]
    for i,(x,y,r,b) in enumerate(crops):
        draw.rounded_rectangle((x+1,y+2,r-2,b-2),radius=9,fill=("#ba7759","#c98665","#da9c7c")[i])
        if i==2: draw.ellipse((r-11,y+6,r-4,b-6),fill="#e7b3a3")
    atlas.save(folder/"hand-atlas.png")
    parts=[dict(id="palm",anchor=[114,174],pivot=[56,65],crop=[0,0,114,116],angle=0)]
    digits=[("thumb",[-40,-2],-154),("index",[-36,-42],-108),("middle",[-12,-50],-96),
            ("ring",[13,-48],-83),("little",[36,-37],-66)]
    poses=poses or {}
    for name,root,heading in digits:
        parent="palm"
        for i,crop in enumerate(crops):
            joint=name+str(i)
            angle=heading if i==0 else 0
            keys=poses.get(joint,[[0,angle],[9,angle],[22,angle+(18 if i==0 else 42)],[36,angle]])
            anchor=root if i==0 else [crops[i-1][2]-crops[i-1][0]-9,0]
            parts.append(dict(id=joint,parent=parent,anchor=anchor,pivot=[5,(crop[3]-crop[1])/2],
                              crop=crop,angle=keys))
            parent=joint
    return dict(canvas=[240,260],parts=parts)

if __name__=="__main__":
    print(json.dumps(build("media"),indent=2))

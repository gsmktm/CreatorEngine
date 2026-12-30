# Layer controls and sound cues

Add controls to any layers scene layer. Controls use the layer artwork's pixels before camera projection. Camera, measured motion curves, depth order and optional captions still work. Independent channels supply their own artwork and fonts.

- **rig** contains canvas [width,height] and ordered parts. Each part has an id, optional parent, anchor [x,y] in the parent's pivot space, pivot in its own cropped sprite, crop [left,top,right,bottom] in the source atlas, and angle in clockwise degrees. Draw order follows the list. A static number or a list of [frame,value] keys drives each angle. Track interpolation is linear. Use staggered keys for anticipation, overlap and settle. Add a prop part to a fingertip to attach it. Stage a free prop on another layer after release.
- **type** is a list of cues with text, font (project file under media/), size in pixels, baseline [x,y], color, in (inclusive) and out (exclusive). Optional tracking adds pixels between characters. Optional reveal_frames reveals successive characters. For complex shaping use zero tracking and the whole text run.
- **lights** is a list with x, y, radius, strength and color for each light. Position, radius and strength accept frame keys. Ambient gain defaults to 1. Use a lower ambient with a positive light to pull attention toward the lit area. RGB gains act on the artwork and attached lettering. The alpha silhouette is preserved. This models soft pools of light on a plane. Cast shadows and 3D occlusion require additional art or geometry.
- For an articulated example, run hand_rig.py from the project working directory. It writes media/hand-atlas.png and prints a complete rig. Use that atlas as the layer file and the printed object as controls.rig. Replace the atlas and pivots for another anatomy, handedness or camera angle. The sample uses planar sprites with fifteen rotating segments. For a prop or an animal, the same parent transforms work with different parts.
- In a cut.py job, each sound track has start in 30 fps frames and optional sample_offset in [0,1599] at 48 kHz. Sample position = 1600 × start + sample_offset. Use editor: cut on the shared workflow for mixed audio and generated visual scenes. Use editor: studio for ordinary visual jobs. Choose stills for visual review.

Example controls for a sign lit after its entrance:

```json
{"ambient":0.6,"lights":[{"x":[[0,24],[18,130]],"y":45,"radius":70,"strength":0.8,"color":"#ffe5c0"}],"type":[{"in":9,"out":46,"text":"Platform four","font":"sign.ttf","size":24,"baseline":[18,54],"color":"#ffffff","tracking":1,"reveal_frames":7}]}
```

### Holding and releasing a prop

A rig may include contacts, such as `[{"first":"index1","second":"index2","tip":[15,0],"x":66,"y":100,"in":12,"out":23,"bend":1}]`. Choose reachable coordinates in the rig canvas. x and y accept animated keys. During this interval the two adjacent bones solve for the tip position. The elbow branch is selected with bend equal to 1 or -1. Multiple independent fingers can constrain different points of the same prop. The solver raises an error for unreachable targets. Set the free pose at release to match the final constrained pose for continuity. Every part also accepts in and out for timed visibility, including prop pieces. Use real grip landmarks and inspect fingers on both sides of the prop.

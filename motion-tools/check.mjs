import {bake} from './bake.mjs'
import assert from 'node:assert/strict'
const result=bake({frames:61, bones:[
  {id:'shoulder',offset:[0,0,0],start:0,end:90},
  {id:'elbow',parent:'shoulder',offset:[1,0,0],start:0,end:-45},
  {id:'tip',parent:'elbow',offset:[1,0,0],start:0,end:0}],
  camera:{fov:45,aspect:9/16,from:[0,0,12],to:[1,0,9],target:[0,0,0]},
  drop:{position:[0,2,0],radius:.2}})
for(const {joints,body} of result.poses) {
  const [x,y]=joints.tip.world, [a,b]=joints.elbow.world
  assert.ok(Math.abs(Math.hypot(x-a,y-b)-1)<1e-8)
  assert.ok(joints.tip.ndc.every(Number.isFinite))
  assert.ok(body[1]>.12)
}
assert.ok(result.poses.at(-1).body[1]<.22)
assert.deepEqual(result.position_curve.samples.at(-1),[1,1])

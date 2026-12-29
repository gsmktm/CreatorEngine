import {track} from "./motion.mjs";
import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
const frames=[];
for(let t=0;t<6;t++){
  let rgb=new Uint8Array(64*64*3);
  if(t!==4) for(let j=0;j<12;j++)for(let i=0;i<12;i++){
    let k=((j+22)*64+i+10+t*2)*3;
    rgb.fill((i*41+j*73)%256,k,k+3);
  }
  frames.push({t,rgb});
}
assert.deepEqual(track(frames,64,64,[10,22,12,12],5).map(p=>p.x),[16,18,20,22,null,26]);
assert.throws(()=>track(frames,64,64,[0,0,8,8]));
const {near,far,ratio,window:[a,b]}=JSON.parse(readFileSync("studies/parallax.json"));
const dx=o=>o.s[b].x-o.s[a].x;
assert.equal(dx(near)/dx(far),ratio);
console.log("Tracking, rejection, reacquisition and recorded parallax ratio passed");

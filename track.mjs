import {spawnSync} from "node:child_process";
import {track} from "./motion.mjs";

// A short, bounded tracking window. Coordinates are in the requested sample raster.
const [file,startArg,durationArg,wArg,hArg,roiArg,searchArg="12"]=process.argv.slice(2);
const [start,duration,w,h,search]=[startArg,durationArg,wArg,hArg,searchArg].map(Number);
if (!(Number.isFinite(start)&&start>=0&&duration>0&&duration<=10 &&
      [w,h,search].every(x=>Number.isInteger(x)&&x>0)&&w*h<=256000&&search<=40))
  throw Error("Pass FILE START_SECONDS DURATION_SECONDS WIDTH HEIGHT X,Y,W,H SEARCH. Use up to 10 seconds.");
const roi=roiArg.split(",").map(Number);
if(roi.length!==4||roi[2]*roi[3]>8192)throw Error("Select a small rectangular feature");
const stride=w*h*3;
const result=spawnSync("ffmpeg",["-v","error","-ss",String(start),"-i",file,"-t",String(duration),
  "-an","-vf","fps=30,scale="+w+":"+h+":flags=area","-pix_fmt","rgb24","-f","rawvideo","-"],
  {maxBuffer:stride*(Math.ceil(30*duration)+3)});
if(result.status!==0||result.stdout.length%stride)throw Error(result.error||result.stderr.toString());
const frames=Array.from({length:result.stdout.length/stride},(_,i)=>({
  rgb:result.stdout.subarray(i*stride,(i+1)*stride),t:start+i/30
}));
console.log(JSON.stringify(track(frames,w,h,roi,search)));

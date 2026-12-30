import {review} from './review.mjs'
import {readFileSync,writeFileSync,mkdirSync,existsSync} from 'node:fs'
import {join} from 'node:path'
import {gunzipSync} from 'node:zlib'
import {createHash} from 'node:crypto'
import {compile} from './compile.mjs'

const [input,root,output]=process.argv.slice(2)
const brief=JSON.parse(readFileSync(input,'utf8'))
const sources=new Map()
for (const source of [...(brief.sources??[]),...(brief.choices??[]).map(c=>c.source)]) {
  if (sources.has(source)) continue
  if (!/^[\w-]+$/.test(source)) throw Error("Invalid source ID")
  const dir=existsSync(join(root,source,"measurements"))?join(root,source,"measurements"):join(root,source)
  const path=join(dir,"frames.jsonl")
  const raw=existsSync(path)?readFileSync(path):gunzipSync(readFileSync(path+".gz"))
  const frames=raw.toString().trim().split("\n").map(row=>JSON.parse(row))
  const summary=JSON.parse(readFileSync(join(dir,"summary.json")))
  if (summary.frames!==frames.length || frames.some((r,i)=>r.index!==i || (i && r.seconds<=frames[i-1].seconds))) throw Error("Incomplete or unordered measurements for "+source)
  const read = name => existsSync(join(dir,name)) ? JSON.parse(readFileSync(join(dir,name))) : []
  sources.set(source,{segments:read("segments.json"),speech:read("speech.json"),frames,duration:summary.end_seconds,hash:createHash("sha256").update(raw).digest("hex"),
      type:JSON.parse(readFileSync(join(dir,"type-runs.json")))})
}
const plan=brief.study_only ? {project:brief.project,review:[...sources].map(([source,s])=>({
  source,hash:s.hash,duration:s.duration,frames:s.frames.length,
  changes:s.frames.filter(f=>f.movement?.delta>12).sort((a,b)=>b.movement.delta-a.movement.delta).slice(0,24).map(f=>f.seconds),
  segments:s.segments,speech:s.speech,type:s.type
}))} : compile(brief,sources)
for (const shot of plan.shots??[]) {
  for (const choice of shot.selected) {
    const study=sources.get(choice.source)
    const overlaps=event=>event.start<choice.end && event.end>choice.start
    choice.measured.segments=study.segments.filter(overlaps)
    choice.measured.speech=study.speech.filter(overlaps)
  }
}
mkdirSync(output,{recursive:true})
for(const [name,study] of sources) {
  writeFileSync(join(output,name+".review.json"),JSON.stringify(review(name,study),null,2))
}
writeFileSync(join(output,"direction.json"),JSON.stringify(plan,null,2))
if (!brief.study_only) console.log(plan.project,plan.frames,"frames",plan.shots.map(s=>[s.id,s.selected.map(c=>c.measured.frames)]))

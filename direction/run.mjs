import {readFileSync,writeFileSync,mkdirSync,existsSync} from 'node:fs'
import {join} from 'node:path'
import {gunzipSync} from 'node:zlib'
import {createHash} from 'node:crypto'
import {compile} from './compile.mjs'

const [input,root,output]=process.argv.slice(2)
const brief=JSON.parse(readFileSync(input,'utf8'))
const sources=new Map()
for (const {source} of brief.choices??[]) {
  if (sources.has(source)) continue
  if (!/^[\w-]+$/.test(source)) throw Error("Invalid source ID")
  const dir=existsSync(join(root,source,"measurements"))?join(root,source,"measurements"):join(root,source)
  const path=join(dir,"frames.jsonl")
  const raw=existsSync(path)?readFileSync(path):gunzipSync(readFileSync(path+".gz"))
  const frames=raw.toString().trim().split("\n").map(row=>JSON.parse(row))
  const summary=JSON.parse(readFileSync(join(dir,"summary.json")))
  if (summary.frames!==frames.length || frames.some((r,i)=>r.index!==i || (i && r.seconds<=frames[i-1].seconds))) throw Error("Incomplete or unordered measurements for "+source)
  sources.set(source,{frames,duration:summary.end_seconds,hash:createHash("sha256").update(raw).digest("hex"),
      type:JSON.parse(readFileSync(join(dir,"type-runs.json")))})
}
const plan=compile(brief,sources)
mkdirSync(output,{recursive:true})
writeFileSync(join(output,"direction.json"),JSON.stringify(plan,null,2))
console.log(plan.project,plan.frames,"frames",plan.shots.map(s=>[s.id,s.selected.map(c=>c.measured.frames)]))

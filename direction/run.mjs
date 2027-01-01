import {artwork} from './art.mjs'
import {review} from './review.mjs'
import {appendFileSync,readFileSync,writeFileSync,mkdirSync,existsSync} from 'node:fs'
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
  const origin = join(dir,"speech-origin.txt")
  const speechOrigin = existsSync(origin) ? readFileSync(origin,"utf8").trim() : "archive or legacy"
  sources.set(source,{layers:read("layers/layers.json"),speechOrigin,segments:read("segments.json"),speech:read("speech.json"),frames,duration:summary.end_seconds,hash:createHash("sha256").update(raw).digest("hex"),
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
    choice.measured.layers=study.layers.filter(l=>study.frames[l.first].seconds<choice.end &&
      (study.frames[l.end_exclusive]?.seconds??study.duration)>choice.start)
    choice.measured.speech=study.speech.filter(overlaps)
  }
}
mkdirSync(output,{recursive:true})
const results = []
for(const [name,study] of sources) {
  const report = review(name, study)
  const expected = brief.expected_frames?.[name]
  const covered = report.windows.reduce((sum, w) => sum + w.last - w.first + 1, 0)
  if (covered !== study.frames.length || (expected !== undefined && expected !== covered)) {
    throw Error('Unexpected frame coverage for ' + name + ': ' + covered)
  }
  if (brief.mode === 'fresh' && !study.segments.length) throw Error('Missing observations for ' + name)
  report.speechOrigin = study.speechOrigin
  results.push({name, speechOrigin: study.speechOrigin, covered, segments: study.segments.length,
    words: study.speech.length, matches: report.matches.length, typeRuns: study.type.length,
    lighting: study.segments.filter(s => s.light_grid?.length === 3).length})
  console.log("STUDY", JSON.stringify(results.at(-1)))
  writeFileSync(join(output,name+".review.json"),JSON.stringify(report,null,2))
}
if (brief.artwork && !brief.study_only) {
  const packet=artwork(brief,plan)
  writeFileSync(join(output,"artwork.json"),JSON.stringify(packet,null,2))
  console.log("ASSETS",packet.jobs.map(j=>j.id+"="+j.mode).join(", "))
}
writeFileSync(join(output,"direction.json"),JSON.stringify(plan,null,2))
if (!brief.study_only) console.log(plan.project,plan.frames,"frames",plan.shots.map(s=>[s.id,s.selected.map(c=>c.measured.frames)]))

writeFileSync(join(output,"coverage.json"),JSON.stringify(results,null,2))
if (process.env.GITHUB_STEP_SUMMARY && results.length) {
  const lines = [
    "## Source coverage",
    "|Source|Frames|Candidate shots|Lighting grids|OCR runs|Spoken words|Word matches|Speech source|",
    "|---|---:|---:|---:|---:|---:|---:|---|",
    ...results.map(r => [r.name,r.covered,r.segments,r.lighting,r.typeRuns,r.words,r.matches,r.speechOrigin].join(" | ")),
    "",
    "Check source frames and listen before using a word match or audio cue. Archive data can lack shot grids.",
  ]
  appendFileSync(process.env.GITHUB_STEP_SUMMARY, lines.join("\n")+"\n")
}

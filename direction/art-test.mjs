import {readFileSync} from 'node:fs'
import assert from 'node:assert/strict'
import {artwork} from './art.mjs'
const read=file=>JSON.parse(readFileSync(file))
const brief=read('direction/print.json'), plan=read('results/direction.json')
const packet=read('results/artwork.json')
assert.deepEqual(artwork(brief,plan),packet)
assert.equal(packet.jobs.filter(j=>j.request).length,2)
assert.equal(packet.jobs.length,6)
const job=id=>packet.jobs.find(j=>j.id===id)
assert.deepEqual(job('cyan').layout[1].end,job('black').layout[1].end)
assert.deepEqual(job('paper').request.minimumContentPixels,[1296,2304])
assert.equal(packet.shots[1].cues[0].start,108)
assert.equal(job('roller').layout.length,1)
assert.ok(!JSON.stringify(job('roller').request).includes('Sepia'))
const bad=structuredClone(plan)
bad.shots[1].parts.find(p=>p.asset==='cyan').travel=[-9999,0]
assert.throws(()=>artwork(brief,bad),/crop/)
assert.throws(()=>artwork({...brief,artwork:{...brief.artwork,assets:[]}},plan),/Missing asset/)
assert.equal(Object.keys(packet.evidence).length,4)
for(const e of Object.values(packet.evidence)) assert.ok(e.candidateSpans.length>0)
console.log('PASS geometry, cue, routing, isolation, missing assets, unexpected crops')
console.log('PACKET',Buffer.from(JSON.stringify(packet)).toString('base64'))

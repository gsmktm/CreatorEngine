import {readFileSync,appendFileSync,realpathSync} from 'node:fs'
import {resolve,sep} from 'node:path'
const [channel,path]=process.argv.slice(2)
const root=realpathSync(channel),file=realpathSync(resolve(root,path))
if(!file.startsWith(root+sep)) throw Error('Brief outside channel')
const b=JSON.parse(readFileSync(file,'utf8'))
const names=[...new Set([...(b.sources??[]),...(b.choices??[]).map(c=>c.source)])]
if((!names.length && b.study_only) || names.length>256 || names.some(n=>typeof n!=='string'||!/^[-a-zA-Z0-9_]+$/.test(n))) throw Error('Check source names and count')
if(b.mode!==undefined&&!['archive','fresh'].includes(b.mode))throw Error('Expected archive or fresh')
const archive=b.mode==='archive' || names.length===0
if(archive) for(const id of names) realpathSync(resolve('engine/studies/native',id,'frames.jsonl.gz'))
appendFileSync(process.env.GITHUB_OUTPUT,'archive='+archive+'\nnames='+JSON.stringify(names)+'\n')

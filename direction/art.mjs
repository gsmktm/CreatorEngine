// Convert reviewed shot decisions into production requests. Never infer subjects from pixels.
const need=(x,why)=>{if(!x)throw Error(why)}
const words=x=>typeof x==='string' && x.trim().length>0
const modes=new Set(['cutout','background','code','text','existing','model'])
export function artwork(brief,plan) {
  const config=brief.artwork
  need(config && plan.shots?.length,'Artwork requires a shot plan')
  const [width,height]=config.canvas
  need([width,height].every(v=>Number.isInteger(v)&&v>0),'Invalid canvas')
  const assets=new Map()
  for(const spec of config.assets){
    need(words(spec.id)&&!assets.has(spec.id)&&Object.hasOwn(plan.assets,spec.id),'Unknown or duplicated asset '+spec.id)
    need(modes.has(spec.mode)&&words(spec.design)&&words(spec.check),'Incomplete asset '+spec.id)
    assets.set(spec.id,spec)
  }
  const jobs=[]
  for(const [id,uses] of Object.entries(plan.assets)){
    const spec=assets.get(id)
    need(spec,'Missing asset '+id)
    const shots=uses.map(u=>plan.shots.find(s=>s.id===u.shot))
    const generate=['background','cutout'].includes(spec.mode)
    const layout=uses.map((u,i)=>{
      const s=shots[i],part=s.parts.find(p=>p.asset===id)
      need(s.parts.filter(p=>p.asset===id).length===1,'Use separate instance IDs for '+id)
      const {box,travel=[0,0],anchor=[.5,.5],scale=1,depth}=part
      need([box,travel,anchor].every((v,k)=>Array.isArray(v)&&v.length===(k?2:4)&&v.every(Number.isFinite)),'Missing or invalid geometry '+id)
      need(Number.isFinite(depth)&&Number.isFinite(scale)&&scale>0&&box[2]>0&&box[3]>0&&anchor.every(x=>x>=0&&x<=1),'Invalid placement '+id)
      const [x,y,w,h]=box
      const pivot=[x+w*anchor[0],y+h*anchor[1]]
      const end=pivot.map((v,k)=>v+travel[k])
      const bounds=[end[0]-anchor[0]*w*scale,end[1]-anchor[1]*h*scale,w*scale,h*scale]
      if(!part.bleed) for(const [l,t,a,b] of [box,bounds]) need(l>=0&&t>=0&&l+a<=width&&t+b<=height,'Unexpected crop '+id)
      return {...u,box,depth,pivot,end,bounds,bleed:!!part.bleed,scale,start:s.start,endExclusive:s.endExclusive,
        camera:s.camera,light:s.lighting,continuity:s.continuity,review:s.review,
        evidence:s.selected.map(c=>({id:c.id,source:c.source,seconds:[c.start,c.end],transfer:c.principle,exclude:c.exclude}))}
    })
    let request=null
    if(generate){
      need(['look','view','light','avoid'].every(k=>words(spec[k])),'Missing direction for '+id)
      const size=[2,3].map(k=>Math.ceil(Math.max(...layout.flatMap(l=>[l.box[k],l.bounds[k]]))))
      const format=spec.mode==='cutout'?'One complete isolated element on transparent alpha. Keep all contours and hidden joint overlap. No cast shadow, ground or green backing.':'Empty continuous background plate. Fill the overscan. Leave the planned foreground area clear.'
      request={minimumContentPixels:size,transparent:spec.mode==='cutout',prompt:[spec.design,spec.look,spec.view,spec.light,format,'Exclude '+spec.avoid+'. Keep captions and graphic overlays separate.'].join(' ')}
    }
    jobs.push({id,mode:spec.mode,design:spec.design,check:spec.check,request,layout})
  }
  const evidence=Object.fromEntries(plan.shots.flatMap(s=>s.selected.map(c=>[c.id,{
    source:c.source,start:c.start,end:c.end,observation:c.observation,principle:c.principle,exclude:c.exclude,
    frames:c.measured.frames,tracked:c.measured.tracked,audioCandidates:c.measured.transients,
    candidateSpans:c.measured.layers??[]
  }])))
  return {project:plan.project,canvas:config.canvas,evidence,jobs,shots:plan.shots.map(s=>({id:s.id,script:s.script,action:s.action,transition:s.transition,typography:s.typography,sound:s.sound,cues:s.cues,backToFront:jobs.filter(j=>j.layout.some(l=>l.shot===s.id)).map(j=>({id:j.id,depth:j.layout.find(l=>l.shot===s.id).depth})).sort((a,b)=>a.depth-b.depth)}))}
}

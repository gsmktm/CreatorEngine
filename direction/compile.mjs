// The agent supplies creative decisions. This compiler binds them to measured intervals.
export function compile(brief, evidence) {
  const require = (ok, message) => { if (!ok) throw new Error(message) }
  const real = value => typeof value === 'number' && Number.isFinite(value)
  const words = value => typeof value === 'string' && value.trim().length > 0
  const techniques = new Map()
  for (const choice of brief.choices ?? []) {
    const {id, source, start, end, observation, principle, exclude} = choice
    require(words(id) && !techniques.has(id), 'Technique IDs must be unique')
    require([observation, principle, exclude].every(words), 'Explain evidence, transfer and exclusions for '+id)
    const study = evidence.get(source)
    require(study && real(start) && real(end) && start >= 0 && start < end && end <= study.duration + .001, 'Check source range for '+id)
    const frames = study.frames.filter(row => row.seconds >= start && row.seconds < end)
    require(frames.length, 'Empty source window for '+id)
    const motion = frames.filter(row => row.movement?.status === 'estimated')
    const mean = key => {
      const data = motion.map(row => row.movement[key]).filter(real)
      return data.length ? data.reduce((a,b)=>a+b,0)/data.length : null
    }
    techniques.set(id, {...choice, sourceHash:study.hash, measured:{
      frames:frames.length, tracked:motion.length, meanLocalFraction:mean('local_fraction'),
      meanScale:mean('scale'), transients:frames.flatMap(row=>row.transient_seconds??[]).filter(t=>t>=start && t<end),
      type:study.type.filter(run=>run.start<end && run.end>start)
    }})
  }
  const script = new Map()
  for (const line of brief.script) {
    require(words(line.id) && words(line.text) && !script.has(line.id),'Check script line IDs and text')
    script.set(line.id,line.text)
  }
  const used = new Set(), ids = new Set(), assets = new Map()
  let cursor = 0
  const shots = brief.shots.map(shot=>{
    const {id,line,frames,visual,action,camera,lighting,typography,sound,transition,continuity,review} = shot
    require(words(id) && !ids.has(id) && script.has(line),'Check shot ID or script link '+id)
    ids.add(id)
    used.add(line)
    require(Number.isInteger(frames) && frames>=2,'Invalid shot length '+id)
    require([visual,action,camera,lighting,typography,sound,transition,continuity,review].every(words),'Incomplete direction for '+id)
    require(Array.isArray(shot.parts),'Declare component list for '+id)
    for (const part of shot.parts) {
      require(words(part.asset) && words(part.role) && words(part.motion),'Describe each component in '+id)
      if (!assets.has(part.asset)) assets.set(part.asset,[])
      assets.get(part.asset).push({shot:id,role:part.role,motion:part.motion})
    }
    const selected = (shot.apply??[]).map(key=>{
      require(techniques.has(key),'Unknown technique '+key)
      return techniques.get(key)
    })
    const cues = (shot.cues??[]).map(cue=>{
      require(words(cue.event) && real(cue.ms) && cue.ms>=0 && Math.round(cue.ms*48)<frames*1600,'Cue outside '+id)
      const sample=cursor*1600+Math.round(cue.ms*48)
      return {...cue,start:Math.floor(sample/1600),sample_offset:sample%1600}
    })
    const start=cursor
    cursor+=frames
    return {...shot,script:script.get(line),start,endExclusive:cursor,selected,cues}
  })
  require(shots.length && used.size===script.size,'Missing visualization for a script line')
  return {project:brief.project, fps:30,frames:cursor,assets:Object.fromEntries(assets),shots}
}
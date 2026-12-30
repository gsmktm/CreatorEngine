// Pure function shared by the offline archive, agent runtimes and Actions.
export function review(source, study) {
  const {frames, duration, type, speech, segments=[]}=study
  if (!frames.length || !Number.isFinite(duration) || duration<=frames.at(-1).seconds ||
      frames.some((f,i)=>f.index!==i || !Number.isFinite(f.seconds) || (i && f.seconds<=frames[i-1].seconds)))
    throw Error('Invalid presentation clock in '+source)
  const round=x=>Math.round(x*1000)/1000
  const norm=x=>x.toLowerCase().replace(/[^\p{L}\p{N}]/gu,'')
  const audio=frames.flatMap(f=>f.transient_seconds||[])
  const nearest=(items,t,key)=>items.reduce((a,b)=>a==null||Math.abs(key(b)-t)<Math.abs(key(a)-t)?b:a,null)
  const paired=new Set(), matches=[]
  const candidates=[]
  for (const word of speech) {
    if (word.confidence<.6 || norm(word.text).length<2) continue
    for (const run of type) {
      const lag=Math.round((run.start-word.start)*1000)
      if (Math.abs(lag)<=500 && norm(run.word)===norm(word.text)) candidates.push({word,run,lag})
    }
  }
  for(const {word,run,lag} of candidates.sort((a,b)=>Math.abs(a.lag)-Math.abs(b.lag))) {
    if(paired.has(word)||paired.has(run)) continue
    paired.add(word)
    paired.add(run)
    const onset=nearest(audio,run.start,x=>x)
    matches.push({text:word.text,spoken:word.start,confidence:word.confidence,visible:round(run.start),
      first:run.first,last:run.last,entry_ms:lag,hold_after_speech_ms:Math.round((run.end-word.end)*1000),
      boxes:[run.first_box,run.last_box],nearby_rise_ms:onset!==null&&Math.abs(onset-run.start)<=.15?Math.round((onset-run.start)*1000):null})
  }
  matches.sort((a,b)=>a.first-b.first)
  const spans=segments.length?segments:Array.from({length:Math.ceil(duration)},(_,i)=>({start:i,end:Math.min(i+1,duration)}))
  const windows=spans.map(({start,end,light_grid})=>{
    const rows=frames.filter(f=>f.seconds>=start&&f.seconds<end)
    if (!rows.length) return null
    const valid=rows.slice(1).map(r=>r.movement).filter(m=>m?.status==='estimated')
    const local=valid.map(m=>m.local_fraction).filter(Number.isFinite).sort((a,b)=>a-b)
    const levels=rows.map(r=>r.rms_db).filter(Number.isFinite)
    const best=rows.reduce((a,b)=>a.spectral_rise>b.spectral_rise?a:b)
    return {start,end,first:rows[0].index,last:rows.at(-1).index,pairs:valid.length,
      median_local:local.length?round(local[Math.floor(local.length/2)]):null,
      scale:valid.length && valid.length===rows.length-1 && valid.every(m=>Number.isFinite(m.scale))?round(valid.reduce((p,m)=>p*m.scale,1)):null,
      light_grid,peak_db:levels.length?Math.max(...levels):null,rise_frame:best.spectral_rise>0?best.index:null,
      onsets:audio.filter(x=>x>=start&&x<end).map(round),
      speech:speech.filter(w=>w.start>=start&&w.start<end).map(w=>w.text).join(' '),
      text_entries:type.filter(w=>w.start>=start&&w.start<end).map(w=>w.word)}
  }).filter(Boolean)
  return {source,frames:frames.length,duration,window_kind:segments.length?'candidate cuts':'one second bins',
    transcript:speech.length?'machine':'unavailable',matches,windows}
}

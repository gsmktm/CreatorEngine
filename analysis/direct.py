"""Reference triage only. Candidates are never automatic cuts or approvals."""
import csv,json,statistics as st
from pathlib import Path
ROOT=Path(__file__).resolve().parent

def read(name):
    with (ROOT/(name+'.csv')).open() as f:
        return list(csv.DictReader(f))

def events(rows):
    if any(int(r["index"])!=i for i,r in enumerate(rows)): raise ValueError("coverage gap")
    delta=[float(r["delta_rgb"] or 0) for r in rows]
    groups=[]
    for i,d in enumerate(delta):
        neighbors=delta[max(0,i-12):i]+delta[i+1:i+13]
        if d<max(12,2.5*st.median(neighbors or [0])): continue
        if not groups or i-groups[-1][-1]>4: groups.append([])
        groups[-1].append(i)
    out=[]
    for g in groups:
        k=max(g,key=delta.__getitem__)
        out.append(dict(center=k,seconds=round(k/30,3),window=[max(0,g[0]-6),min(len(rows)-1,g[-1]+6)],
                        changes=g,peak=delta[k],review="unclassified"))
    return out

def excursion(xs,start,end):
    if abs(end-start)<3: raise ValueError("insufficient displacement")
    progress=[(x-start)/(end-start) for x in xs]
    return dict(progress=[round(x,3) for x in progress],past_target=round(max(0,max(progress)-1),3),
                returned=bool(max(progress)>1.1 and abs(progress[-1]-1)<.1))

def report():
    report={}
    for name,n in [('money',785),('gallery',1265),('fastener',1206),('carriage',1524)]:
        rows=read(name)
        assert len(rows)==n
        report[name]=events(rows)
    decisions={(r["source"],int(r["first_index"])):r for r in read("decisions")}
    assert len(decisions)==len(read("decisions"))==81
    for name,events_found in report.items():
        for event in events_found:
            r=decisions.pop((name,event["changes"][0]))
            event.update(review=r["category"],observation=r["observation"])
    assert not decisions
    report["manual"]=read("beats")
    roof=read('roof')
    for name in ['upper','lower']:
        report[name]=excursion([float(r[name]) for r in roof],146,116)
    assert not report['upper']['returned'] and report['lower']['returned']
    assert report['lower']['past_target']==.6
    assert not excursion([146,140,132,120,116],146,116)['returned']
    assert not excursion([0,10,14],0,10)['returned']
    assert excursion([0,10,14,10],0,10)['returned']
    assert any(1017 in e['changes'] and 1018 in e['changes'] for e in report['gallery'])
    print({k:len(v) for k,v in report.items() if isinstance(v,list)})
    return report

if __name__=='__main__':
    Path('review-queue.json').write_text(json.dumps(report(),indent=2))

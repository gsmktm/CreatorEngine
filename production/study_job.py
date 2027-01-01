"""Analyse only explicitly supplied references. Never apply their palette or content globally."""
from pathlib import Path
import json,sys,re
from collections import Counter
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'direction'),str(ROOT/'vision')]
import plates
from vision.transfer import tracks
from transfer.controls import derive
from stage_controls import points
import run as vision

def plans(project):
    sources=project.get("references",[])
    if not sources: return {}
    vision.preview=False
    vision.maps=vision.Maps()
    vision.rig=vision.Skeleton()
    report={}
    for spec in sources:
        name=spec["id"]
        if name in report or not re.fullmatch('[a-zA-Z0-9_-]+',name): raise ValueError(name)
        dest=Path("results")/name
        layer=Path("analysis-output")/name
        plates.study(vision.resolve(spec["video"]),layer)
        segments=json.loads((layer/'layers.json').read_text())
        n=segments[-1]['end_exclusive']
        spec=dict(spec)
        spec.setdefault("cuts",[s['first'] for s in segments])
        if not spec.get('windows'):
            spec['full_length']=n
            spec['windows']=[[0,n,n//2]]
        summary=vision.analyse(spec)
        derive(dest)
        frames=[json.loads(line) for line in (dest/'frames.jsonl').read_text().splitlines()]
        controls=[json.loads(line) for line in (Path('controls')/name/'controls.jsonl').read_text().splitlines()]
        assert len(controls)==len(frames)
        # Pose transfer requires explicit visible-performer intervals. Keep props out.
        allow=spec.get('performers',[])
        body=[{**r,"poses":[p for p in r['poses'] if any(a<=r['frame']<b and p['kind']==kind for a,b,kind in allow)]} for r in frames]
        clips=tracks(body)
        for c in clips:
            c['eligible']=c['peak_tip_error_px']<=5
        (dest/'chains.json').write_text(json.dumps(clips))
        for s in segments:
            subset=[r for r in controls if s['first']<=r['frame']<s['end_exclusive']]
            if not subset: continue
            sizes=Counter(o['track'] for r in subset for o in r['regions'])
            s['proposed_layers']=[dict(role='background',method='clean plate with camera margin')]
            for key,count in sizes.most_common(6):
                if count>=min(len(subset),4):
                    s['proposed_layers'].append(dict(role='candidate foreground',track=key,observations=count,
                          method='inspect occlusion and separate movable parts'))
            s['light_change']=float(np.ptp([r['luma'] for r in subset]))
            s['review_frames']=[r['frame'] for r in subset if r['review']]
            s['asset_requests']=[]
            for proposal in s['proposed_layers']:
                front='track' in proposal
                s['asset_requests'].append(dict(
                    layer=proposal, source_frames=[s['first'],s['end_exclusive']],
                    delivery='isolated RGBA with hidden overlap' if front else 'clean background extending past camera crop',
                    light_evidence=s['light_median'], source_motion=s.get('median_shift'),
                    agent_check='Identify subject, contact, occlusion and view. Split text or shadows before generation.' if front else 'Confirm horizon, perspective and areas exposed by motion.',
                    status='requires semantic review'))
        report[name]=dict(summary=summary,coverage=n,segments=segments,chains=len(clips),
                           qualified=sum(c['eligible'] for c in clips))
    Path('results/scene-plan.json').write_text(json.dumps(report,indent=2))
    return report

if __name__=='__main__':
    config=json.loads(vision.resolve(sys.argv[1]).read_text())
    plans(config)
    if config.get('detail'):
        from transfer import recover
        import mediapipe as mp
        with mp.solutions.hands.Hands(static_image_mode=True,max_num_hands=3,min_detection_confidence=.25) as model:
            for s in config['detail']: recover.inspect(s,model)

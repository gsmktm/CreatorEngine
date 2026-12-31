"""Separate likely edits from tracked movement and apply scoped editorial overrides."""
import argparse
import json
from pathlib import Path
from statistics import median


def classify(rows, proposals, corrections=None):
    corrections = corrections or {}
    forced = set(corrections.get("add", []))
    suppressed = set(corrections.get("remove", []))
    indices = set(proposals) | forced | suppressed
    if forced & suppressed or any(type(i) is not int or not 0 < i < len(rows) for i in indices):
        raise ValueError("Contradictory or out-of-range boundary correction")
    evidence = []
    for i in sorted(indices):
        m = rows[i].get("movement", {})
        neighbours = [r["movement"].get("delta",0) for r in rows[max(1,i-5):i+6] if r["index"]!=i]
        delta = m.get("delta",0)
        jump = delta/max(1, median(neighbours or [0]))
        tracked = m.get("status")=="estimated" and m.get("features",0)>=24 and m.get("support",0)>=.6
        if i in forced:
            decision = "confirmed"
        elif i in suppressed:
            decision = "joined"
        elif tracked and jump<3:
            decision = "tracked action"
        elif jump>=1.8 and delta>=10:
            decision = "likely cut"
        else:
            decision = "inspect transition"
        evidence.append(dict(frame=i,seconds=rows[i]["seconds"],decision=decision,
                             delta=round(delta,2),relative_change=round(jump,2),tracked=tracked))
    return evidence


if __name__ == "__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("folder",type=Path)
    cli.add_argument("--corrections",type=Path)
    args=cli.parse_args()
    folder=args.folder
    rows=[json.loads(line) for line in (folder/"frames.jsonl").read_text().splitlines()]
    proposals=json.loads((folder/"boundaries.json").read_text())["selected"]
    changes={}
    if args.corrections:
        changes=json.loads(args.corrections.read_text())
        if changes.get("sha256") != (folder/"source.sha256").read_text().strip():
            raise ValueError("Corrections refer to different media")
    entries=classify(rows,proposals,changes)
    starts=[0]+[e["frame"] for e in entries if e["decision"] in ("confirmed","likely cut")]
    spans=list(zip(starts,starts[1:]+[len(rows)]))
    (folder/"edit-review.json").write_text(json.dumps(dict(evidence=entries,spans=spans),indent=2))
    print("EDIT REVIEW",folder.name,len(entries),len(spans))

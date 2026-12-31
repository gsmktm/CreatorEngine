"""Evaluate sparse labels as diagnostics only. Classifier never receives labels."""
import csv, gzip, json
from pathlib import Path
from review import classify

with open("analysis/decisions.csv") as handle:
    labels=list(csv.DictReader(handle))
for case in json.loads(Path("motion-tools/benchmark.json").read_text()):
    source=case["name"]
    with gzip.open(Path("studies/native")/source/"frames.jsonl.gz") as data:
        rows=[json.loads(line) for line in data]
    evidence=classify(rows,case["selected"])
    for group in ("scene_candidate","within_scene"):
        marks=[int(x["first_index"]) for x in labels if x["source"]==source and x["category"]==group]
        matches=[min(evidence,key=lambda e: abs(e["frame"]-i)) for i in marks]
        counted=[e["decision"] if abs(e["frame"]-i)<=5 else "none" for i,e in zip(marks,matches)]
        print("BENCH",source,group,{key:counted.count(key) for key in sorted(set(counted))})
    assert classify(rows,[1],{"remove":[1]})[0]["decision"]=="joined"
    assert classify(rows,[],{"add":[1]})[0]["decision"]=="confirmed"

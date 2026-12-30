"""Compile a measured one-dimensional trajectory into a channel-local curve file."""
import argparse
import csv
import json
import math
from pathlib import Path

def compile_curve(rows,column,origin,target):
    if not math.isfinite(target-origin) or origin==target:
        raise ValueError("Origin and target must be distinct and finite")
    points=[]
    for row in rows:
        if row.get("valid","True")!="True":
            raise ValueError("Selected interval contains a lost landmark")
        time,value=float(row["seconds"]),float(row[column])
        if not all(map(math.isfinite,(time,value))) or (points and time<=points[-1][0]):
            raise ValueError("Expected finite observations in increasing time order")
        points.append((time,(value-origin)/(target-origin)))
    if len(points)<2: raise ValueError("Select at least two valid samples")
    first,last=points[0][0],points[-1][0]
    return [[round((t-first)/(last-first),6),round(v,6)] for t,v in points]

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("csv",type=Path)
    p.add_argument("column")
    p.add_argument("origin",type=float)
    p.add_argument("target",type=float)
    p.add_argument("--feature")
    p.add_argument("--start",type=float,default=-math.inf)
    p.add_argument("--end",type=float,default=math.inf)
    a=p.parse_args()
    with a.csv.open() as f:
        rows=[r for r in csv.DictReader(f) if a.start<=float(r["seconds"])<=a.end
              and (a.feature is None or r.get("feature")==a.feature)]
    print(json.dumps(dict(source=a.csv.name,samples=compile_curve(rows,a.column,a.origin,a.target)),indent=2))

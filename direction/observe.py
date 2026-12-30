"""Fuse the source clock, cut candidates, lighting, camera and audio evidence."""
import json
import math
from pathlib import Path
import av
import cv2
import numpy as np
from scenedetect.detectors import AdaptiveDetector


def measure(source, folder):
    rows = [json.loads(line) for line in (folder / "frames.jsonl").read_text().splitlines()]
    detector = AdaptiveDetector(min_scene_len=5)
    cuts = {0}
    with av.open(str(source)) as media:
        for index, frame in enumerate(media.decode(video=0)):
            record = rows[index]
            if abs(frame.time - record["seconds"]) > .0001:
                raise ValueError("Frame clock mismatch")
            image = cv2.resize(frame.to_ndarray(format="bgr24"), (360, max(3,round(120*frame.height/frame.width)*3)), interpolation=cv2.INTER_AREA)
            cuts.update(int(cut) for cut in detector.process_frame(index, image))
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            zones = gray.reshape(3, -1, 3, 120).mean(axis=(1, 3))
            record["light_grid"] = zones.round(1).tolist()
            record["bgr_mean"] = image.mean(axis=(0, 1)).round(1).tolist()
            record["luma_percentiles"] = np.percentile(gray, [10, 50, 90]).tolist()
    if index + 1 != len(rows):
        raise ValueError("Frame count mismatch")
    (folder / "observations.jsonl").write_text("".join(json.dumps(row)+"\n" for row in rows))
    boundaries = sorted(cuts | {len(rows)})
    segments = []
    for begin, end in zip(boundaries, boundaries[1:]):
        span = rows[begin:end]
        start = span[0]["seconds"]
        stop = rows[end]["seconds"] if end<len(rows) else json.loads((folder/"summary.json").read_text())["end_seconds"]
        estimates = [r["movement"] for r in span[1:] if r["movement"].get("status")=="estimated"]
        sample = span[len(span)//2]
        segments.append(dict(start=start, end=stop, first=begin, end_exclusive=end,
            usable_motion_pairs=len(estimates),
            scale_product=math.prod(m["scale"] for m in estimates) if estimates else None,
            median_local_fraction=float(np.median([m["local_fraction"] for m in estimates])) if estimates else None,
            light_grid=sample["light_grid"], bgr=sample["bgr_mean"],
            onsets=[t for row in span for t in row["transient_seconds"]]))
    (folder/"segments.json").write_text(json.dumps(segments,indent=2))

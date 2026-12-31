"""Fuse the source clock, cut candidates, lighting, camera and audio evidence."""
import json
import math
from pathlib import Path
import av
import cv2
import numpy as np
from scenedetect.detectors import AdaptiveDetector
if __package__:
    from .boundaries import descriptor, detect
else:
    from boundaries import descriptor, detect


def write_review_sheets(source, folder, segments, rows, *, timed=False):
    """Show onset, early action, midpoint and exit on one row per candidate shot."""
    directory = folder / ("timeline" if timed else "sheets")
    label_kind = "Span" if timed else "Shot"
    directory.mkdir(exist_ok=True)
    targets = {}
    for number, shot in enumerate(segments):
        first = shot["first"]
        last = shot["end_exclusive"] - 1
        for column, fraction in enumerate((0, 0.2, 0.5, 1)):
            index = first + round((last - first) * fraction)
            targets.setdefault(index, []).append((number, column))

    page = None
    with av.open(str(source)) as media:
        for index, frame in enumerate(media.decode(video=0)):
            if index not in targets:
                continue
            scale = min(400 / frame.width, 300 / frame.height)
            width = max(1, round(frame.width * scale))
            height = max(1, round(frame.height * scale))
            image = cv2.resize(frame.to_ndarray(format="bgr24"), (width, height),
                               interpolation=cv2.INTER_AREA)
            for number, column in targets[index]:
                line = number % 4
                if line == 0 and column == 0:
                    page = np.full((min(4, len(segments) - number) * 350, 1664, 3), 22, np.uint8)
                x = column * 416 + (416 - width) // 2
                y = line * 350 + (310 - height) // 2
                page[y:y+height, x:x+width] = image
                label = f"{label_kind} {number+1}   f{index}   {rows[index]['seconds']:.3f}s"
                cv2.putText(page, label, (column * 416 + 22, line * 350 + 334),
                            cv2.FONT_HERSHEY_SIMPLEX, .62, (240, 240, 240), 1, cv2.LINE_AA)
                if column == 3 and (line == 3 or number == len(segments) - 1):
                    path = directory / f"{number // 4 + 1:03}.jpg"
                    if not cv2.imwrite(str(path), page, [cv2.IMWRITE_JPEG_QUALITY, 94]):
                        raise IOError(path)


def measure(source, folder):
    rows = [json.loads(line) for line in (folder / "frames.jsonl").read_text().splitlines()]
    detector = AdaptiveDetector(min_scene_len=5)
    cuts = {0}
    features = []
    with av.open(str(source)) as media:
        for index, frame in enumerate(media.decode(video=0)):
            record = rows[index]
            if abs(frame.time - record["seconds"]) > .0001:
                raise ValueError("Frame clock mismatch")
            image = cv2.resize(frame.to_ndarray(format="bgr24"), (360, max(3,round(120*frame.height/frame.width)*3)), interpolation=cv2.INTER_AREA)
            features.append(descriptor(image))
            cuts.update(int(cut) for cut in detector.process_frame(index, image))
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            zones = gray.reshape(3, -1, 3, 120).mean(axis=(1, 3))
            record["light_grid"] = zones.round(1).tolist()
            record["bgr_mean"] = image.mean(axis=(0, 1)).round(1).tolist()
            record["luma_percentiles"] = np.percentile(gray, [10, 50, 90]).tolist()
    if index + 1 != len(rows):
        raise ValueError("Frame count mismatch")
    (folder / "observations.jsonl").write_text("".join(json.dumps(row)+"\n" for row in rows))
    cuts = detect(rows, features, cuts, folder)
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

    write_review_sheets(source, folder, segments, rows)

    # Independent two-second windows keep slow dissolves and internal action visible.
    starts = [0]
    for row in rows:
        if row["seconds"] >= rows[starts[-1]]["seconds"] + 2:
            starts.append(row["index"])
    intervals = [{"first": start, "end_exclusive": end}
                 for start, end in zip(starts, starts[1:] + [len(rows)])]
    write_review_sheets(source, folder, intervals, rows, timed=True)

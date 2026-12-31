"""Rank sustained composition changes on the source presentation clock."""
import json
import cv2
import numpy as np


def descriptor(image):
    # Blur out grain and fine texture while preserving spatial colour layout.
    grid = cv2.resize(image, (12, 16), interpolation=cv2.INTER_AREA)
    lab = cv2.cvtColor(grid, cv2.COLOR_BGR2LAB).astype(np.float32)
    hist = cv2.calcHist([image], [0, 1, 2], None, [6]*3, [0, 256]*3)
    return lab, hist.ravel() / hist.sum()


def detect(rows, features, adaptive, folder):
    times = np.array([row["seconds"] for row in rows])
    count = len(times)
    radius = max(1, round(.10 / max(.001, float(np.median(np.diff(times)))))) if count>1 else 1
    grids, palettes = map(np.stack, zip(*features))

    def distance(a, b):
        cells = np.linalg.norm(grids[a] - grids[b], axis=-1)
        return float(np.minimum(cells, 100).mean() + 25 * np.abs(palettes[a]-palettes[b]).sum())

    scores = []
    for i in range(1, count):
        left = max(0, i-radius)
        right = min(count-1, i+radius-1)
        drift = (distance(left, i-1) + distance(i, right)) / 2
        persistent = distance(left, right)
        immediate = distance(i-1, i)
        # A flash that returns to the same image has little persistent change.
        score = .65 * persistent + .35 * min(immediate, persistent) - .85 * drift
        scores.append(round(score, 3))
    accepted = []
    for i in sorted(range(1, count), key=lambda k: -scores[k-1]):
        window = scores[max(0, i-1-8*radius):i+8*radius]
        typical = float(np.median(window))
        deviation = float(np.median(np.abs(np.asarray(window)-typical)))
        threshold = max(9, typical + 2.8 * deviation)
        if scores[i-1] < threshold and not (i in adaptive and scores[i-1] >= 7):
            continue
        if any(abs(times[i]-times[k]) < .24 for k in accepted):
            continue
        accepted.append(i)
    accepted.sort()
    record = {"adaptive":sorted(adaptive-{0}), "selected":accepted, "score_from_frame_1":scores}
    (folder/"boundaries.json").write_text(json.dumps(record))
    print("BOUNDARIES", json.dumps({"adaptive":record["adaptive"], "selected":accepted}),flush=True)
    return {0, *accepted}

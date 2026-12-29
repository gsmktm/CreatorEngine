"""Frame measurements for a local media file on a cloud worker. Python 3.12 + FFmpeg."""
import argparse
import csv
import json
import math
import statistics
import subprocess as sp
from pathlib import Path

W, H = 96, 54


def run(*args):
    return sp.check_output(args, text=True)


def probe(path):
    return json.loads(run("ffprobe", "-v", "error", "-show_streams", "-show_format",
                          "-of", "json", str(path)))


def study(path, out):
    path = Path(path).resolve(strict=True)
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    meta = probe(path)
    video = next(s for s in meta["streams"] if s["codec_type"] == "video")
    audio = any(s["codec_type"] == "audio" for s in meta["streams"])
    # Keep presentation timestamps, including for variable-rate material.
    pts = json.loads(run("ffprobe", "-v", "error", "-select_streams", "v:0",
                         "-show_entries", "frame=best_effort_timestamp_time", "-of",
                         "json", str(path)))["frames"]
    times = [float(row["best_effort_timestamp_time"]) for row in pts]
    if not times or times != sorted(times):
        raise ValueError("Missing or unordered video timestamps")
    times = [t-times[0] for t in times]
    # RGB thumbnail changes are a proxy for activity, not camera coordinates.
    cmd = ["ffmpeg", "-v", "error", "-xerror", "-i", str(path), "-map", "0:v:0",
           "-vf", f"scale={W}:{H}:flags=area", "-fps_mode", "passthrough",
           "-pix_fmt", "rgb24", "-f", "rawvideo", "-"]
    scores, previous = [], None
    with sp.Popen(cmd, stdout=sp.PIPE) as proc, (out/"frames.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["frame", "seconds", "mean_r", "mean_g", "mean_b", "change_0_1"])
        while pixels := proc.stdout.read(W*H*3):
            if len(pixels) != W*H*3 or len(scores) >= len(times):
                proc.kill()
                raise ValueError("Truncated frame or excess frame")
            rgb = [round(sum(pixels[i::3])/(W*H), 2) for i in range(3)]
            score = (sum(abs(x-y) for x, y in zip(pixels, previous))/(255*len(pixels))
                     if previous is not None else 0)
            writer.writerow([len(scores), times[len(scores)], *rgb, round(score, 6)])
            scores.append(score)
            previous = pixels
        if proc.wait() or len(scores) != len(times):
            raise ValueError("Video decoding and timestamp counts disagree")
    median = statistics.median(scores)
    threshold = max(.025, median + 8*statistics.median(abs(x-median) for x in scores))
    cuts = [i for i in range(1, len(scores)) if scores[i] >= threshold and
            scores[i] == max(scores[max(0, i-2):i+3]) and scores[i] > scores[i-1]]
    sections = []
    for a, b in zip([0]+cuts, cuts+[len(scores)]):
        mid = (a+b-1)//2
        peak = max(range(min(a+1, b-1), b), key=scores.__getitem__)
        sections.append(dict(start=a, stop_exclusive=b, start_s=times[a],
                             middle_s=times[mid], peak_change_s=times[peak]))
    if audio:
        with sp.Popen(["ffmpeg", "-v", "error", "-xerror", "-i", str(path), "-map",
                       "0:a:0", "-ac", "1", "-ar", "8000", "-f", "s16le", "-"],
                      stdout=sp.PIPE) as proc, (out/"audio.csv").open("w", newline="") as f:
            import struct
            writer = csv.writer(f)
            writer.writerow(["seconds_from_audio_start", "rms_dbfs"])
            k = 0
            while chunk := proc.stdout.read(1600):
                power = sum(v*v for v, in struct.iter_unpack("<h", chunk))/(len(chunk)//2)
                writer.writerow([k/10, round(10*math.log10(max(power/32768**2, 1e-12)), 2)])
                k += 1
            if proc.wait():
                raise ValueError("Audio decode failed")
    else:
        (out/"audio.csv").unlink(missing_ok=True)
    report = dict(frames=len(scores), dimensions=[video["width"], video["height"]],
                  avg_fps=video["avg_frame_rate"], audio=audio, threshold=threshold,
                  candidate_cuts=cuts, sections=sections,
                  warning="Review flash, fast movement and dissolve boundaries visually. No preferences inferred.")
    (out/"study.json").write_text(json.dumps(report, indent=2))
    return report


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("media")
    p.add_argument("output")
    args = p.parse_args()
    print(json.dumps(study(args.media, args.output))[:900])

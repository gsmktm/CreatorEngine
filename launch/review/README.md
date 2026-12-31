# Flying carriage • full comparison

[Download Carriage.mp4 and the audit ZIP](https://github.com/gsmktm/CreatorEngine/actions/runs/53005638725/artifacts/18345189317) · [GitHub render](https://github.com/gsmktm/CreatorEngine/actions/runs/53005638725) · [Previous render audit](https://github.com/gsmktm/CreatorEngine/actions/runs/53003855825) · [Failure log](LESSONS.md)

Open Carriage.mp4 in the ZIP. Review the six review-*.jpg sheets in numeric order. Each pair shows the original on the left and the reconstruction on the right. audit.csv covers every presented frame. frames.csv also measures pixels in a colour range around the expected subtitle area. It does not recognize text. GitHub may require sign-in for artifacts and expires downloads. These review images and the code remain in the branch.

## What changed

| Split introduction | Storyboard | Sketch detail |
|---|---|---|
| ![Cartoon and painted team](revised-60.jpg) | ![Shot cards](revised-300.jpg) | ![Asset prompt](revised-447.jpg) |

| Close-up | Foreground column | Sketch to painting |
|---|---|---|
| ![Driver and garland](revised-1050.jpg) | ![Moving street](revised-1122.jpg) | ![Whale](revised-1280.jpg) |

| Camera push | Carriage exit | Held frame |
|---|---|---|
| ![Flying city](revised-1356.jpg) | ![Carriage](revised-1390.jpg) | ![Painting](revised-1448.jpg) |

The agent designed the [timed edit](../../equine/film.py), prepared a new illustrated sheet for the sketches and support hand, and wrote the [camera and lighting functions](../../workshop/direction.py). The [rig](../../equine/pose.py) positions body parts, rotates wheels, draws the reins and moves the garland. GitHub runs the Python compositing code and FFmpeg. Original reference frames are reserved for evaluation. The soundtrack is taken from the supplied reference for this study.

The [full rebuild](https://github.com/gsmktm/CreatorEngine/actions/runs/53004871650) produced eight intervals. A [first partial edit](https://github.com/gsmktm/CreatorEngine/actions/runs/53005239956) tested a single replacement. The final edit takes six unchanged intervals from the full rebuild and replaces the split-screen and ending. Use the [workflow notes](../../workshop/README.md#change-a-section-without-redrawing-every-frame) to adapt this to another production.

## Full timeline

The video is 1080 × 1920, 30 fps, 50.8 seconds with 48 kHz audio. The comparison checks timestamps across 1,524 pairs at 270 × 480. The 48 selected pairs support visual review. Scores below are in 8-bit image units, averaged over the named frames with the final boundary excluded. Lower brightness and colour errors indicate a closer match. Motion is adjacent-frame brightness change, including graphics and cuts. Compare each value with the source in the same row.

| Frames | Prior brightness error | New | Prior colour error | New | Source motion | Prior motion | New motion |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0–30 | 8.32 | 9.07 | 26.68 | 26.93 | 11.34 | 11.21 | 12.95 |
| 30–96 | 10.87 | 9.93 | 30.91 | 33.11 | 9.26 | 7.53 | 8.18 |
| 96–158 | 3.78 | 5.3 | 29.37 | 28.34 | 9.64 | 11.17 | 11.72 |
| 158–250 | 6.29 | 3.54 | 9.82 | 5.66 | 1.68 | 2.07 | 1.96 |
| 250–334 | 5.61 | 9.63 | 24.31 | 21.63 | 1.6 | 1.63 | 2.18 |
| 334–463 | 4.74 | 5.57 | 29.76 | 16.48 | 1.27 | 1.19 | 1.61 |
| 463–649 | 12.45 | 2.99 | 20.35 | 13.37 | 0.78 | 0.54 | 0.57 |
| 649–812 | 23.29 | 8.68 | 35.55 | 21.2 | 5.45 | 3.08 | 3.18 |
| 812–923 | 3.92 | 4.05 | 34.59 | 28.48 | 9.28 | 3.75 | 6.81 |
| 923–1010 | 4.36 | 3.82 | 36.04 | 29.78 | 8.56 | 3.97 | 6.45 |
| 1010–1081 | 6.45 | 2.55 | 38.6 | 38.9 | 11.27 | 8.2 | 12.84 |
| 1081–1185 | 45.3 | 4.2 | 46.81 | 19.9 | 11.52 | 13.42 | 10.07 |
| 1185–1235 | 30.09 | 4.23 | 37.32 | 30.47 | 12.31 | 10.51 | 6.34 |
| 1235–1314 | 18.79 | 14.2 | 37.79 | 27.12 | 2.79 | 4.48 | 3.55 |
| 1314–1390 | 10.89 | 15.76 | 35.97 | 31.69 | 12.26 | 3.24 | 6.49 |
| 1390–1450 | 13.15 | 16.48 | 32.21 | 30.73 | 8.98 | 8.15 | 4.24 |
| 1450–1524 | 4.97 | 5.17 | 26.69 | 21.5 | 1.54 | 1.42 | 0.56 |

The per-frame averages below weight the displayed interval means by their frame counts. Small rounding differences are possible.

- Brightness error changed from 13.08 to 6.81.
- Colour error changed from 30.91 to 23.13.
- Spatial motion error changed from 5.98 to 5.82.

## Remaining differences

The horse artwork, phase of the paired strides, carriage proportions, painted scenery and title lettering still differ. The initial camera move is more active than the reference. The whale and hand sequence still lacks the original's full movement and incidental props. Motion scores cannot establish convincing weight, correct anatomy, precise sound sync or exact art direction. Review the full-speed render before using this as a creative benchmark. The [transfer guide](../../workshop/README.md) explains how to reuse camera and comparison code with new assets.

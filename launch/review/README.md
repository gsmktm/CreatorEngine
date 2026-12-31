# Flying carriage • full study

[Download the film and comparison files](https://github.com/gsmktm/CreatorEngine/actions/runs/53002504051/artifacts/18344498268) · [Verified GitHub run](https://github.com/gsmktm/CreatorEngine/actions/runs/53002504051) · [Production lessons](LESSONS.md)

The ZIP includes Carriage.mp4, a side-by-side opening sheet and frames.csv for all 1,524 frames. The render is 1080 × 1920 at 30 fps for 50.8 seconds. The soundtrack is the supplied reference audio. The artwork, rig, illustrative interface and text were built separately. The output is a study for review.

| Opening | Driver | Storyboard |
|---|---|---|
| ![Horses](full-0.jpg) | ![Grip](full-143.jpg) | ![Panels](full-300.jpg) |

| Follow-through | Parallax | Flying city |
|---|---|---|
| ![Flower strand](full-1050.jpg) | ![Columns](full-1122.jpg) | ![Whale](full-1320.jpg) |

## Measured timing

Mean absolute grayscale change between adjacent 270 × 480 frames. Rows use inclusive start and exclusive end. The across-frame metric includes camera changes and graphics.

| Range | Source | [First opening](https://github.com/gsmktm/CreatorEngine/actions/runs/52967795666) | Full study |
|---|---:|---:|---:|
| 0–30 | 11.34 | 11.61 | 11.21 |
| 30–96 | 9.26 | 6.25 | 7.53 |
| 96–158 | 9.64 | 9.78 | 11.17 |
| 158–1524 | 5.62 | — | 4.06 |

The comparison section still moves less than the source. The driver move is stronger. The ending uses an independently drawn frame without the reference hand. The illustrated gait is an approximation. See the [scene code](../../equine/film.py), [rig](../../equine/pose.py) and [shared workshop](../../workshop/README.md).

The download uses GitHub Actions retention and may require sign-in. The code, assets, review frames and error log remain in this branch.

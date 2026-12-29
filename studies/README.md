# Reference evidence • First four clips

These are measurements of the user's uploaded copies. No source frames are stored. The [CSV](observations.csv) contains two independent passes, so filter by both reference and sample_hz before doing time-series analysis. The cloud video tool returned 64 × 114 RGB thumbnails. Timestamps are on its research sampling grid. A grid point is not guaranteed to be a unique source frame.

| ID | Duration in seconds | 4 Hz overview | 30 Hz selected interval | What to check |
|---|---:|---:|---|---|
| motion | 50.92 | 204 | 36–39 | Near columns pass over the subject while the city drifts. The comparison changes near 36.03 s. |
| gallery | 42.17 | 169 | 12–15 | The artwork settles, then enlarges. At 14.0 s about 1.9% of pixels are bright. At 14.5 s it is 9.2%. Both framing and light can explain this. |
| fastener | 40.20 | 161 | 19–22 | Hands act on the garment under two practical lights. The strongest sampled change at 21.53 s coincides with the pale page entering. |
| money | 26.17 | 105 | 4–6 | The colour accent stays on the coins against muted surroundings. There is a large image change at 5.77 s. |

Luma uses 0.2126 R + 0.7152 G + 0.0722 B in display RGB, without linearization. SD is spatial standard deviation. Red minus blue is a channel difference, not colour temperature. Delta averages absolute channel changes divided by 255. Blank deltas indicate a break between one-second requests. The first sample of each pass has no preceding sample. Bright pixels exceed 190 luma, with a normalized centroid from the top left when present. Sampling rates have different intervals. Do not compare their deltas directly.

## Transfer experiment

[Tracked motion](parallax.json) uses separate 216 × 384 samples from the lower comparison panel. Each ROI is left, top, width and height. The first patch is matched by normalized correlation within 12 pixels of the previous accepted point. Values below 0.72 are marked missing. Repeated patterns can match incorrectly. At sample 7 the near feature wanders vertically. Use the uninterrupted initial 0.20 s before that drift. The pillar moves from x=36 to 80 while the rear building moves from 110 to 121. This gives 44/11 = 4 for relative horizontal travel. It does not determine physical distances or a camera lens.

The science project explicitly requests that ratio on projected ridges. No historical palette, text, city or reference pixels were used. The scene uses the gallery's idea of a change in light directing attention, the fastener video's action-first explanation, and the money clip's isolated colour accent. These are creative interpretations. The test checks occlusion and motion, not scientific accuracy or equal subjective quality.

For a new cloud file use `node track.mjs media/input.mp4 36.3 0.8 216 384 18,210,36,30 12` with bounds chosen from that file. FFmpeg and the cloud sampling tool may round timestamps differently. Track high-contrast details on separate planes. Confirm against the source, stop at a cut or occlusion, and retain misses.

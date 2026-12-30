# Study a source and transfer a technique

Use the per-source JSON to inspect measured action. Pictures, text and sound share the original presentation clock. Keep the four creative studies independent. Choose a technique at shot level or promote a reviewed choice to the project.

| Source | Visual evidence | Reusable staging decision |
|---|---|---|
| Carriage, 34.5 s | The garland hangs between points on the green body. In the moving comparison its centre continues to travel. The lime caption stays legible over the harness. | Animate the body first, constrain the garland endpoints to it, then animate the interior points with lag. Put explanatory type in screen space. Inspect the stop and rebound with the camera locked. |
| Gallery, 16.6 s | White sans lettering sits on opposite sides inside the illuminated frame. The first word remains while the second becomes readable. | Stage each stressed idea at a distinct location on the artwork. Preserve dwell across the next entrance. Test contrast where the gallery light is brightest. |
| Fastener, 29 s | Three strips and a dark nameplate have distinct type sizes and edges. Their projected size falls together as the view opens up for the boot. | Compose paper, type and shadow as one object. Reframe the group to reveal the next object. A subtitle overlay cannot reproduce the same spatial relationship. |
| Money, 13 s | The upper fingers move closer to the question mark and the receiving palm lifts. The symbol gains definition between them. | Anchor the substitution between two independently posed hands. Preserve the gap through the emphasis. Decide explicitly when contact serves the story. |

## Reproduce the analysis

The workflow installs PyAV, OpenCV, NumPy and the English Tesseract engine. Each cloud job reads one original MP4 in references/. For another source use the same program with its file path. Extend the matrix for a new set. Keep results under the source's name. English OCR data and thresholds are explicit choices for these examples.

Each artifact contains frames.jsonl, type-runs.json and summary.json. Frame rows include original PTS, time base, seconds, movement estimates, OCR words and bounding boxes at decoded resolution, audio RMS and spectral change. Transient candidates use 5 ms bins in mono audio at 24 kHz. Texture tracking uses 360-pixel-wide frames and gives coordinates in that space. OCR uses native grayscale frames, including uncertain scenes. A minimum word confidence of 45 and four consecutive matches admit stable type runs. A dropout splits the run. Stylized, small or obscured text often needs visual inspection. The end of a run is exclusive. Font identity, exact kerning, a speaker's intention and the source of a mixed sound require separate evidence.

## Apply a choice in a different project

1. Specify the spoken idea, visible action, emotional emphasis and intended viewer attention. Cite the source time interval and the property to carry over.
2. Allocate separate tracks for subject poses, contacts, props, camera, lights, type and sound. Specify coordinate space, parent and timing relation. For a handoff identify who supports the weight before and after release. For a paper reveal specify masking, baseline, shadow and readable duration.
3. Align the reference and proposed action by event anchors. Compare shape of the movement curve, delay until secondary movement settles, maximum contact error, text position relative to its parent, dwell, and audible transient relative to the visible event. Choose tolerances appropriate to the shot.
4. Review the actual exported action at normal speed, muted and with camera motion removed. Save corrections at the requested scope. Keep this evidence attached to the decision when a new agent takes over.

## Native results

| Source | Decoded pictures | Picture end, seconds | Frames with motion estimates | Stable OCR runs |
|---|---:|---:|---:|---:|
| carriage | 1524 | 50.8 | 1133 | 404 |
| gallery | 1265 | 42.1667 | 1159 | 94 |
| fastener | 1206 | 40.2 | 617 | 240 |
| money | 785 | 26.1667 | 390 | 72 |

The carriage container was reported at 50.921 s by the upload viewer. Its decoded picture ends at 50.800 s. The report uses the video stream clock. Four thousand seven hundred eighty decoded pictures have an individual observation row. A motion fit requires enough consistent features. Repetitions and false positives contribute to OCR counts.

The gallery word “Pastel” was tracked from 24.667 through 25.467 s, initially at x 45, y 553, width 160, height 64 native pixels. Estimated speech for the matching word spans 24.42–24.90 s. The stable label appears about 0.25 s after estimated speech onset and persists for about 0.57 s after its end. A recognition dropout or an animated entrance can shift the apparent onset.

In the fastener clip, a stable word on the boot strip appears around 28.60 s. The recognizer places spoken “boots” at 29.32–29.56 s. Showing the phrase in advance gives the incoming object a verbal context. At 29.77 s the mixed audio has a strong spectral rise close to the estimated start of the spoken year at 29.82 s. The measurement alone cannot identify the sound source.

In the carriage, the lower caption refers to the flowers while the garland moves. Around 34.70 s the camera estimate is close to stationary while about 18% of accepted features move independently. The spoken flower reference is estimated at 34.68–34.84 s. Use the local landmark traces for specific objects.

In the money source the mixed track contains a transient candidate at 13.005 s while the question mark is visible between the hands. Sparse lettering gives OCR few anchors in this shot. Both speech passes returned zero words. Keep its spoken alignment unresolved. Silence cannot be inferred from an empty transcript.

[Original-frame workflow](https://github.com/gsmktm/CreatorEngine/actions/runs/52692846332) · [Speech timing workflow](https://github.com/gsmktm/CreatorEngine/actions/runs/52693370244)

The per-frame reports, type runs, speech estimates and selected native landmark traces belong under [studies/native](studies/native). Read landmark coordinates only while valid is True. Round-trip error catches some mismatches. Stable background texture can still capture a track meant for a moving feature.

## Local measurements for animation planning

In the money shot from 13.000 to 13.767 s, the upper finger landmark moved 54.3 native pixels downward while the palm landmark moved 53.6 upward. Their vertical gap contracted by about 108 px. The mark in the gap moved 26.5 px downward. Design three trajectories and compare the hand separation over time.

In the gallery at 16.600–17.567 s, the lamp and frame landmarks shifted about three pixels vertically. The tracked right-label feature shifted about thirteen. Inspect its entrance in artwork coordinates. In the fastener shot at 29.000–29.933 s, the boot-rim feature rose about 331 px. The plaque and paper tracks lost confidence at 29.4 s. In the carriage detail, only the first two garland observations passed round-trip tracking. Use the earlier carriage roof measurements for body movement and manually mark the garland before fitting a secondary swing.

[Verified archive job](https://github.com/gsmktm/CreatorEngine/actions/runs/52693725042). The archived carriage transcript came from the successful first PCM speech run, 52693180678. The remaining three came from 52693370244. Future archive runs read both workflow identifiers from analysis/archive-runs.json.

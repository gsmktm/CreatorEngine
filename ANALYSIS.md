# Study before production

Both films were rejected. The Eight Ten moved the viewer past still objects but often failed to animate the event itself. Keep both as engineering fixtures only. Do not inherit either narrator, typography system, colour grade or recurring transition. No creative approval has been given.

## What the next agent must study

| Evidence | Visible or audible event | Failure in the umbrella cut | Required evidence before attempting a full edit |
|---|---|---|---|
| Carriage 36.30–37.30 | The near column passes the horses while distant architecture moves slowly. One continuous camera move changes who hides whom. The earlier tracking pass measured about 4× relative travel over 0.2 seconds. | A foreground strip moved but the subject had no gait or articulated motion. | Track foreground, subject and background separately. Label contacts, secondary movement and the frames where each object disappears and reappears. Check the action with camera movement removed. |
| Coins 4.8–5.8 | A finger touches individual coloured coins in an open palm while the voice explains the shortfall. Muted clothes leave the small objects readable. | Isolating red fabric conveyed identity. The actual loan occurred off screen. | Mark anticipation, contact, exchange, release and settled pose. Attach object motion to the correct hand throughout the exchange. Use the mute test to check if the transaction is clear. |
| Fastener 19–22 | Two hands work against a garment under two pools of light. Around 21.5 seconds focus softens before the paper transition. | A tag appeared already in a fixed grip. Neither the discovery nor the release was staged. | Block independent hand poses, grip, fastener travel, local fabric response, shadows, focus transition and paper entry against the narration. |
| Gallery 14–15 | The light and canvas grow together while the dark margins narrow. At 14.0 and 14.5 seconds the previously measured bright area rose from about 1.9% to 9.2%. | A background blur left a mostly static note in front. | Separate light intensity, illuminated area, frame perspective and subject scale. Compare edges and highlights at equal subject size. |

## Review procedure

1. Build a continuous shot log for each source. Use timecodes and separate observed events from interpretation. Inspect fast actions at normal speed and step through anticipation, contact and release. Record missing or indistinct evidence. Do not infer fonts from tiny samples.
2. For each cut, record outgoing motion, incoming motion, screen direction, whether sound leads or trails the picture, and the reason for the edit. Mark spoken stresses, pauses, music accents, silence and Foley. For type, measure baseline, bounding box, letter spacing, weight, contrast, reveal order, dwell and exit. Keep unknown font identities unknown.
3. For a new script each verb needs a visible event or a documented deliberate omission. Select only relevant reference techniques. Specify the rig, prop contacts and actual intermediate poses. A pan over a painted pedestrian does not implement walking. Review voice independently before locking timings.
4. Compare the difficult passage with its source at the same display size, once muted, once with sound and once with camera movement disabled. Only proceed to a full edit after the creator accepts the direction. Record exact rejected and accepted properties separately.

## Reproducible motion check

On a permitted cloud machine with the original file, run `python analysis/movement.py source.mp4 new-report.jsonl` using the dependencies in the movement workflow. It decodes sequentially, tracks features forward and backward, rejects inconsistent tracks, estimates dominant scale, rotation and translation and reports points that depart by over two pixels at 360 pixels wide. Inspect cuts separately. Motion blur, parallax, lighting, poor texture and foreground dominance can all mislead it. Unknown means insufficient evidence.

[Controlled test](https://github.com/gsmktm/CreatorEngine/actions/runs/52552688699) measured 0% residual tracks on zoom alone and 24.1% after an independent moving patch was added. This is a synthetic validation only. It is not a threshold for artistic quality.

## Sample evidence

The cloud video tool returned 4,780 RGB samples at 32 × 57 on a requested 30 Hz grid. Each CSV contains the sequential index, approximate seconds from index / 30, mean display luma, fraction above luma 190 and mean absolute channel change in 8-bit units. First delta is blank. Luma uses Rec.709 weights on display RGB. Times are approximate, especially for the carriage source which returned 1,524 samples over 50.92 s, about four fewer than nominal. These are not verified presentation timestamps. Source images are excluded.

| File | Samples | Four strongest changes, approximate seconds | Inspection of adjacent thumbnails |
|---|---:|---|---|
| [money](analysis/money.csv) | 785 | 14.77, 20.37, 21.17, 5.77 | Pale type to green pattern, figure to graphic, cards to dark room, hands to pale field. |
| [fastener](analysis/fastener.csv) | 1206 | 21.53, 8.17, 31.33, 34.87 | Garment to page, desk to paper, paper to pinned clippings, clippings to wood. |
| [gallery](analysis/gallery.csv) | 1265 | 20.17, 28.67, 33.90, 33.93 | Curtains to white, art to green grid, then two adjacent samples of the same bright transition. Count those together. |
| [carriage](analysis/carriage.csv) | 1524 | 49.27, 36.03, 24.67, 5.33 | End graphic to blue, new column comparison, background replacement, then the dark instructional layout. Exclude interface changes when studying story pace. |

Outstanding work includes full-resolution motion analysis, exact shot boundaries, complete dialogue and audio alignment, typography measurements and pose-by-pose interpretation. A thumbnail series cannot establish these. No new film authorized by this study.

# Reference timing review

Open these results directly. No runner or installation is required to read them.

| Study | Native frames | Candidate word matches | Speech |
|---|---:|---:|---|
| [carriage](carriage.review.json) | 1524 | 79 | machine |
| [money](money.review.json) | 785 | 0 | unavailable |
| [gallery](gallery.review.json) | 1265 | 9 | machine |
| [fastener](fastener.review.json) | 1206 | 20 | machine |

Generated with [review.mjs](../../direction/review.mjs) in a cloud JS runtime from [the original measurement job](https://github.com/gsmktm/CreatorEngine/actions/runs/52692846332) and the repository's [speech records](../../studies/native). This pass used the compressed timing exports. Every frame contributes to one window. Archive windows are one second bins, so a bin edge is never evidence for a cut. Fresh sources use candidate shot boundaries and a midshot 3×3 lighting grid.

## How to use the evidence

In carriage, inspect frames 1039–1050. OCR tracks “flowers” from 34.633 s. The estimated spoken start is 34.680 s. An amplitude rise lands 2 ms after the visible entry. Listen before assigning a sound effect. Across 34–35 s the estimated scale multiplies to 1.005 over 29 pairs. A push-in alone would miss the local movement. Track the rail separately from the hanging decoration and inspect their relative motion after the carriage changes direction. The [landmarks](../../studies/native/carriage/landmarks.csv) contain rejected tracks. Reacquire those points before relying on them for contact or swing.

For a different subject choose only the relevant relationship. For example, a tag on a closing case can continue moving after the case stops. Derive its attachment and timing from that project's geometry. Keep the reference palette, props, lettering and voice out unless specifically selected.

- entry_ms is visual start minus speech start. Negative values indicate an early visual. hold_after_speech_ms measures the visible tail. Boxes are native x, y, width and height at the first and last detected frames.
- Pairing is one to one by normalized word within 500 ms, with speech confidence at least 0.6 and a minimum of two characters. Recognition can fragment a word or confuse repeated text. Verify against frames and audio.
- nearby_rise_ms is the nearest amplitude rise within 150 ms relative to visible entry. A rise can be speech, music or an effect. A null field means unknown. Missing speech in money requires listening or a supplied transcript.
- pairs counts usable within-window motion estimates. scale is withheld for incomplete coverage. Local motion and scale are image measurements. Only infer camera movement after comparing background anchors.
- [Worked transfer](transfer.json) binds [two choices](../../direction/example.json) to an unrelated 150-frame plan with 48 kHz cues. It contains no rendered media. This export identifies sources by their Git blob IDs. The Actions compiler separately hashes raw measurement rows with SHA-256.

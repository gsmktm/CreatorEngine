# A ten-second editorial comparison

The question here is whether a fresh script can carry the same four editorial beats as the opening of Fastener. This is a hand-directed benchmark with its own workflow. The Production JSON renderer does not construct these shots. A new topic still needs an agent to design the action, source artwork and write scene logic.

[Download both MP4s and frame data](https://github.com/gsmktm/CreatorEngine/actions/runs/53308572012/artifacts/18470366414) · [Run log](https://github.com/gsmktm/CreatorEngine/actions/runs/53308572012) · [Source](../../editorial)

![Twenty output samples](frames.jpg)

Measured in the first ten seconds. Luma differences are 8-bit values. Local change peaks are frame indices within five frames of each planned cut.

    source integrated -14.28 true_peak -0.81 mean luma change 5.52 strongest local changes [76, 143, 245] near still 129
    render integrated -14.41 true_peak -1.49 mean luma change 5.22 strongest local changes [76, 143, 245] near still 1

## How to inspect it

Open proof.mp4 first. In compare.mp4 the supplied reference is on the left, the new experiment on the right. Both views share only the new mix. The standalone export uses no source video or source soundtrack. frames.csv contains mean luma and absolute change from the prior frame after scaling to 144 × 256, with one row per decoded frame. This is a motion proxy affected by lighting and cuts. It cannot measure storytelling or confirm a pen is touching paper.

At a threshold of 0.25 mean luma change, 129 reference frames versus one output frame were nearly unchanged. This can reflect repeated frames in the supplied download as well as held poses. Inspect the cadence before adding camera drift. A similar average change does not imply similar movement.

## What the editor changed

| Frames at 30 fps | Source observation | New execution | Difference to judge |
|---|---|---|---|
| 0–75 | Boot lands, hand pulls, date written below | Teeth converge behind a moving slider. A pen follows four digit paths on a document. | The slider has no pulling hand. The boot is an illustrative hook, not an accurate 1851 prototype. |
| 76–142 | Open book counts through years and shuts | Perspective page turns, word emphasis and a hinged cover | The narration now emphasizes a paper design. The elapsed-year count is deliberately absent. |
| 143–244 | Rack focus into workshop, separate labels, curved banner | Background, invented workshop character, desk and machine move at different rates. Labels enter separately, focus shifts to the foreground. | The character is fictional. The banner is planar. No claim of a matched likeness or body acting. |
| 245–299 | Patent collage arrives, red year, portrait and text | New clasp illustration, year and a name strip | Fewer props, no portrait, illustrative diagram only. |

The [Fashion History Museum account](https://www.fashionhistorymuseum.com/post/zipping-down-history) informed the rewrite. The opening is a question about a precursor, not a claim that a modern boot zipper was manufactured that year.

## What can travel between channels

- stage.py has easing, overshoot, layer placement, cast shadows, focus, type and a projected page turn. Use an independent foreground when depth changes matter. Keep the pen and stroke on one coordinate path. Test the two end states of a fold as well as its middle.
- mix.py uses the existing film.audio Kokoro adapter with frame windows. It mixes a patterned score and discrete accents under speech with envelope-based ducking. Use different notes, events and line windows for new work. A line needing more than 1.38× compression fails. Even smaller changes need a listen. The score and effects are simple synthesized cues, not recorded foley.
- brief.py and movie.py are this example's script, music, art crops, timing and shots. Never carry over history colors, old labels, people or typography as channel defaults. art.png and bg.png are generated sheets with manually checked crop boundaries.
- verify.py decodes both videos. Its dimensions, rate, length, peak and loudness gates apply to this exercise. Change the target for a different brief. The three cuts are specified by hand from the source, not discovered by the renderer. Text is also hand-cued against a new recording. A word-by-word alignment score is still missing.
- To rerun, select [Editorial benchmark](https://github.com/gsmktm/CreatorEngine/actions/workflows/benchmark.yml) on main. The workflow installs dependencies and fetches the checked voice model. Download editorial-review. This separate benchmark renders all 300 frames and has no approval gate or shot cache. For standard jobs keep the Production review and cache mechanisms.

## What failed before

The earlier Objects exercise substituted a bright region for a lighting design and a drift for the subject action. A rendering test then stood in for creative evidence. For a new style, write the intended visible cause and result first. Inspect at least one difficult interaction and the transition into the next scene. If a hand, contact, camera change, or sound cue is missing, log the discrepancy even when the file passes validation.

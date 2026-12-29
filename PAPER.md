# The Eight Ten

An original fictional short. A railway clerk sees the same umbrella every week until he notices the owner's note. [Dialogue](rain/story.json) · [Artwork and motion](rain/art.py) · [Sound design](rain/score.py) · [Cloud build](.github/workflows/paper.yml)

## Decisions from the four references

| Observation from the source | How the new story uses it | What to check in motion |
|---|---|---|
| Carriage comparison, 36–39 s. A near pillar crosses the subject faster than distant scenery. | A post crosses the carriage view. Its 1,440-pixel travel is four times the 360-pixel background displacement before the separate push. Another post passes the umbrella at lost property. | Does the eye reacquire the red object after the post? The ratio is a travel cue, not an exact camera reconstruction. |
| Money, 4–6 s. A saturated object stands out among muted surroundings. | The same red umbrella appears in the seat, among dark umbrellas and out in the rain. A second colour enters for the payoff. | Can a viewer follow the object with the sound muted? |
| Zipper, 19–22 s. Hands and a paper insert make the action readable. | Six entries accumulate with six taps and a stamp. A hand carries a tag into the shot. The writing moves with the paper. | Are the words legible and do they remain attached? The hand is a cutout. The fingers are not articulated. |
| Gallery, 12–15 s. A change in framing and light brings the work forward. | The office falls out of focus, the light comes up and the camera moves in to read the message. | Can a viewer read it before the cut to rain? |

[Earlier measurements](studies/README.md) record where the timing and motion observations came from. This is an adaptation of selected techniques. No claim of exact matching or model training.

## Provenance and implementation

Two original image sheets were generated from written descriptions. The renderer separates the carriage, folded umbrella, office, pedestrian, clerk, hand, clock and register. It removes the green, creates an alternate umbrella colour and composes depth layers with shadows. The raindrops, text, moving stamp, timing, audio and assembly are code. The outdoor figure is part of a generated still. The rain and camera move. There is no generated video, recycled reference image or cloned reference voice.

The project uses [Pillow](https://github.com/python-pillow/Pillow), [NumPy](https://github.com/numpy/numpy), [SciPy](https://github.com/scipy/scipy), [FFmpeg](https://github.com/FFmpeg/FFmpeg) and [Kokoro ONNX](https://github.com/thewh1teagle/kokoro-onnx) with the George voice. [Google Fonts](https://github.com/google/fonts) provides Anton for the register heading and stamp, Special Elite for the register and Caveat for handwriting. Font identities are checked against the Git hashes in the script. Dialogue is available separately in the subtitle file. No always-on caption bar.

The film uses a dedicated drawing module and score. The scheduler benchmarks shots before assigning pieces to four workers. The integration check edits the register and requires a changed movie digest while reusing the other seven shots. This is a development fixture. To adapt it, write a new sequence of actions and choose new artwork and sound cues. Do not swap unrelated lines into these eight scenes or make this film the channel default.

## Viewer's cue sheet

| Seconds | Shot ID | Voice | Picture and sound |
|---|---|---|---|
| 0.00–4.53 | seat | Every Monday, someone left this red umbrella on the train. | Post crosses the red fabric and clears the hook |
| 4.53–6.70 | clock | Always the eight ten. | Clock ticks and moving second hand |
| 6.70–9.93 | shelf | By Friday, someone else had claimed it. | Service bell over the umbrella rack |
| 9.93–13.63 | book | After six weeks, Arthur stopped writing it down. | Six entries and a rubber stamp |
| 13.63–17.20 | clerk | Then he spotted a tag tucked under the strap. | Tag enters over the clerk |
| 17.20–21.63 | note | Caught in the rain? Take me. Bring me back on Monday. | Held note and handwritten red emphasis |
| 21.63–25.20 | rain | That Friday, Arthur lent it to a stranger. | Rain grows louder as the woman appears |
| 25.20–30.20 | return | On Monday, she brought it back. And left a spare. | Second umbrella arrives with its own contact sound |

These times refer to this specific build. Regenerate them from Timeline.json if dialogue changes. Observed choices become explicit scene code, reusable functions and project notes. They do not alter a model's weights.

## Review files

The master is The-Eight-Ten.mp4. Storyboard.jpg shows one selected frame per shot. Motion.jpg adds three positions per shot. Read down a column to inspect the opening, middle and late action. For playback check the sweep past the umbrella, the movement of the clerk's hand and the pause before the spare. QA.json measures the export. It cannot determine artistic quality.

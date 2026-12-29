# From a topic to an edit

## For the creator

Give the agent the [project instructions](AGENTS.md) once. Start with any idea. For example,

> Explain why night trains sway. Use only the tracking movement from my first example and only the text timing from the second. Keep the sound from the station clip. Show me the opening and one frame from each scene before finishing.

Your answer can change any one of those choices. Give feedback using something you can see or hear, such as “the title hides the train” or “keep the station sound until she starts talking”. The agent locates the frames. You can change one shot without adopting that change across your channel.

## For the agent

Use one pinned engine revision across projects. Give each creator or channel its own job folder, asset list, approvals and feedback. Clone only the starter data when adding a channel. A shared technique can be used on its own. A title, character, palette, texture or lighting treatment requires its own selection.

1. Research a requested topic using dated sources. If asked for trends, separate observed changes from speculation. Write an original script with the intended audience and language in mind. Save sources next to factual lines.
2. Break the script at changes of meaning. For each line write what the audience will see change, when that change should become clear, and what carries into the next cut. Identify missing assets or capabilities now. Define a camera path, anchors, typography, light and sound cues only as needed. Use reference measurements as evidence. Never feed a reference frame back into the output as substitute artwork.
3. Select the appropriate tools below. Preflight the most failure-prone interval, including joints or occlusions and frames on both sides of a cut. In review mode send the requested evidence, store the revision and wait. In automatic mode still run technical and visual checks.
4. Listen for words covered by effects and inspect the actual exported frames. Verify the first, middle and last frame of every important action against the script. Keep the asset list, decision and fix under the narrowest requested scope. Save a short handoff. Never generalize a rejected or unreviewed look.

## Choose an execution path

| Material | Tool | Limits |
|---|---|---|
| Reference movie | study.py and the [study notes](studies/README.md) | Timing and motion measurements require interpretation |
| Independent foreground and background, generated graphics | studio.py with [layered artwork](LAYERS.md) | Planar depth cannot reveal missing surfaces |
| Documentary, original sound, generated inserts, captions | cut.py | Hard cuts, centre crop, optional selectable subtitles |
| Original narrated science demonstration | film/ and [episode notes](EPISODE.md) | Custom composition for eight scenes |
| A new effect, character rig or camera technique | Develop a separate adapter and regression fixture | No silent fallback to the closest demo |

## Mixed footage workflow

Use a permitted cloud workspace with Python 3.12, FFmpeg, ffprobe, Pillow, NumPy and DejaVu fonts. Start from [this example](projects/edit.example.json). It uses synthetic inputs created by [the integration test](test_cut.py). Replace those file names and origins with real media under media/ before using the recipe separately.

```sh
python3 cut.py edit.json stills --out out/channel/episode
python3 cut.py edit.json preview --out out/channel/episode
python3 cut.py edit.json final --out out/channel/episode --approved REVIEWED_REVISION
```

Each clip has a unique id and a length in frames at 30 fps. A file clip uses start in 30 fps units from the beginning of the source. original_audio defaults off. Specify a visual object instead for generated shots. It takes the same fields as a studio shot except id and frames. For accurate composition, prepare a custom crop before editing footage where centre crop would cut off a subject.

A track has a role, a file, an origin, a start frame on the output timeline and linear gain from 0 through 3. Set enabled to false to mute it. Voice, effects, ambience and score use explicit gains. This editor limits peaks. The science demonstration separately synthesizes and ducks music. Place original dialogue on its own clip when narration must stop. Subtitle triples use inclusive start, exclusive end and text. Enable captions for an SRT file and a selectable MP4 subtitle track. Check whether your player displays subtitles. The science demonstration also draws captions into the video.

Stills are full-size midpoints. Motion previews use one third of the output dimensions. Choose portrait, landscape or square. The approval ID covers settings, source fingerprints and renderer build. Changing any active material requires a new review in review mode. Automatic mode allows final without that ID. Never switch to automatic to clear a failed approval.

Reuse the same output directory on a persistent cloud worker. Keep its picture folder. Audio and subtitle changes reuse matching picture segments. A changed visual invalidates its own clip. Final assembly still runs. A new machine with no restored cache encodes everything. Split long material into chapters, check continuity at the joins and measure runtime before committing to a deadline. A full 15-minute episode has not been benchmarked.

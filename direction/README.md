# Direct a new project

Copy [the pinned caller](../examples/channel-study.yml) to the channel repository under .github/workflows/channel-study.yml. The agent owns the brief and file setup. Start with the channel's new evidence. Name source files references/a.mp4, references/b.mp4 and so on. Use short letters, digits, underscores or hyphens. A source can supply only one property. Keep every project's selection local.

First pass example:

```json
{"project":"my-channel","study_only":true,"sources":["a","b"]}
```

Run the reusable direction workflow from the channel's caller. It analyzes the named files independently of the four archived films. Download the direction artifact. Inspect the source, activity peaks, OCR, movement and sound energy together. An activity peak may be an entrance or a flash. For text-only or still references record the creator's guidance manually in the shot direction. The native analyzer expects video plus audio and English OCR. Word alignment needs a separate speech pass.

For planning, adapt [example.json](example.json) to the new script. Remove study_only. Use zero or more choices and apply their IDs at shot level. Keep unrelated shots independent. Disable an element with a meaningful direction such as "silence during the reveal". If the channel has already stored its measurement folders, run `node direction/run.mjs brief.json saved-measurements output` from the engine checkout. It reads either the compressed archive or fresh measurements. Keep each source in its own named folder. The shared workflow analyzes fresh channel files when run again.

The output direction.json has a shot timeline, script coverage, asset roles, cue placement and source measurements. Sound cues are milliseconds relative to the shot. The compiler supplies global 30 fps frame numbers and 48 kHz sample offsets for cut.py. The agent supplies the actual sound file, role, gain and origin. Save the brief, measurements and decisions with the project. The plan is an editorial handoff. The agent must still build the visual job, supply assets and evaluate the result.

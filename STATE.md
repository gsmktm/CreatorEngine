# Handoff • Reference lab 01

The owner wants original videos for many independent channels, 1080p at 30 fps, flexible reference selection and review before expensive production. Keep a portable shared engine. Preserve independent creative decisions. Never turn a reference palette into a global default.

The four sources in library.json were studied through selected frames and audio windows. Their observations are evidence notes. The original files are not part of this repository. No exhaustive measurement of those four clips has been claimed. The prior balloon comparison was a separate agent prototype. It motivates an attachment regression test. It is not output from CreatorEngine.

First test subject: an original mountain tram. Goal: check the wheel/cable joint, swing and relative plane motion, while preserving a different palette. Captions switch off on shot two. Approval is pending. See the latest Reference lab run on this branch for technical status. No production approval or merge.

Next: inspect the rendered test with the creator, gather precise feedback, then measure actual reference files when available in a cloud workspace. Test whether the same timing principles transfer to another subject. Add one new renderer only against specific shot requirements. Next engineering work includes audio mixing, measured cost profiles, persistent cache storage across workers and richer camera tracking. Do not treat these as completed features.

## Verified checkpoint

[Run 52509643597](https://github.com/gsmktm/CreatorEngine/actions/runs/52509643597) on 64a8bec passed seven tests and the end-to-end fixture. Frame count 150, cut at 90. Six sampled stills showed the joint remained connected. The two colour variants deliberately restart the movement to test a cut. They are not a continuous story. The detector originally missed the cut with a 0.12 floor. The updated 0.025 floor passed this example. Measure false positives before applying it widely. The timing and quality of real long-form videos remain unknown.

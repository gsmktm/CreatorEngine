# CreatorEngine

**Reference lab 01 • The last crossing**

An experimental shared video engine for independent projects. The first five-second test is an original cable car crossing a mountain pass. It tests whether a production can use movement from one example while choosing its own artwork and colours. All scenery and moving parts are drawn with code.

## Watch the test

[Download the verified preview and review page](https://github.com/gsmktm/CreatorEngine/actions/runs/52509643597/artifacts/18140570367) · [Test evidence](https://github.com/gsmktm/CreatorEngine/actions/runs/52509643597)

Open the [cloud test runs](https://github.com/gsmktm/CreatorEngine/actions/workflows/lab.yml), select a successful run and download **reference-lab** from Artifacts while signed in. Open **Review.html** from the extracted folder for the motion preview and ten keyframes. The MP4 is silent and one-third resolution for quick review. The stills are 1920 × 1080. Files expire after seven days. There is no need to install a renderer.

Watch the point where the wheel meets the cable, the angle of the cabin during acceleration, the movement of nearby trees relative to distant ridges, and the cut at three seconds. Shot two has captions off. Reply in plain language, for example “Keep the depth, reduce the swing in shot one, and use captions only in this episode.” Approval of this test applies only to this test.

## How the project works

- [Library](library.json) contains individual observations from four references. Each technique starts disabled. Notes on lighting, visible action and colour accents remain study material.
- [Example project](projects/demo.json) selects easing, depth and lag. Settings resolve from project to episode to shot. Lists replace earlier lists, so an empty list switches techniques off. Colours must be chosen for each shot.
- [Planning](engine.py) calculates a revision and content keys for one-second chunks. The cost scheduler assigns expensive chunks first to the least loaded bins. The current cloud check runs serially on one worker. Distribution is still a planning function.
- [Rendering](studio.py) supports a single [procedural test scene](tram.py). It exports a selected motion interval, full-size stills or a complete silent 30 fps MP4. Reusing the same cloud output folder preserves cached chunks. A fresh ephemeral runner starts empty.
- [Study](study.py) records every decoded frame's timestamp, mean RGB and thumbnail change, proposes cut candidates and reports 100 ms audio levels when sound is present. Fast moves, flashes, fades and similar shots need visual checks. RGB changes cannot identify the camera, fonts, speech or artistic intent.
- [Agent guide](AGENTS.md) and [handoff](STATE.md) define the review process. Never derive a permanent style from the subject of an example.

## Cloud operator instructions

Use Python 3.12 on Ubuntu 24.04 with ffmpeg, python3-pil and fonts-dejavu-core. See the [test workflow](.github/workflows/lab.yml). The creator can leave this section to an agent.

```sh
/usr/bin/python3 -m unittest -v
/usr/bin/python3 studio.py projects/demo.json stills
/usr/bin/python3 studio.py projects/demo.json preview --start 60 --limit 60
/usr/bin/python3 study.py media/reference.mp4 out/studies/one
```

Start and limit are in frames. Use a different study directory per source. A reference must already be accessible in the cloud workspace. Do not treat a laptop path as a cloud file. To work in a separate project repository, pin an engine commit and pass the path of a new project JSON instead of editing engine defaults. Keep footage and generated caches outside the engine.

For a reviewed final export, run `/usr/bin/python3 studio.py projects/demo.json final --approved REVISION` with the exact printed review ID after approval. Changes to the job or build invalidate the ID. Only choose automatic mode when requested. The test suite exercises final encoding with synthetic fixtures. It cannot approve a user's production. The review page builder currently targets the demo only.

## Scope of this milestone

This is a working study and review prototype. It does not yet convert arbitrary scripts into finished video. Voice generation, music, automatic research, source clip editing, multiple renderers, cross-run caching and distributed execution remain future work. The included Actions workflow tests this repository's software. Keep production workers separate from the test harness.

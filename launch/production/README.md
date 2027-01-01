# Production integration results

[Download both technical previews and the correction](https://github.com/gsmktm/CreatorEngine/actions/runs/53134856834/artifacts/18398544430) · [Reference measurements](https://github.com/gsmktm/CreatorEngine/actions/runs/53134856834/artifacts/18398724183) · [Workflow log](https://github.com/gsmktm/CreatorEngine/actions/runs/53134856834) · [Agent handoff](../HANDOFF.md)

These are short pipeline tests. The mechanical checks do not certify creative quality. Artifacts may expire or require GitHub sign-in. The code, test inputs and stills stay in the repository.

## Three-source portrait test

![Bronze, leather and oil painting](Objects.jpg)

Open Objects/preview.mp4. It contains 162 frames at 1080 × 1920 and 30 fps. The rendered imagery uses three independently generated objects, editable type, moving light, shadow and camera controls. Short synthesized accents are placed on frames 16, 70 and 124. The source edits and voices were not reproduced.

| Source | Frames scanned | Candidate intervals | Detailed frames | Camera fits | Action |
|---|---:|---:|---:|---:|---|
| Money | 785 | 41 | 43 | 33 | Watch the darker coin and intersecting fingers |
| Fastener | 1,206 | 43 | 55 | 49 | Isolate and reflect the boot. Exclude object-only frames from body tracking |
| Gallery | 1,265 | 21 | 48 | 36 | The generated picture remains too narrow and bright for a faithful match |

The integrated run scanned 3,256 frames for scene changes. Detailed analysis covered six windows containing 146 frames. See the [previous whole-film analysis](../vision/README.md) for the more expensive full passes. The targeted hand retry returned candidates in 34 Money frames and 32 Gallery frames. Finger identities and occlusions still need review.

## Selective correction

![Edited final title](Correction.jpg)

Open Correction/preview.mp4. Changing the title of the last shot reused both previous shots. The check compared decoded grayscale frames 0 through 107 byte for byte and verified a change at frame 145. Cache keys account for the outgoing shot when a dissolve depends on it.

## Independent horizontal job

![Two-link percussion test](Rhythm.jpg)

Rhythm/preview.mp4 and Rhythm/final.mp4 exercise a 72-frame procedural arm striking a target on frames 17 and 46. The tests checked reach and sound energy in both contact windows and rejected an unreachable target. The workflow exercised a synthetic approval on its own fixture and refused stale and unrelated revisions. The [pinned caller check](https://github.com/gsmktm/CreatorEngine/actions/runs/53134908988) independently executed this no-reference job from the same repository. An external agent or repository has not been tested.

## Remaining limits

The [joint replay](https://github.com/gsmktm/CreatorEngine/actions/runs/53134212862) used all 141 previously measured tracks and constrained elbow corrections. Money improved from 13 to 18 qualifying tracks out of 50. Fastener moved from 8 to 16 out of 54. Gallery stayed at 4 of 37. No peak tip error increased beyond the test tolerance of 0.01 analysis pixels. Only 38 tracks met the five-pixel criterion. This measures fit to estimated points. The motions remain drafts.

The current renderer has a limited layer vocabulary and a mono audio mix. An agent must choose shots, verify assets and judge motion and sound. Review the [production guide](../PRODUCTION.md) before attempting a new style.

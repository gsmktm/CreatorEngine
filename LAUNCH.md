# Launch a reference study

For the main branch, start with [Production](launch/PRODUCTION.md) and choose study. The earlier speech, OCR and direction workflows described below are still available separately.

[Open the four saved studies](launch/ready/README.md) for immediate inspection. To run an existing study again, use [the archive request](launch/archived.json) as launch/request.json. Archive mode resolves names in the engine's own stored studies only. For new sources use mode "fresh" or omit mode. The workflow validates the request, assigns one matrix job per source (up to eight concurrently), then assembles measurements and review files. Set require_speech true to block on missing words during fresh analysis. Otherwise an unavailable transcript is flagged. Never use another source's transcript.

On launch/v1 or dev/reference-lab commit each source as references/NAME.mp4 and list its stem in [launch/request.json](launch/request.json). The agent handles this setup. A change to the request launches [Study and plan](.github/workflows/direction.yml). Change an optional request_id to repeat. For a separate channel use [the pinned caller](examples/channel-study.yml).

1. Replace the entire sample request for each new project. The sample expected_frames values belong only to those four exact files. For a quick start see [the channel brief](direction/README.md). The agent selects fresh, archive or a script with zero sources. Fresh jobs reuse stored measurements for unchanged sources while available. Set refresh true for an independent pass. The latest request for the same brief on a branch supersedes an older active request. Use separate brief paths for simultaneous channel projects.
2. Start with study_only true. Set speech false when transcription is unnecessary. Use language "en", "auto" or another supported Whisper code. The OCR language is English.
3. Match the workflow run to the commit. If runner_id is null and no steps have started, check the GitHub job page for scheduling or account notices. Keep the existing request. If a step fails, inspect its first error.
4. Inspect the direction artifact. Each source has measurements/segments.json for candidate shots, observations.jsonl for every picture, type-runs.json for sustained text, and speech.json when enabled. Compare the timeline folder (two-second intervals) with sheets (proposed shot boundaries). Each row contains four native frame samples. Confirm contacts, text entries and transitions in the original around those times. Check coverage.json for speech provenance. saved-exact-media identifies earlier machine timing from identical video bytes. Missing speech needs listening before planning narration. A shot boundary, OCR reading or sound transient is a candidate. Save corrections with source time and confidence.
5. The three-by-three luma grid and mean BGR values describe brightness and colour. Compare corresponding surfaces across frames. Exposure, framing and subject motion can mimic lighting changes. Track support, roll, scale and translation are image-plane estimates. For a front-facing subject of known height H, use distance = H / (2 × subject height fraction × tan(vertical field of view / 2)). Multiple lenses can match the same framing.
6. Use the [agent skill](.agents/skills/reference-direction/SKILL.md) and [example](direction/example.json) to map each script line to an action, subject, camera, light, type, sound and review cue. Run the [planner](direction/README.md) on saved measurements to avoid repeating analysis. The agent turns direction.json into artwork, shot jobs and review decisions.

## Dependencies

[Study requirements](direction/requirements.txt) install on each fresh runner. Earlier passes used PyAV for timestamps, OpenCV and NumPy for feature motion, system Tesseract for text and faster-whisper for word times. The current speech pass uses OpenAI Whisper with CPU PyTorch and the faster-whisper mono decoder. The combined workflow uses [PySceneDetect](https://github.com/Breakthrough/PySceneDetect) for adaptive cuts. Review setup logs before assuming installation succeeded. Pillow and FFmpeg support the separate editing workflow.

Python orchestrates native media libraries. OpenCV and FFmpeg handle performance-sensitive work in compiled code. JavaScript compiles editorial decisions and validates cues. Browser rendering and custom C++ modules remain project-specific choices.

## Prior implementations reviewed

- [Bipan22/Acrobic](https://github.com/Bipan22/Acrobic/blob/a70a08362dd6eac724718cdaf465a0cbc2393da0/src/acro5/qa.py) — Encoded media and colour checks
- [rastruyadaurasuruwalcreation-glitch/uc-render](https://github.com/rastruyadaurasuruwalcreation-glitch/uc-render/blob/e17c928754760dadcd0421d35d283e91ba58b9a7/core/uc/analyze/cuts.py) — Adaptive cuts, histogram confirmation and fades
- [OneBipan/STIICK](https://github.com/OneBipan/STIICK/blob/d13f40be887c4cb7253f72fe4d990a30997374bf/.github/workflows/produce.yml) — Speech timing and parallel production planning
- [OneBipan/Ro](https://github.com/OneBipan/Ro/blob/6191c3f9deb191d37e6c03d37ebb27a9728257df/studio/bw/camera.py) — Subject framing, camera distance and field of view
- [OneBipan/ucl](https://github.com/OneBipan/ucl/blob/07888d819d6fe8f42d930401875a29faf8063888/.github/workflows/reference-study.yml) — Reference intake and review sheets. The engine bundles are encrypted.

These links record design sources. The branch uses its own adapters and the upstream packages in its requirements.

# CreatorEngine

For a new spoken story, use [directed-v1](directed/README.md) inside Production. Keep the previous benchmark scripts out of the channel. The agent authors new JSON and artwork. GitHub extracts the profile, speaks the lines, estimates words, schedules layers and cuts, caches shots and exports the evidence. Inspect generated timings before relying on them. [Test A](launch/test-a/README.md) is an experiment awaiting review. Do not treat its history look as a default.

**Capability boundary.** Production is a directed renderer. The 162-frame Objects test demonstrates asset loading, timing and cache reuse. Its three product cards and synthesized cues do not demonstrate reference fidelity, narration, music or editorial quality. The [ten-second comparison](launch/editorial/README.md) tests a separate hand-authored route. Neither result establishes automatic production for a new niche or long-form readiness.

[Give this to a new agent](launch/HANDOFF.md) · **[Start a production](launch/PRODUCTION.md)** · [Run on GitHub](https://github.com/gsmktm/CreatorEngine/actions/workflows/production.yml) · [Install in another channel](examples/channel-production.yml) · [Test evidence](launch/production/README.md)

The current integration is on main. The agent directs the project and prepares assets. GitHub measures references, proposes visual layers, renders supported scenes, mixes audio and checks the export. Read [AGENTS.md](AGENTS.md) before authoring a job. Original channel decisions belong with the channel.

[Vision analysis, motion controls and generated artwork tests](launch/vision/README.md) · [Use the tools in another channel](launch/vision/GUIDE.md)

Build a new video from a topic, script or references. Each channel owns its script, art direction, assets and decisions. The shared engine provides measurement, planning, editing and review tools.

**[Detailed reference analysis](LAUNCH.md)** · [Agent instructions](AGENTS.md) · [Reference study skill](.agents/skills/reference-direction/SKILL.md)

| Stage | Agent responsibility | GitHub output |
|---|---|---|
| [Study](direction/README.md) | Select sources and identify what interests the creator in each | Native timing, movement estimates, brightness grids, typography, audio and review sheets |
| [Direct](direction/example.json) | Write a new shot for each script beat and state which techniques apply | A validated 30 fps timeline, source windows, asset roles and 48 kHz cue offsets |
| [Build](STAGING.md) | Supply art, rigs, camera, scene changes, footage and sound | [Stills or motion previews](EDITING.md) from the project job |
| [Deliver](TRANSFER.md) | Check visual continuity, text, audio and approval against the selected revision | A final render through the shared renderer |

## For another channel

Install the [study caller](examples/channel-study.yml) and [render caller](examples/channel-workflow.yml) under the channel repository's workflows. Use the same engine revision for both. Keep creative preferences scoped to one shot, video or channel as requested.

Use the optional [motion caller](examples/channel-motion.yml) for skeleton projection, camera and physics calculations. See [the technique guide](motion-tools/README.md) for channel switches, examples and integration limits.

## Verified workflow runs

- [Cached assembly and timing samples](https://github.com/gsmktm/CreatorEngine/actions/runs/52966037842) reused all four measurements. The direction artifact includes both raw proposals and edit-review spans.

- [Fresh four-source study](https://github.com/gsmktm/CreatorEngine/actions/runs/52965232739) measured 4,780 frames and transcribed 435 words using CPU Whisper. The archive is an earlier snapshot.
- [Cut evaluation](https://github.com/gsmktm/CreatorEngine/actions/runs/52965606619) checks sparse editorial landmarks within five native frames. Candidate proposals cover 32 of 33 possible scene changes. The likely-cut filter keeps 30. It also flags 15 of 32 within-scene changes. Inspect those before retiming a shot. These labels cover selected events only.
- [Motion and edit switches](https://github.com/gsmktm/CreatorEngine/actions/runs/52966038024) checks hierarchy, projection, easing, gravity, option isolation and corrections.
- [Full carriage review](launch/review/README.md) includes the film download, six frames, technical comparison and remaining visual differences.
- [Production lessons](workshop/README.md) and the [channel comparison caller](examples/channel-compare.yml) cover reusable compositing techniques and timed visual review.

## Evidence and examples

- [Four original studies](SOURCE-STUDY.md) and [saved timing reports](launch/ready/README.md)
- [Worked transfer across topics](launch/ready/transfer.json)
- [Earlier experiments and implementation notes](EXPERIMENTS.md)

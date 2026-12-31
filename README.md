# CreatorEngine

Build a new video from a topic, script or references. Each channel owns its script, art direction, assets and decisions. The shared engine provides measurement, planning, editing and review tools.

**[Start a project](LAUNCH.md)** · [Agent instructions](AGENTS.md) · [Reference study skill](.agents/skills/reference-direction/SKILL.md)

| Stage | Agent responsibility | GitHub output |
|---|---|---|
| [Study](direction/README.md) | Select sources and identify what interests the creator in each | Native timing, movement estimates, brightness grids, typography, audio and review sheets |
| [Direct](direction/example.json) | Write a new shot for each script beat and state which techniques apply | A validated 30 fps timeline, source windows, asset roles and 48 kHz cue offsets |
| [Build](STAGING.md) | Supply art, rigs, camera, scene changes, footage and sound | [Stills or motion previews](EDITING.md) from the project job |
| [Deliver](TRANSFER.md) | Check visual continuity, text, audio and approval against the selected revision | A final render through the shared renderer |

## For another channel

Install the [study caller](examples/channel-study.yml) and [render caller](examples/channel-workflow.yml) under the channel repository's workflows. Use the same engine revision for both. Keep creative preferences scoped to one shot, video or channel as requested.

## Evidence and examples

- [Four original studies](SOURCE-STUDY.md) and [saved timing reports](launch/ready/README.md)
- [Worked transfer across topics](launch/ready/transfer.json)
- [Earlier experiments and implementation notes](EXPERIMENTS.md)

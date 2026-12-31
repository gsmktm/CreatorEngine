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

## Verified workflow runs

- [Four original MP4s processed in parallel](https://github.com/gsmktm/CreatorEngine/actions/runs/52960128264). All 4,780 frames were covered. This initial run preceded the speech recovery changes. Treat the carriage transcript in that artifact as unreliable.
- [Speech recovery and planning tests](https://github.com/gsmktm/CreatorEngine/actions/runs/52960929691). The saved carriage and fastener words are machine estimates. The money reference needs manual listening.
- [Visual review sheets](https://github.com/gsmktm/CreatorEngine/actions/runs/52960801597). Compare fixed time samples with candidate shot boundaries. The output is available for the artifact retention period.

## Evidence and examples

- [Four original studies](SOURCE-STUDY.md) and [saved timing reports](launch/ready/README.md)
- [Worked transfer across topics](launch/ready/transfer.json)
- [Earlier experiments and implementation notes](EXPERIMENTS.md)

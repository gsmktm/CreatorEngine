# Start a channel job

Follow [the integrated production guide](launch/PRODUCTION.md) for new work on main. For a handoff, save the exact project path, engine pin, study results, approved transfer decisions and rejected examples, latest preview and known defects in the channel. Use the specialized workflows below when extra analysis or another renderer is needed.

The creator supplies a topic, source clips or a script and any preferences. Read the current project brief, AGENTS.md and the [direction skill](.agents/skills/reference-direction/SKILL.md). Preserve the user's last instructions across agent changes. The four studies provide optional techniques. The owner rejected both older films.

| Stage | Agent responsibility | GitHub responsibility | Evidence to save |
|---|---|---|---|
| Reference | Watch the relevant passage with sound. Choose a visible event and define what transfers. | Decode timestamps, track movement, measure text boxes and sound levels. | Source ID, in/out times, uncertain observations, chosen property |
| Direction | Write the original script or use the supplied one. For each beat specify subject, action, reason for the cut and sound anchor. | Store the project and selected revision. | Script, scene order, frame intervals, media provenance |
| Artwork | Decide what must move separately. Create or source parts, inspect joints and missing surfaces, define pivots and depth. | Check media hashes and evaluate transforms at the selected frames. | Atlas, crop rectangles, anchor map and contact intervals |
| Execution | Choose studio for visual jobs or cut for mixed visuals and sound. Supply settings and workflow inputs. | Resolve the job, render on the runner and return artifacts. | Run URL, commit SHA, editor, mode and approval revision |
| Review | Inspect frames, sound and movement against the request. Only the creator can declare creative acceptance. | Check duration, frame dimensions, contact tolerances and output integrity where supported. | Defect, affected frames, proposed fix, result, scope |

## How a fresh agent resumes

1. Read the project handoff and compare its commit with the current branch. Open the linked workflow run. A queued job has no result. Check runner assignment before changing code. For failure read the first failing step and preserve successful upstream artifacts. For an expired artifact use the stored source inputs and pinned revision.
2. Keep one channel's media, briefs and review data in its own project. When authorized, install [the caller](examples/channel-workflow.yml) in the project's .github/workflows directory. Both engine pins must identify the same revision. The engine's development branch can be ahead of the channel pin. Promote new controls only after their checks pass. A development workflow may require a branch push until it exists on the default branch.
3. Use [the controls](REFERENCE-CONTROLS.md), [layer guide](LAYERS.md), [staging](STAGING.md), [curve transfer](TRANSFER.md) and [sound editor](EDITING.md). Set the project working directory before resolving media. Validate a job through its actual editor. If a new component is required, add it to the shared implementation, include its hash in the renderer identity and test it with a second subject.
4. Start with the hardest requested action. Review staging stills at entry, contact, maximum travel, release and settle. Apply the creator's chosen preview mode. Keep pending creative decisions scoped to the project. No new user request is needed for routine engineering fixes.
5. Write the project handoff after a meaningful change. Capture the next action, the last failure, evidence and the exact creative constraints. Reuse the saved files when changing agents. Never depend on a private conversation or copy credentials into a project.

## Reusable movement contract

In a rig, angle and each anchor coordinate accept a constant, linear keys or a periodic scalar. For example `{"period":24,"phase":0.125,"values":[0,9,0,-9]}` repeats over 24 frames with a phase offset measured in cycles. Equal-spaced samples use cyclic cubic interpolation. Check for overshoot near joint limits. The angle is in degrees.

A rig's optional links array connects two named pivots with offsets in their own rotating spaces. Example:

```json
[{"left":{"part":"handle","offset":[0,0]},"right":{"part":"hook","offset":[0,0]},"length":165,"width":3,"color":"#ad7040","wind":{"period":24,"values":[0,0.1,0,-0.1]}}]
```

The solver fits a hanging polyline to a prescribed total length. Wind skews the sag. The line is drawn over the rig. Set depth ordering separately for an occluded line. It raises an error when a selected length cannot span the endpoints. Check units, offsets and pose before increasing length. This geometric constraint does not simulate collisions, individual link masses or friction. Use it for cables, hanging decorations or reins with known endpoints. The horse demonstration uses constant length for the garland and a variable span plus 1.2 pixels of slack for reins. Their attachment follows the painted driver and bridle.

## Current trial

[Horse study](equine/README.md) · [Latest combined inspection](https://github.com/gsmktm/CreatorEngine/actions/runs/52794895737). Check this run for completion. A full remake remains conditional on pose quality and coverage of the other shots. Do not carry its aesthetic into unrelated channels.

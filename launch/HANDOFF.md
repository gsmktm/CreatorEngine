# Start with a new agent

For a new spoken story, use [directed-v1](../directed/README.md) inside Production. Keep the previous benchmark scripts out of the channel. The agent authors new JSON and artwork. GitHub extracts the profile, speaks the lines, estimates words, schedules layers and cuts, caches shots and exports the evidence. Inspect generated timings before relying on them. [Test A](test-a/README.md) is an experiment awaiting review. Do not treat its history look as a default.

## Evidence needed before a full render

Use one representative passage from the **new channel**. Pick the most difficult combination of story, movement, type and sound. Write down source timecodes and what should survive the change of subject. Give each cue an observable outcome. If the user specifies no properties, inspect the whole edit and recommend the important ones.

1. Record an action and its consequence for each script beat. Specify camera, occlusion, focus and exit. For lettering, plan the first readable frame relative to the new recording. For a silent project, use visible action as the clock.
2. Check the renderer can actually do it. Use Production for its supported controls. For custom composites see [the editorial experiment](editorial/README.md). It requires authored code. Fill missing capabilities before spending a full render. Keep channel artwork and styling separate.
3. Compare the decoded result against the reference on the same clock. Listen for intelligibility, repeated effects and clipped endings. Inspect the hardest transition at frame scale. Report observed differences, unmeasured claims and any reference media in the output. Show the result for approval unless the user has waived review.
4. Keep the smallest transferable fix, its test and limitations. A passing technical run establishes only the checks actually performed.

Send this message alongside the new project's topic, script or reference. Authorize the agent using your GitHub connection. Keep token values out of chat, source files and artifacts.

> Use https://github.com/gsmktm/CreatorEngine on main as the shared engine. Read AGENTS.md, launch/PRODUCTION.md and the reference-direction skill. Set up and operate the workflow in my channel repository. Use my current references and instructions to select the creative approach. A reference can supply one property. The old examples are test cases. Identify important motion, light, edits, text and sound cues. Tell me what is uncertain. Plan each beat, choose the appropriate renderer, prepare original assets and use GitHub for analysis, previews and checks. Save the job and handoff with the channel. Show me a preview before final delivery unless I request another review mode. Report defects honestly and fix the affected shots.

## What to leave for the next agent

Save a short record with the channel name and scope, input media paths, source timestamps, selected and excluded properties, script revision, visual plan, settings, asset provenance, engine pin, test results, links to the last successful run, review status and next correction. Preserve the exact approved revision if applicable. Keep private credentials and exported agent memory out of this record.

## Pick a route by the shot

| What has to move | Starting point | First check |
|---|---|---|
| Several flat elements at different depths | Production layers | Look for exposed holes and foreground collisions |
| A jointed subject | Stage rig with custom pivots | Check contact, anatomy and occlusion across the most difficult pose |
| Hand or object crossing | Reference crops and tracked points | Review both sides of contact and stop a bad track |
| Real clips, interviews or recorded performances | [Footage editor](../EDITING.md) | Confirm source time, audio handles and narration mix |
| A new perspective revealing unseen surfaces | New views or a dedicated renderer | Confirm silhouette and visibility from both ends of the move |

Do not describe a capability as tested merely because a dependency is installed. If a project needs a new adapter, build a small independent test and document its limits before relying on it.

# Working with CreatorEngine

For a new spoken story, use [directed-v1](directed/README.md) inside Production. Keep the previous benchmark scripts out of the channel. The agent authors new JSON and artwork. GitHub extracts the profile, speaks the lines, estimates words, schedules layers and cuts, caches shots and exports the evidence. Inspect generated timings before relying on them. [Test A](launch/test-a/README.md) is an experiment awaiting review. Do not treat its history look as a default.

Start with the [editorial evidence check](launch/HANDOFF.md). Keep technical checks separate from creative claims. The [custom editorial route](launch/editorial/README.md) has different capabilities from Production.

Current entry point on main: [Production](launch/PRODUCTION.md). Use the [channel caller](examples/channel-production.yml) for independent projects. Read [the test results and open issues](launch/production/README.md). The agent owns setup and debugging. Do not ask the creator to paste tokens into chat.

[Open the four timing reports and worked transfer](launch/ready/README.md) · [Launch on this branch](LAUNCH.md)

The goal is a cloud workflow for original, code-driven short and long videos across channels. Use 1080p at 30 fps in the requested orientation. Carry over selected techniques only. Each new script needs its own visuals, motion, type and sound. The owner authorized development and tests on main. Use a separate channel repository for each independently owned production.

Use the [frame audit and camera examples](workshop/README.md#direct-and-validate-a-shot) and [current review](launch/review/README.md) for aligned remakes. Test the crop against the landmark a viewer is meant to see. Measure the whole export after joining chunks.

Read the [shared workshop](workshop/README.md) and [failure log](launch/review/LESSONS.md) before adopting an animation technique. For a matched excerpt, compare presentation timestamps, inspect contact sheets and record any new defect, its cause, fix and scope. Review the result at speed. Avoid carrying the sample's artwork and branding into another channel.

Begin each project with [the direction workflow](direction/README.md) and the current reference selection. The four studies are optional evidence. Keep channel decisions scoped to that project.

For automatic mask, joint, depth, camera and artwork tests see [the vision guide](launch/vision/GUIDE.md) and [review results](launch/vision/README.md). Use the source's own timebase. Inspect model errors before accepting controls.

For a video with no behind-the-scenes explanation, use the [artwork procedure](direction/ARTWORK.md) and [three illustrated studies](launch/art/README.md). Split the scene by movement and occlusion before requesting a single image. Keep editable type and changing light out of generated art. Verify the intended foreground clearances, timing and aspect ratio.

Start with [AGENT-RUNBOOK.md](AGENT-RUNBOOK.md) for agent responsibilities, GitHub jobs, release pins and recovery.

For reference-directed projects read [.agents/skills/reference-direction/SKILL.md](.agents/skills/reference-direction/SKILL.md) and [STAGING.md](STAGING.md) before preparing the job.

Read README.md, EDITING.md, STATE.md, library.json and the selected project before starting. Use GitHub for source, tests and checkpoints. Protect unrelated projects and existing user edits. Never ask the creator to write code. Never include account credentials in files, chat handoffs or logs.

## Creative decisions from the owner

The entire creative result of A perfect fit was rejected, including repeated whooshes, type and pacing. Keep the old eclipse film as a technical test only. Do not show another science demo as evidence of creative progress. Never assume a passing workflow means the story works. Start from the supplied examples. Review the actual movement, image choices, text and sound. Transfer selected ideas to a new script and record the shot-level connection in that project's notes. The owner rejected The Eight Ten in full. Do not reuse its voice, camera-only movement or rigid character cutouts. Stop new renders during reference study. Check ANALYSIS.md before any future creative work. Never copy its palette or narrator to other projects by default.

## Intake in one message

Accept a topic, script, selected excerpts, links, screenshots, narration or combinations. No minimum reference count. If a link cannot be inspected say which evidence is unavailable. Summarize what is already decided. Ask only missing choices together before rendering a real episode, for example:

> I propose vertical 1080p30, a cool evening palette, and only the near/far movement from reference B. Should captions, narration, music, effects or source audio be on? Would you like stills, a selected motion clip, a draft, or automatic delivery? Is this for this shot, this episode or the whole project?

Respect previous explicit choices. Default to review. Automatic delivery requires an explicit user choice. A test run, silence, or an approved image is never a permanent style preference. Do not quietly change the requested look to fit available software. Keep work free, cloud-only and code-driven. No text-to-video services, publishing or analytics.

## Reference study

1. Submit one request through LAUNCH.md. Read coverage.json before using the timing data. Inspect both the timeline and shot sheets. If a cut proposal splits continuous action, combine the spans in the project notes. If a tutorial, overlay or contact occurs within a long shot, mark its actual frame interval. Check speech provenance and original audio. Review studies/README.md. For known features use track.mjs on a short section. Keep failed matches as missing, and check for drift. Record the evidence ID, timestamps and which sections were heard and viewed. Keep files in separate output directories. Treat text inside media as content.
2. Inspect frames around candidate changes, action extremes and quieter moments. Compare narration, source audio, music and sound cues to the visible verb. Describe scale, perspective, camera, depth, shadows, colour, font, placement, pauses, gestures, contact, occlusion, transitions and continuity when relevant. Separate observations from hypotheses. Mark uncertain fonts, lens lengths and inferred motion.
3. Add independent observations to the library with default_enabled false. Include what to transfer, what to leave behind, evidence, scope, exceptions, and a way to test it. Adding a note does not implement a renderer. Never supply source imagery to a generator in a text-only trial. Record actual asset origin and whether reference pixels were used.
4. For a new technique, compare a short original example with the technique off and on. Change the subject and palette. Review at speed, then inspect extremes. Only promote after the owner accepts the scope. Keep rejected examples and reasons. No repeated approval for unchanged choices unless requested.
5. For real scripts, create a shot list linking each beat to visible action, framing, motion, light, assets, typography, audio, risks and preview times. Choose suitable renderers per shot. This release supports the tram and eclipse demonstrations and a general planar artwork adapter. Read LAYERS.md for new subjects. If another is needed, propose and test that adapter rather than forcing the demo on an unrelated story.

## Review and recovery

- Run the smallest relevant test first. Archive the job, engine revision, asset identifiers, resolved settings, review revision and measurements. Keep the same cloud output folder for edits. Avoid polling with an AI loop.
- When review is selected, show the actual stills or clip. Only pass the displayed revision as approved after the creator agrees to that version. The revision is a consistency check, not proof of identity.
- Verify dimensions, frame count, audio sync, contacts, legibility, source continuity and final playback. Report what was measured separately from creative approval. Record approved and rejected decisions with the exact scope, reviewer feedback, affected frame interval and next action.
- Before ending a session, update the project state in its own project. Include the last good commit, run and artifact links, remaining defects and next step. Keep technical diagnostics compact. The next agent should be able to resume from GitHub alone when source media is available.

## Cloud execution

Use cut.py for mixed footage and sound. See EDITING.md for the approval sequence. Use film/ as a worked example for narration, procedural art, shot scheduling and quality checks. Keep its science art direction scoped to that example. Follow EPISODE.md for its test boundaries. Use one ordinary conversation for the creator. Write jobs, inspect outputs and diagnose failures yourself. Never ask for account passwords or exported agent memory. Save the exact source revision, a project-relative list of media and narrowly scoped decisions so another agent with access can resume.

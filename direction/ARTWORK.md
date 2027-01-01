# Plan artwork from an unexplained video

## Read a new reference

The agent handles setup. Use [the shared study caller](../examples/channel-study.yml) with the channel's own file in references/a.mp4. For an analysis pass use this brief.

```json
{"project":"channel","mode":"fresh","sources":["a"],"layer_analysis":true,"study_only":true}
```

Use the direction artifact. For each source inspect measurements/layers/overview.jpg, layers.json and tracks.jsonl together with the speech, text, edit and sound records in measurements. The regular overview samples up to 16 frames. Use the shot sheets and adjacent original frames to resolve short events. Compare pre-contact, contact and release. Check whether the edit is really a cut, occlusion, flash, wipe, reframing or a new graphic. Reject false boundaries before deciding the storyboard. Preserve source time in seconds. Use 30 fps only for the output plan.

The layer pass works at a 384 pixel long edge. It tracks corners both ways and fits translation, uniform scale and rotation. It rejects insufficient coverage, weak agreement and broken tracks. Null motion means no usable estimate. Shift is a fraction of width and height at frame centre. Residual counts locate points that depart from the fitted transform by more than three analysis pixels. They can include captions, reflections, blur and bad correspondences. A dominant moving object may look like the camera. Compare two independent background landmarks before calling it a camera move.

Light is a 3 by 3 grid of grayscale values. Compare the same surface before and after motion. A bright object moving into a cell changes its reading without any change of illumination. Check shadow direction, contact darkness, reflections and occlusion separately. Use a moving mask when the surface stays fixed but illumination changes. Use a 3D proxy when the view reveals new sides or changes the cast shadow geometry.

## Decide what to ask an image model for

For every shot write the spoken or visual beat, start and end poses, what becomes visible, camera, focus, light, lettering, sound, transition and continuity. Name the cue that proves each choice. Mark inferred production methods as hypotheses. Agree on review mode and optional tracks using the channel's saved defaults and current request.

- Backgrounds must cover the widest crop plus travel and blur margins. Ask for an uninterrupted surface behind subjects. Leave dynamic lights separate.
- For an isolated object specify silhouette, material, view, orientation, matching light, crop allowance and alpha. For joints provide overlap and a pivot diagram. Request separate parts for independently moving pieces. Inspect newly exposed areas. For multiple views consider a mesh or consistent pose drawings.
- Keep exact shapes, masks, overlays, highlights, editable text and contact shadows in code where appropriate. Use existing material only when selected. An existing clip or 3D model needs its own integration plan.
- Use the same asset ID across shots for continuity. Ask for a new view when the perspective changes enough to expose unseen geometry. Background and foreground must agree on horizon, lens and key direction.
- Keep timing, easing and compositing instructions out of the still-image prompt. Do not feed a reference frame into the image generator by default. Check the generated silhouette against black, white and the intended background before animating.

## Run production planning

Adapt [print.json](print.json). It is an example, with no global style or subject defaults. Set mode to fresh and layer_analysis to true for new channel media. The plan compiler uses the channel's explicit choices. Every part has an asset ID, role, motion description, depth and a box in canvas pixels [left, top, width, height]. Lower depth draws first. Travel is the displacement of the pivot in pixels. Anchor is a fraction of the local box, centre by default. Scale is the final uniform magnification. Enable bleed only for intentional offscreen content. Endpoint checks do not validate intermediate rotation, easing overshoot or hidden joints. Check those in a proof.

The optional artwork block sends only background and cutout modes to the image request list. Code, text, existing and model stay separate. The engine writes artwork.json with prompts, recommended minimum visible pixel dimensions, placement, evidence, layer order, checks and timed audio events. Candidate light spans may extend beyond the chosen interval. Use the interval itself to judge transfer. Read direction.json for complete shot decisions. An image-capable agent executes the selected requests and supplies artwork/ID.png. No model API or paid generation runs in Actions.

The shared study workflow checks the PNG set when PNGs are submitted with an artwork plan. Missing, empty, under-resolved, opaque-backed or suspicious edge cases are flagged. For a legitimate edge contact or intentional green inspect the matte and document the decision. The check measures bounds, not artistic quality. Inspect the whole asset against its specific check, then review the riskiest still and motion excerpt before full production. The artwork file is a handoff, not an automatic renderer.

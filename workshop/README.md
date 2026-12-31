# Reference-driven animation for a new channel

Begin with the channel brief and [agent skill](../.agents/skills/reference-direction/SKILL.md). A reference can contribute a single timing decision. The example's palette, gait, props, title treatment and audio are project inputs. Keep unrelated scenes independent.

## Plan the action

1. Convert each spoken phrase into a visible event with a start, contact, reversal and release when applicable. Preserve pauses. Mark the action that carries the story, its supporting motion and the viewer's intended point of attention.
2. Compare a few stable background landmarks and the subject. A shared change implies camera travel or a common moving layer. A relative change identifies a part that needs its own transform. Compare light on stable surfaces before choosing a lighting change.
3. Define the shot in its own coordinate system. Sketch occlusion order and exits. Check silhouettes during extension, compression and the transition. A reverse angle that exposes hidden surfaces needs new views or geometry. A stack of planes works for limited changes in perspective.
4. Record the source interval, measured property, intended transfer, exclusions and review criterion. Use the [motion tool guide](../motion-tools/README.md) to choose between layer projection, geometry, physics, an editor and a custom frame function.

## Implementation map

| Need | Shared implementation | What to test |
|---|---|---|
| Fine hair, foliage or loose fibres on green | [despill](motion.py) estimates a soft matte, samples adjacent opaque colour, and limits residual green. Supply a local mask for intentional green. | Examine alpha against cream and dark blue at full size. Test edge colour before titles and grading. |
| Connected cutouts | [joint_patch](motion.py) rounds overlaps. [stage_controls](../stage_controls.py) resolves parent anchors, contacts and attached props. | Scrub the extreme poses. Compare silhouette and segment length. An endpoint constraint alone cannot prevent a hinge seam. |
| Secondary action | [ribbon](motion.py) displaces flexible ends with a delayed wave and fixed base. [cable](../mechanics.py) preserves endpoint contacts. | Choose a direction and delay from the source. Test wind, overlap and return after the parent stops. |
| Camera and motion | [stage](stage.py) provides projected placement, framing, settling, split views and timed type. [whip](motion.py) applies horizontal exposure blur. | Keep motion blur on the moving panel. Use a distinct foreground velocity. Match the interval of the camera move, even during a subject cycle. |
| Sound and captions | [cut](../cut.py) mixes tracks on the 48 kHz clock. The sample film muxes the supplied track once at assembly. | Listen across boundaries. Confirm captions start on the intended syllable, respect readable holds and use the selected font. |
| Editorial comparison | [compare](compare.py) checks matching 30 fps clocks and measures brightness and absolute frame change. | Compare native output too. Global frame change combines actor, camera and graphics. Green objects and captions distort a global green pixel count. |

## Reuse and regression checks

For a custom Python scene, put the project in the channel repository. Check out this engine at a pinned revision in a sibling directory and add that directory to PYTHONPATH. Import workshop.stage and workshop.motion. The compositor takes RGB uint8 canvases and RGB or RGBA artwork. Supply centre coordinates in pixels, projected width in pixels and an angle in degrees. Keep the output a deterministic function of the global frame. Use [the worked example](../equine/film.py) for scheduling ideas.

Keep shot IDs stable. Cut on editorial boundaries and split costly spans using measured seconds per frame. Fetch the shared inputs once per worker. Precompute history-dependent simulation at the original rate and sample the baked path by global frame. Join half-open ranges in numeric order and verify their endpoints. Encode one audio track after the join. Inspect the whole file after decoding.

For a new technique, add a small callable module, an example with different subject matter, the source of its parameters, a failure example and an output check. Keep a technique opt-in until the creator approves its scope. Record the cause and corrected implementation in the channel handoff. Use the [worked error log](../launch/review/LESSONS.md) before repeating a rejected approach.

Use [review.py](review.py) for any matching pair of excerpts. It aligns the nearest source frame to each output timestamp, retains aspect ratios and exports timing.csv and labelled contact sheets. The project-specific compare.py additionally measures the reference's lime captions. Use [the channel example](../examples/channel-compare.yml) for cloud execution. Set interval to 1 for a sheet entry on every frame of a short problem area.

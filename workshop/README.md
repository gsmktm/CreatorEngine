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

## Direct and validate a shot

Write a shot record with a spoken or visual cue, in and out frames, subject bounding box at each change of direction, anchor points, front-to-back layer order, light position, camera track, shutter window, typography and audio events. Mark which observations are estimates. Treat a cut, a physical move and a graphic wipe separately.

For a matching reference and export, set the optional audit_spec in [channel comparison](../examples/channel-compare.yml) to a JSON path in the channel. For a 6 s, 30 fps shot with a cut at 2 s, use `{"stops":[0,60,180],"marks":[0,30,59,60,61,120,179]}`. Replace the numbers with the actual shot boundaries and inspection frames. Use a shared presentation clock, frame count and aspect ratio. For different edits or frame rates, omit audit_spec and use the nearest-time review.

Read audit.csv and ranges.txt alongside review-*.jpg. Each pair shows the source at left. The long edge is scaled to 480 pixels. Luma measures the absolute gap between frame means. Colour measures mean absolute channel differences across a 6 by 10 grid. Activity measures spatial differences in adjacent-frame brightness changes. A flash or accidental cut can raise motion. Check the actual subject and the first frame on either side of a transition before accepting a score. Review edges, contacts, text and occlusion at delivery resolution.

### Another use for the same techniques

A product reveal can use the same code with an entirely different art direction. The example moves a dial into a display, settles it, and lights the wall behind it. Set the engine root on PYTHONPATH with NumPy, Pillow and OpenCV installed. The caller supplies the RGB wall and RGBA dial.

```python
from workshop.direction import track, glow, falloff, streak
from workshop.stage import place

def product(frame, wall, dial):
    out = wall.copy()
    x, y, size = track(frame, [(0, 120, 540, 260), (26, 990, 540, 600), (36, 960, 540, 560)])
    glow(out, (960, 460), 450, (52, 39, 12))
    falloff(out, 740, 1080, .42)
    place(out, dial, x, y, size)
    return streak(out, (960, 540), .025 * max(0, 1-abs(frame-14)/7))
```

For a held object, inset uses local offsets relative to prop width. Inspect the pivot and the outside edge of the support at minimum and maximum scale. Validate a close-up by projecting the animated feature into its actual cropped panel. Keep the background exposure independent of the foreground. Cache identical limb poses separately from secondary motion. Keep the new subject, shot data, fonts, colours and sounds in the channel repository.

Use require_visible with a local point, the source dimensions, destination centre, destination width, panel dimensions and a margin. It assumes a straight-on view. For a rotated subject use its transformed landmarks. For a jointed rig project the actual animated endpoints. A static landmark can only check the framing around a moving feature.

## Change a section without redrawing every frame

See [pickup.py](pickup.py), [the range file](../equine/pickup.json) and [the calling workflow](../.github/workflows/full-film.yml). Store a range list in the channel. Each entry is a half-open interval in global frames. For isolated edits, set run to an earlier successful full render on the same branch, base to its exact revision, parent to the commit immediately before the change, and replace to **all** intervals affected since base. Omit parent when it equals base. An edit affecting a transition must include both neighbours. Rebuild all intervals after changing the rig, frame rate, shared art or global grading unless independence has been established. The operator declares dependencies. The tool cannot infer them from arbitrary Python.

On the triggering push the planner checks branch, run status, revision and artifact availability. It defaults to a full render when the triggering parent differs or the chunk set is incomplete. Use the last full run as the base for further edits. The assembly job stages replacements separately, overlays them by numeric start frame, verifies the exact file set, frame count, dimensions, rate and continuity, then joins and audits the decoded result. The original clock and one audio pass are preserved. If porting, change the timeline, audio mapping, encoder and output checks in the channel workflow as well. Chunk storage in this example lasts two days.

The signed_luma column equals render brightness minus source brightness. Positive means the render is brighter. Use it to choose the direction of an exposure correction.

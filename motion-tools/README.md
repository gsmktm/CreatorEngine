# Choose techniques by shot

A channel can mix approaches in one timeline. Use the visual evidence and the shot's purpose to choose each operation.

| Observed need | Implementation | Verify |
|---|---|---|
| Trimmed footage, narration over clips, music or effects | [FFmpeg editor](../cut.py) with source and track switches | Each spoken word and reveal shares the same clock. Check both sides of edits. |
| Independent 2D artwork with depth | [Layers](../layers.py) projects artwork at different depths. Use foreground masks for crossings, a separate contact shadow and a moving light in local coordinates. | Near objects move faster. Background remains visible behind cutouts. |
| Elbow, wrist, connected prop or limb | [Stage controls](../STAGING.md) uses parent pivots, two-link contact targets and explicit release frames. Crop overlap at the joint. | No changing segment length, detached contact, double silhouette or opaque matte. |
| Flexible links or follow-through | [Mechanics](../mechanics.py) solves fixed ends and arc length. Animate delayed wind or impulses separately from parent motion. | Both ends stay attached throughout a cycle. |
| Camera, eased movement, projected joint paths or a gravity test | [Motion tools](bake.mjs) uses Three.js, GSAP and cannon-es. Bake before distributing frames. | Seek to any frame and recover identical coordinates. |
| Perspective change reveals the back of an object | Supply a model and camera, then add a renderer for that shot. Use Three.js skin weights for deforming meshes or Blender for offline rigging and complex shadows. Composite a rendered pass over footage or painted art. | Compare silhouettes through the turn, lens, occlusion, contact shadows and frame rate. |
| HTML typography or interface choreography | When a browser renderer is justified, implement a deterministic frame adapter for Remotion or HyperFrames. Pin fonts, wait for layout and sample the target frame. | Review wrapping, baselines, alpha and dropped frames. |

The last two routes require project-specific integrations. The shipped JS tool computes motion data. It does not rasterize a skinned mesh. The physics example supports a sphere and plane. Add shape-specific constraints and tests for another collision model.

## Motion data

Call [.github/workflows/motion-tools.yml](../.github/workflows/motion-tools.yml) from a channel using the same engine revision as the study caller. Pass revision and spec (a project JSON path). The motion artifact contains poses.json. The workflow installs the pinned JS packages only for this route.

```json
{
  "frames": 60,
  "ease": "sine.inOut",
  "camera": {"fov": 42, "aspect": 0.5625, "from": [0,0,12], "to": [1,0,9], "target": [0,0,0]},
  "bones": [
    {"id":"arm","offset":[0,0,0],"start":-10,"end":50},
    {"id":"hand","parent":"arm","offset":[1,0,0],"start":0,"end":-20}
  ],
  "drop":{"position":[0,2,0],"radius":0.2,"restitution":0.25}
}
```

Copy position_curve into a layer for eased travel. Joint offsets are relative to the parent. Angles are local Z rotations in degrees. Convert projected coordinates to pixel centres with x=(ndcX+1)×width/2 and y=(1−ndcY)×height/2. Use these points to drive an independent prop or line. Reject points behind the camera. Gravity uses metres and seconds with four fixed steps per 30 fps frame. Omit drop, bones or camera when unnecessary.

## Per-video switches

For cut jobs add an optional options object. Omitted switches inherit each track or clip setting. An explicit value overrides all entries for that role in this job. A track must exist to be heard. Keep clip-specific changes on individual entries. Use source_audio only where the footage has audio.

```json
{"options":{"captions":true,"narration":true,"source_audio":false,"music":false,"effects":true,"ambience":false}}
```

For study requests use language "en", "auto" or a Whisper language code. OCR currently uses English. Treat low-confidence or unavailable speech as a review task. Use source audio only where selected. Archive speech is keyed to matching bytes and has its own provenance.

## Boundary decisions

The study output separates possible transitions in boundaries.json from usable draft intervals in edit-review.json. Each span uses [first frame, end exclusive]. A high change score can be an object entering or a camera move. Inspect continuous anchors, lighting and foreground occlusion. Keep dissolves as intervals in the brief. To correct a newly measured source, commit corrections/NAME.json in the channel and change request_id. Copy the digest from measurements/source.sha256. Use native frame indices.

```json
{"sha256":"replace with measured source digest","add":[128],"remove":[114]}
```

Corrections affect edit-review spans. Raw measurement windows stay intact for comparison. Use reviewed spans to select the source seconds for the plan. The renderer uses the authored shot durations.

### Upstream references

[Three.js skeletons](https://threejs.org/docs/pages/SkinnedMesh.html) · [GSAP easing](https://gsap.com/docs/v3/GSAP/gsap.parseEase()/) · [Cannon](https://github.com/pmndrs/cannon-es) · [Whisper](https://github.com/openai/whisper) · [Scene detectors](https://www.scenedetect.com/docs/latest/api/detectors.html) · [HyperFrames](https://github.com/heygen-com/hyperframes) · [Remotion](https://www.remotion.dev/docs/renderer/render-media)

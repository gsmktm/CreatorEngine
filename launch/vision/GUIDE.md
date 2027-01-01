# From footage to motion controls

A new channel supplies its own footage, review windows, optional generated assets and style choices. The three examples are regression tests. Do not import their visuals, camera, palette, sound or motion automatically.

## Launch from a channel

The agent copies [the caller](../../examples/channel-vision.yml) under .github/workflows in the channel. Keep the workflow and code pinned to the same tested revision. Run the channel's workflow with a path to a config file in that repository. Sample input for an arbitrary reference follows.

```json
{
  "sources": [{
    "id": "scene",
    "video": "references/scene.mp4",
    "windows": [[12, 66, 35], [90, 150, 121]],
    "cuts": [31, 112],
    "art": {
      "file": "artwork/prop.png",
      "frame": 121,
      "ref": [0.2, 0.3, 0.8, 0.7]
    }
  }]
}
```

Use zero-based native frames. Each disjoint window is [first, exclusive end, review frame]. To cover the entire source add full_length with its frame count from the study pass. This replaces the analysis intervals with [0, full_length) while retaining review frames. Keep the original presentation times for later resampling. Use confirmed cut frames when available. The three benchmark files use [candidate cuts](../../vision/studies.json). An unexpected large change resets tracking too. Cut detectors can miss edits or reset a continuous move. Review those decisions before transferring tracks.

Omit art for an analysis-only run. For artwork, use a PNG with a genuine alpha channel. Choose a review frame and a tight reference rectangle [left, top, right, bottom] normalized to the frame. The optional crop field selects the normalized bounds of the corresponding object on a larger sheet. Keep other elements outside the crop. Use independent files in production. The QA check uses the analysis resolution. For final resolution use the separate [artwork check](../../direction/ARTWORK.md).

## What each output means

1. **Foreground and motion.** [U²-Net small](https://github.com/danielgatis/rembg/blob/main/rembg/sessions/u2netp.py) estimates a salient foreground matte. OpenCV inverse optical flow moves it to the current frame. Fresh inference runs at resets, every fifth frame and at review marks. The agreement value measures overlap with the propagated mask. A value below 0.55 triggers inspection. Two wrong masks can agree. Several overlapping objects can merge. This is unsuitable as a persistent identity label for multiple objects. Inspect hair, hand contacts, fine edges and newly exposed background.
2. **Pose and retargeting.** [MediaPipe Pose](https://ai.google.dev/edge/mediapipe/solutions/vision/pose_landmarker) and [Hands](https://ai.google.dev/edge/mediapipe/solutions/vision/hand_landmarker) provide candidate points. The two-link solver handles reach limits and a bend guide. The transfer pass rejects ambiguous multi-person or multi-hand frames, short segments, gaps and sudden jumps. Each continuous chain of at least four samples gets independent upper, lower and tip transforms. These operate in analysis pixels. Attach the new rig's own artwork, crop, pivot and offsets. Remap the clock with source_seconds. Check peak tip displacement and critical contacts, especially when limbs point at the camera. A body detector cannot rig animals or establish a hidden joint. For nonhuman subjects define a custom chain.
3. **Depth and composition.** [Depth Anything V2 Small](https://huggingface.co/onnx-community/depth-anything-v2-small/tree/main/onnx) estimates relative depth at resets, review frames and every twelfth frame. Each map is normalized separately. Use depth_frame to locate the nearest preceding sample. The diagnostic displaces the matte eight pixels against a depth-weighted filled background. It exposes holes and edge errors. It cannot recover unseen surfaces. Rebuild hidden artwork for large moves.
4. **Camera and light.** The 2 × 3 matrix maps previous image coordinates to current coordinates using background features. Missing fits stay null. Restart at gaps and check independent landmarks before accumulating. The exposure proxy fits BGR coefficients to [1,x,y,x²,y²,xy] on a normalized grid from −1 to +1. Texture, framing and reflectance affect the result. Light maps do not identify real lamp positions or lens calibration.
5. **Quality.** frames.jsonl records frame time, changes, luma, Laplacian variance, clipped fraction, mask coverage, flow agreement and tracking uncertainty. Compare sharpness against nearby frames of like content. A deliberate hold or dark room may be flagged. Inspect both sides of the cut. Do not use a single quality score as approval.
6. **Generated art.** Compare the visible silhouette bounds, aspect, mean absolute channel difference over the visible area, brightness bias and contour contact. Check the asset on light and dark backings. Colour values do not establish anatomy, lighting consistency, correct perspective or creative approval. If the target box includes unrelated scenery, correct the box before adjusting the prompt.

## Reproducibility

GitHub installs [pinned dependencies](../../vision/requirements.txt) and verifies [model file hashes](../../vision/weights.sha256). A changed model fails verification. Read [the implementation](../../vision/run.py), [image analysis](../../vision/maps.py), [joint solver](../../vision/skeleton.py), [transfer adapter](../../vision/transfer.py) and [control tests](../../vision/test.py). Analysis uses a 480-pixel long edge. Load the resulting JSON and visual boards from the workflow artifact. Keep large intermediate images out of project history. Review diagnostic outputs before turning a method into a channel default.

## Editable controls from a completed run

The optional second workflow takes the completed vision run ID from the same repository. It reuses the downloaded artifact without repeating inference. The [adapter](../../transfer/controls.py) converts the background transformations to shot-local 2D matrices, normalized centre displacement, scale and rotation. Each lost fit starts a new coordinate system. Never interpolate across section IDs. The exposure grid is an approximation from the fitted field. Regions are connected components of the foreground, tracked only while the match remains unambiguous. The tracks file lists IDs and half-open frame intervals of at least ten consecutive samples. Check inspect.json for potential problems. Use the asset's own world scale, aspect ratio, contact points and local time when transferring motion.

## Second pass for hands and artwork

The [region caller](../../examples/channel-regions.yml) accepts the [detail example](../../transfer/detail.json) adapted to your channel. For each hand interval, specify native frame bounds and normalized candidate boxes. Use a tight crop with the wrist visible. The CPU detector tries each orientation and its reflection, maps detections back to the source and removes nearby duplicates. The lower detection threshold increases false positives. Review every contact and crossing before using these points. An optional manually chosen seed frame supplies visible normalized points for bidirectional optical flow until the cycle test fails. Tracked points are not anatomical labels.

For art comparisons the retry takes the largest connected opaque component, with optional horizontal reflection only when deliberately selected. Use separate assets when smaller parts belong to the silhouette. The sheet and original references stay unchanged. Adjust the reference box and select a comparable view before measuring. Never stretch a character to force an aspect ratio match.

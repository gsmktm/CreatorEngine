# Shared vision tests • three full references

[Machine-readable results](results.json) · [Agent guide](GUIDE.md) · [Full analysis run](https://github.com/gsmktm/CreatorEngine/actions/runs/53128279302) · [Scene control extraction](https://github.com/gsmktm/CreatorEngine/actions/runs/53128759056) · [Hand and artwork retries](https://github.com/gsmktm/CreatorEngine/actions/runs/53128708697)

The engine decoded **3,256 frames** at a 480-pixel long edge. It ran 749 fresh foreground predictions, propagated masks between them, sampled 394 depth maps and estimated 2,656 background transforms. These counts measure coverage. They do not measure semantic accuracy. The visual review used selected diagnostic frames.

| Source and output | Frames | Camera fits | Frames with candidate body chains | Region tracks lasting ≥10 frames | Frames flagged for inspection |
|---|---:|---:|---:|---:|---:|
| [Money](https://github.com/gsmktm/CreatorEngine/actions/runs/53128279302/artifacts/18397007317) | 785 | 534 | 222 | 30 | 315 |
| [Fastener](https://github.com/gsmktm/CreatorEngine/actions/runs/53128279302/artifacts/18397138914) | 1,206 | 1,133 | 446 | 48 | 137 |
| [Gallery](https://github.com/gsmktm/CreatorEngine/actions/runs/53128279302/artifacts/18397097397) | 1,265 | 989 | 367 | 40 | 347 |

[Download editable camera, light and region data](https://github.com/gsmktm/CreatorEngine/actions/runs/53128759056/artifacts/18397296377) · [Download the hand and artwork review](https://github.com/gsmktm/CreatorEngine/actions/runs/53128708697/artifacts/18397004815). GitHub may require sign-in and expires artifacts. The code, results summary and selected review images stay on this branch.

## Money

![Hands, coin, depth estimates and artwork comparison](money.jpg)

The matte merges the hand silhouettes at frame 156. The depth proxy separates some overlap. Inspect the finger intersection and draw independent masks for the touching fingers if needed. The coin outline at frame 365 is a much easier target. Depth changes on its plain background are unreliable.

![Closer inspection of hand landmarks and seed points](retry-money.jpg)

The first detector returned no usable finger chains. A targeted crop pass returned at least one hand candidate on 34 of 34 inspected frames. The blue seed points survived the optical consistency test on 33 frames. Partial coverage of the left hand is visible in early samples. A detected hand does not mean both hands are correct.

## Fastener

![Inventor, boots and first diagnostic crop](fastener.jpg)

The inventor's lower body is hidden by the desk. Do not use the inferred leg as a visible limb. At frame 883 a boot is mistaken for a body part, and the mask includes nearby text. Keep type editable and disable pose transfer for objects. The first generated boot crop also contains part of the coin. The retry below isolates the boot and tests a mirrored orientation matching the reference. The original sheet stays intact.

## Gallery

![Person, wall painting and lighting proxy](gallery.jpg)

At frame 168, the bright label merges with the subject mask. Inspect that overlap before moving the person independently. The painting at frame 421 has a clean outline but weak depth contrast with the wall. Use a planar card with a separate contact shadow and controllable light.

![Four hand candidates in the closing layout](retry-gallery.jpg)

The second pass returned candidates on 32 of 32 selected frames. The four corners are easier to separate than the crossing fingers in Money. Check each wrist, fingertip and occlusion manually before assigning track identities.

## Generated artwork

![Source crops and isolated generated subjects](alignment.jpg)

Original comparison assets were generated specifically for this test. The checks compare crop geometry, exposure and colour. They do not certify a creative match. Corrections below are directions for another art pass.

| Asset | Measured after alignment | Decision |
|---|---|---|
| Coin | 26.78 levels darker | Request brighter metal with softer contrast. Keep the circular silhouette. |
| Boot | 12.53 levels brighter, aspect factor 0.902 | Basic thresholds pass after isolating and mirroring. Review the buckle, shaft and edge clearance separately. |
| Painting | 27.30 levels brighter, aspect factor 0.740 | Reject the narrow asset for this crop. Request a wider, higher-resolution frame with less orange light. |

## How the controls were checked

The [known-answer tests](../../vision/test.py) passed on all three runners. They include a known translation, an invalid camera fit with no background, a brightness ramp, parallax separation, 780 two-link reach and bend cases, and quality controls for identical imagery, exposure, detail loss and clipping. The [stage adapter](../../vision/transfer.py) replayed the detected chains through the shared point solver. Only **25 of 141** candidate tracks stayed within five analysis pixels of the detected tip throughout. This tests geometric fit against the detections, not anatomical correctness. Depth needs a human check where the camera reveals hidden surfaces. Keep these tracks as drafts until reviewed.

The [channel caller test](https://github.com/gsmktm/CreatorEngine/actions/runs/53128914753) exercises a custom interval without the benchmark config. Use the [pinned example](../../examples/channel-vision.yml) for new work.

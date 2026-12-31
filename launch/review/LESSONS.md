# Flying carriage review history

| Observed issue | Cause to check in another project | Change made here |
|---|---|---|
| Green along tail and mane | Mixed backing colour remained in thin, semi-transparent pixels | Reconstructed edge colour from neighbouring fibres, kept a separate protected paint region and added a visible tail pixel assertion. |
| Awkward leg folds | Overlapping rectangular limb sections, exaggerated angles and stride timing | Rounded the hinges, changed the relative phases, shortened the cycle and retained a fixed root at each joint. The gait is still an authored illustration. |
| Rope and decoration placement | An anchor on a bounding box can sit outside the painted silhouette | Projected each endpoint with the parent. Repositioned the decoration under the canopy after inspecting the face and roof. |
| Early pullback | The camera began widening while the source held its close-up | Held the opening longer and narrowed the driver shot earlier. |
| Weak comparison panel | A flat background gave few cues to depth | Separated foreground clouds, changed travel rates and added comparison examples of easing, settling, delayed motion, columns and a blurred transition. |
| Empty square in a title | The selected font lacked a symbol | Drew the radial mark from lines. Inspect every language and glyph at delivery resolution. |
| Wheel cropped in the asset view | Exploded layout moved its rightmost part beyond the frame | Reduced the horizontal travel and moved the wheel inward. |
| Bright clouds under the street | The split composited only the first two panels | Continue the street texture under the lower panel and apply local exposure falloff. |
| Identical art in sketch and finished view | A filter on the finished plate retained its silhouette and details | Author simpler boards separately. Check the storyboard crop before reusing a wide drawing in a narrow tile. |
| Animated detail outside the crop | The pivot was valid in atlas space but projected above the close-up | Add a camera-space landmark check in each split panel. For moving parts add dynamic endpoints when available. |
| Wrist cut off above the bottom edge | A transparent support asset ended inside the viewport at the smallest scale | Continue the sleeve along the arm axis. Pad the matte on both sides before extending it and preserve the original pixel scale. Inspect the minimum prop size as well as entry. |
| Subject stuck to a framed painting | The whole scene was flattened before the exit | Build the picture and its physical support together. Pass the exiting subject in front with a separate track. |
| Cloud jumps on wrap | A single plane reset its position inside the shot | Use a continuous path or an adjacent repeat beyond the visible region. |
| Slow secondary movement render | Changing an ornament recomputed the whole animal | Cache poses separately where identical inputs recur. Bound memory per worker. |

The first attempt to balance exposure in the two sky panels lowered the gain. Mean absolute error increased to 17.88 in the first interval and 19.07 in the second. Absolute errors hide which image is darker. Check signed luminance, foreground area and histogram clipping before adjusting the grade.

The study retains the supplied soundtrack. The visual comparison is sampled and the metric comparison spans the full timeline. Successful decoding alone cannot establish a creative match.

# How to study a video without a production breakdown

[Verified GitHub run](https://github.com/gsmktm/CreatorEngine/actions/runs/53126676001) · [Download measurements](https://github.com/gsmktm/CreatorEngine/actions/runs/53126676001/artifacts/18397005343) · [Agent procedure](../../direction/ARTWORK.md) · [Completed planning example](packet.json)

Across these three original references the layer pass decoded 3,256 frames. The 48 images below are sampled checkpoints. Camera estimates passed the tracking checks on 2,815 pairs. The detector proposes boundaries. It also splits some continuous moves. Treat its 105 candidate intervals as places to investigate.

## Money • 785 frames

![Time-labelled overview of the money reference](money.jpg)

At 1.73 s, a blurred figure crosses in front of the sharper merchant. At 5.20 s, two hands overlap near a few bright coins. At 12.17 s, the coin sits alone in a pale field. At 15.67 and 17.40 s the blue exchange graphic appears over different objects.

For an analogous shot, keep the backdrop continuous behind a separately moving foreground silhouette. Blur the foreground at its own depth. Track the target and each approaching hand separately. Key the approach, contact, hold and release. Switch the contact mask when a finger moves in front. Reuse the graphic as a separate layer and change its scale and perspective with the supporting surface. Verify the gap between contact points rather than relying on the overall change in brightness. The print example uses only the closing gap.

## Fastener • 1,206 frames

![Time-labelled overview of the fastener reference](fastener.jpg)

At 5.33 s a compact label sits by the inventor. By 8.03 s a larger strip crosses in front. At 10.70 s the portrait, date and diagram share a paper surface. At 32.13 and 34.80 s pinned documents give way to a prominent badge with the documents defocused behind it.

Plan an empty surface, isolated objects, independent contact shadows, live lettering and an adjustable focus layer. Bind the small label to a local landmark, then animate the nearer strip separately. Preserve a readable hold. Move focus only after the next target has entered. In the print example, the paper margin holds the identifier while the roller moves. The period treatment stays here.

## Gallery • 1,265 frames

![Time-labelled overview of the gallery reference](gallery.jpg)

At 14.03 and 16.83 s the artwork fills progressively more of the wall. In the two candidate spans from frame 367 to 549, the top-centre median brightness rises from 121 to 142 while the bottom-centre changes from 66 to 67. Reframing can explain part of this change. These measurements cannot identify the lamp or the original software.

Try separate wall, picture, soft contact shadow and light mask layers. Check the moving crop against a wall landmark. At 22.47 and 25.27 s several images regroup. Keep the label on an independent text layer and check it at the closest spacing. The print example transfers the light control and label hold. It leaves the gallery, painting and warm palette behind.

## Test in a different niche

[Print-shop input](../../direction/print.json) → [GitHub output](packet.json). Two shots cover 150 frames. The first reveals a misaligned cyan print. In the second the two mark centres meet at canvas position (540, 930). The planned click falls at frame 108, 3.60 seconds from the beginning. The compiler checked the endpoints and the cue. A future animation still needs to place the contact at that time.

The packet asks for unprinted paper and an isolated roller. The two registration marks, illumination and lettering stay editable. The checks used synthetic images to test blank artwork, clipped edges and green fringes. No production images or new video were generated. The audio events are editorial choices. The source soundtrack was not copied into this plan.

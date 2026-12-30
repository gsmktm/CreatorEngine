# Choose a control by the visible action

| Source and passage | What the viewer sees | Engine implementation | Limit to remember |
|---|---|---|---|
| Carriage, about 34–36 s | A suspended ornament continues moving after its support changes direction. | Use a cord on the support layer with two fixed or keyed endpoints, sag and a damped impulse timed to the change in motion. | The measured garland track lasts two frames. Set amplitude and damping by visual review. The analytic curve models a hanging strand in a plane. |
| Carriage, about 39.6–40.6 s | The lower comparison streaks horizontally while its caption stays readable. | Animate the lower panel's streak vector and position. Place comparison lettering on a separate sharp layer. Use a window for the reveal. | Nine exposure samples approximate a directional blur. |
| Gallery, about 22–25 s | Four works resolve to a pair and leave room for the material label. | Keep the artworks independently positioned, animate a camera reframe and time the label baseline and dwell to speech. Use focus_radius on an individual plane for an optical emphasis. | A blur radius is an authored choice, independent of lens metadata. |
| Fastener, about 2.4–4.4 s and 28–31 s | A date survives a setting change, pages turn, then strips and a plaque move with their lettering. | Put the type and art on the same plane, animate its corners and use a matte for overlap. For a page turn use separate front and back planes, swapping during the edge-on interval. | One four-corner plane cannot produce a curved sheet. |
| Money, about 12–14 s | Two differently posed hands approach the same mark while the mark changes. | Select the measured wrist displacement, articulate finger joints, and animate a separate symbol layer through a reveal or opacity change. | The source's spoken words are unresolved. Use the observed visual event and measured audio onset when discussing sync. |

## Field examples

Place each selected field in a layer's controls object. Distances are layer pixels. Time keys use zero-based shot frames at 30 fps. Scalars hold constant. Supply multiple layers to preserve independent focus, shadow artwork, subject movement and lettering.

```json
{
  "cords": [{
    "left": [12,18], "right": [108,18], "sag": 20,
    "links": 12, "color": "#89634b", "width": 2,
    "bead_radius": 3, "bead_color": "#e2a752",
    "impulses": [{"frame": 9, "amplitude": [20,0], "decay": 3, "hz": 1.25}]
  }]
}
```

```json
{
  "corners": [[0,0], [[[0,120],[12,95]],3], [118,76], [4,68]],
  "focus_radius": [[0,0],[10,3],[18,0]],
  "streak": [[[0,0],[8,18],[16,0]],0],
  "window": [0,0,[[0,0],[10,120]],80]
}
```

The second example assumes a 120 × 80 layer. Corners list top left, top right, bottom right and bottom left. Keep them convex throughout interpolation and allow padding for movement within the layer canvas. The matte uses left, top, exclusive right and exclusive bottom. The renderer draws rig and cord, draws lettering, applies light, projects the surface, applies focus and streak, clips its window, and projects the result through the scene camera. Frame evaluation is independent, including when cloud workers begin halfway through an action.

## Agent commissioning a new niche

Choose a passage that solves the new script's specific problem. A cooking demonstration might borrow the two-hand separation and label dwell. A sports graphic might use the follow-through on a net and preserve the score text through a fast pan. Specify your own dimensions, assets, timing and palette. Record which parameters came from the source and which are inferred. Compare entrance, maximum displacement, release, text hold and settle. For unclear features, save the uncertainty. New anatomy, simulations, surface curvature or effects outside these controls require a dedicated adapter and a relevant fixture.

For a fixed comparison panel use screen_window on the layer itself. The normalized bounds [0,0.5,1,1] clip it to the lower half after camera projection. Use the same bounds for each moving layer in that panel. Give sharp captions a separate layer. The window field inside controls travels with the artwork and is appropriate for an attached reveal.

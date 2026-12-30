# Use measured movement in another project

Keep CreatorEngine at a pinned commit in the cloud workspace. Keep the channel's job and media/ directory in a separate working directory. From that directory run python /path/to/CreatorEngine/studio.py job.json preview. The engine reads the channel's artwork from media/. A project may also invoke final with its reviewed revision as described in the main guide.

Use a layers shot. Add an optional position_curve field to one layer in the existing [job example](projects/layers.example.json). Set the layer's from and to coordinates to the start and intended destination in your scene. The renderer interpolates the measured trajectory over the shot duration. Camera, opacity and rotation retain their own settings. Omitting the field preserves the existing movement. Each layer can select its own curve.

| Curve | Transferable behaviour |
|---|---|
| carriage-settle | Travel past the intended destination and rebound. The final sample stays slightly short of the target, as measured in the clip. |
| money-upper-finger | Vertical timing of the descending hand landmark. |
| money-palm | Vertical timing of the opposing palm. |
| money-symbol | Independent timing of the mark between them. |

For the last three, assign each prop its own start and end, with opposite directions for the hands. The one-dimensional curves transfer the measured vertical timing along your chosen path. Finger articulation, lighting, colour, narration and fonts are separate creative decisions. Roof matching errors and landmark confidence are documented in the source study. Curves remain opt-in.

The resolved plan includes every selected sample so edits invalidate the relevant render cache. The cloud integration test uses new artwork in an isolated project folder and measures its visible location in rendered frames with the effect enabled and disabled.
## GitHub channel setup

Copy [the caller workflow](examples/channel-workflow.yml) to .github/workflows/review.yml in the channel repository. Keep the channel's job in projects/episode.json and art under media/. The agent can perform this setup once when that repository is authorized. The workflow checks out both repositories into distinct directories on the runner. It returns the requested stills, preview or final from the caller's Actions run. Both engine references pin the tested revision. Update the two pins together when adopting a newer engine. The shared entry point runs studio.py visual projects. Audio editing and documentary assembly still use the separate cut.py path.

## Learn a new movement

Run `python compile_curve.py measurements.csv y_native 553.71 608.01 --feature upper-finger --start 13 --end 13.77` on a selected trace. Use measured start and desired resting values in the chosen axis. Give the resulting JSON object as a layer's position_curve. Keep the source path, timing interval and observed uncertainty with the project. This accepts new channel-local traces without changing the shared catalogue. It transfers one axis of movement per layer along that layer's chosen start-to-end path.

# A new subject without a new renderer

An agent can work from [layers.example.json](projects/layers.example.json) in a separate project workspace. This is a schema example. It deliberately contains no stock assets. Supply a background JPEG and two transparent PNGs in media/ on the cloud worker. Keep paths relative to that directory. Use artwork prepared for the shot, with a clean edge and enough space outside the initial camera view.

1. Choose a subject, composition, story beat, lighting and palette independently of the reference. Identify the exact source feature and the scope of the creator's choice.
2. Place the background, subject and foreground on different planes. A layer has a fixed world z and a width in the same units. Its height follows its image aspect. Its from and to arrays hold x, y, clockwise degrees and opacity, with (0,0) in the middle and positive y down. The renderer sorts back to front and composites alpha.
3. Camera arrays hold x, y, z, and image roll in degrees. Positive camera x moves the scene left. Positive z moves closer. The field of view is 40 degrees on the shorter image dimension. For a sideways move with fixed camera z, relative near/far displacement equals (farZ-cameraZ)/(nearZ-cameraZ). Choose a ratio justified by the shot. Preserve a safe margin at the frame edges.
4. Enable depth to animate the camera and ease for a smooth start and stop. Removing depth locks the starting camera while independent layer animation continues. A shot can set techniques to [] to disable both. Captions are optional. Neither user preference nor colour changes are inferred automatically.
5. In the engine checkout on the cloud worker, run `/usr/bin/python3 studio.py projects/layers.example.json stills`, then `/usr/bin/python3 studio.py projects/layers.example.json preview --start 20 --limit 60`. Offer a review before a full export. Inspect silhouettes, contacts, empty borders, unwanted overlap, readable type and changed inputs. Replacing referenced artwork invalidates its dependent shot and review revision.

## Limits

This projects flat layers in perspective. It cannot reconstruct hidden surfaces, expose a new side of a character, bend a joint, or change the illumination baked into an image. For articulated movement use a rig or a separate renderer. Native artwork resolution still limits sharpness. No automatic depth estimation, original audio, masks beyond alpha or scene transitions yet. Current shots use two key poses. Do not silently approximate a more complex brief with this adapter.

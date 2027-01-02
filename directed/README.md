# Directed production • agent instructions

Use [Production](https://github.com/gsmktm/CreatorEngine/actions/workflows/production.yml). This route is for an agent who writes JSON and supplies artwork. It does not infer a storyboard from prose. Keep new channel input files separate from shared code. Use [the example input](../production/active.json) for syntax only.

1. Inspect the new reference and listen to it. Run study with format directed-v1 and reference set to a channel-relative video. The workflow estimates cuts, motion, holds, texture, text scale, colour, blur and integrated loudness. It retains only aggregates. Check uncertain properties visually, particularly typeface, transition family, subject motion versus camera, lighting, speech and music levels. Put overrides and rationale in style. Inspect style.json. A connected component could be fabric or a glyph. A sudden luma change could be a flash. Global loudness cannot establish the original mix.
2. Use reference + style for a one-run study and render, or omit both and set profile to a saved style.json path. Never copy shot contents, old subject matter or timecodes. Use the measured rhythm as a planning guide. Select a location, action, consequence, foreground, exit and sound for each line. Use the current user's creative choices. Group missing questions once, including orientation, language, voice, captions, music, effects and approval. This route currently voices English. Text layers are opt-in, not full subtitles.
3. Save format directed-v1, seconds, portrait boolean, music and effects booleans, optional Kokoro voice and speed, assets and script. Assets map names to [file] or [file,x,y,width,height] in pixels. Use PNG transparency. Inspect crops at full resolution. Give every named likeness a source check. Do not imply a stock character represents an inventor. Script is an ordered list of beats, each with unique id, say, back, camera, transition, layers and optional sounds. Write numbers out in say. The renderer does not load project Python.
4. Run preview. Check audio against words.json for early and late cues, especially low confidence words. Match the first audible consonant, not a target timestamp from another production. One shot per line. Audio duration determines each line's share. CTC aligns each spoken word in the retimed recording. The first frame is zero. Subsequent cuts use the next line's first word. A long pause or ambiguous phoneme can shift an estimate. Check the decoded MP4, samples, plan and checks before approval.
5. For changes, run again. Reused shot keys cover relative cues, plan, assets, style, resolution and code. Supply rerender as comma-separated shot IDs to force specific clips. Cache availability is best effort. New speech can alter several shot lengths. A final requires the preview revision from checks.json. If the cache expired and synthesis changed cues, preview again. Only the active JSON triggers automatic preview on main. Asset-only changes use manual dispatch. Other channel repositories call this same workflow with a pinned revision.

## Block vocabulary

Coordinates use canvas fractions for centre x,y and fractions of the shorter canvas edge for width. Layers draw in order. back and asset can also be hex colours. Use on, off and through with a spoken word or word:2 for a repeated occurrence. Through sets the motion endpoint. Every text layer needs on. The compiler rejects direct cue, span or until values. Use position at [x,y,width] and optional to, angle, spin, depth, focus and shadow. For a stop or overlap, place layers on separate word ranges. Do not put a claim about the subject in a decorative image.

| Control | Parameters and limits |
|---|---|
| Camera | push, macro, pull, truck or hold. zoom, hold and per-layer depth change projected travel. Parallax is planar. |
| Entry transition | cut, blur, whip or iris. An incoming effect is not optical-flow interpolation. |
| Texture | Supply a back asset, optional soft blur, style grain and paper colour. A text texture blends a stock crop. No built-in channel palette. |
| Type | text, font (installed TrueType basename), ink or accent, paper, texture. pop springs, slide enters from offset, write reveals left to right. Write is a mask, not pen-path handwriting. |
| Prop | asset plus hold, slide, pop, turn or zip. Turn places the hinge at the centre and reverses the reverse face for readable lettering. Zip overlays moving teeth on a supplied strip. |
| Stroke | path lists points on a unit square. weight is in 1000-unit space. color selects ink. trace draws by accumulated length. |
| Joint | hinge rotates a cutout or path around pivot [u,v] with angle and spin in degrees. Align separate layers to the same pivot. No automatic anatomy or collision solving. |
| Sound | sounds entries are [spoken word, decay seconds, pitch Hz, gain]. A fixed patterned backing is ducked beneath speech. Disable it if inappropriate. |

## Test protocol

Freeze code first. Submit only JSON and art. Deliver the exported plan and profile, rendered MP4, word alignment, revision and code diff. An unfamiliar style may justify one or two reusable primitives. Document them and test again. Passing the workflow alone is not creative approval.

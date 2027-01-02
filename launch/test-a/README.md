# Test A • The safety pin

**Awaiting creative review.** This is a transfer experiment. Test B requires an unseen reference supplied by the creator. No default style or story is approved.

- [Original render](https://github.com/gsmktm/CreatorEngine/actions/runs/53310941405/artifacts/18471371259) and [first successful log](https://github.com/gsmktm/CreatorEngine/actions/runs/53310941405).
- [Project input at the correction](https://github.com/gsmktm/CreatorEngine/blob/41cb080a50c26e0974f2bbc6ef9d9c939b6b0690/production/active.json), [profile](style.json), [compiled shots](plan.json), [aligned words](words.json) and [checks](checks.json).
- [Directed workflow guide](../../directed/README.md). For an independent trial, write new JSON against the same blocks. Supply your own assets. The engine cannot infer which visual metaphor fits a new narrative.

## Audit

**Scene-specific executable code added for this story: none.** The agent wrote nine beats, the script, the labels, artwork crops, paths, pivots, poses, cue words, sound choices and style overrides. This is creative work stored as data. It is not an automatic text-only director.

1. [Shared components](https://github.com/gsmktm/CreatorEngine/commit/83c00793eaa02ada7c157e45824be38033ffb507) and [Production routing](https://github.com/gsmktm/CreatorEngine/commit/af94ad8f98f1a438d9efc5e27063e553842fe1be) preceded the story inputs.
2. [Test A input](https://github.com/gsmktm/CreatorEngine/commit/d33c14924eb54850fa1cbd6aaf473fc0d3dff676) contains JSON and two generated art sheets. [First run](https://github.com/gsmktm/CreatorEngine/actions/runs/53310770157) stopped at a NumPy dependency conflict. [Shared dependency fix](https://github.com/gsmktm/CreatorEngine/commit/826943fbd304128e9010c41d6f0889cdf83d0c89) retained equivalent input. The next workflow invocation produced the entire first preview.
3. [One-shot change](https://github.com/gsmktm/CreatorEngine/commit/41cb080a50c26e0974f2bbc6ef9d9c939b6b0690) replaces misleading plier contact with a two-tone line trace. No change to narration or shared code.
4. The first source of historical claims was the [New York State Library](https://nyslibrary.libguides.com/blogs/system/from-the-collections-put-a-pin-in-it). [MIT Lemelson](https://lemelson.mit.edu/resources/walter-hunt) describes the spring and clasp. The diagram is simplified. The coin is illustrative. There is no portrait or reference footage in this production.

## Evidence and remaining gaps

The reference supplied no cut timestamps to the renderer. The agent used a period palette and brief labels, overriding a brown accent candidate with red. The measured median interval between large changes was 1.3 seconds, an imperfect proxy that includes motion. The nine spoken beats average 3.33 seconds. Equal pacing is not established. Typeface choice and sound treatment needed editorial judgment. The voice is Kokoro and the music is a procedural loop. The opening of each label uses its chosen word, sometimes the first word of a longer phrase. This is estimated acoustic alignment without human ground truth. The last label has only 19 frames. Review for readability and listen for rhythmic repetition.

This exercise tests layered images, a traced stroke, pivot motion, word-triggered labels, camera control and mixing. It does not exercise the page turn or zip block, establish character animation quality, or validate a new niche. Keep the old zipper clip as a rejected sample. Inspect both faces of every page with an asymmetric readable word and never use a generic portrait as a named person.

## Selective render

[Corrected preview and data](https://github.com/gsmktm/CreatorEngine/actions/runs/53311598819/artifacts/18471905336) · [Production log](https://github.com/gsmktm/CreatorEngine/actions/runs/53311598819)

8 of 9 shots were reused. Changed keys: bend. The engine digest remained constant. Each text cue and every cut after frame zero matched its scheduled word in words.json. The decoded track contained 900 frames and measured -14.37 LUFS. The last two blank cells below are contact sheet padding.

![Decoded samples](samples.jpg)

# Direction study • four sources

Both creator reviews were negative. No new film or style approval. This is a listening and motion study. The recordings teach different skills. Preserve the difference between narrative, tutorial comparison and sales ending.

## Sound and image log

Times are approximate seconds. I listened from the start to near the end of each clip and compared selected visual intervals. This is a beat log, not frame-accurate transcription. Descriptions refer to the clips, not independently verified historical facts.

### Money

- 0–5.8. Start with a merchant in context, then narrow attention to the purchase problem. Three yellow coins stand out in an otherwise muted close shot. The fingertip relates to individual coins. The voice gives the audience a reason to count.
- 5.8–14.8. Break the photographic scene with pale empty space and sparse type. The physical exchange turns into a question. At about 13 seconds the gap between the hands occupies the centre. Negative space is doing the explanatory work.
- 14.8–20.4. A field of green digits changes the visual vocabulary. A circular exchange sign bridges media, then the phone and card occupy different sides. The voice repeats the replacement structure with short clauses. A common spatial anchor lets the audience compare successive objects.
- 20.4–about 22. The contents consolidate. The remaining sales material is outside the narrative. Do not train story pacing on it.

### Zipper

- 0–8.2. The date and long delay are a contradiction. The boot, tabletop, ledger and inventor establish different scales. Brief sharp transients separate actions over a continuous melodic background.
- 8.2–15. A second invention and public exhibition still fail to deliver adoption. The script repeats the outcome before a pivot. The change in historical setting has a narrative purpose.
- 15–21.53. The music and effects turn heavier. Military need becomes visible in the tight garment shot. Lamps localize the light. Focus falls away before a pale paper insert and an audible click.
- 21.53–26. The drawing, printed fragments and changing paper angles give the narrator time to set up another reversal. At 25–26 the previous clippings clear before the next strip becomes readable.
- 26–31.33. A torn sentence strip appears, then the dark brand plaque, then a line below it, a pair of boots and a circled year. Each clause adds a new piece of information while earlier pieces stay visible. The baseline and type weight change with the object they are printed on.
- 31.33–about 35. Cut to pinned material. The name and the actual zipper sound deliver the punchline together. Preserve the tiny gap before the payoff. Sales copy follows.

### Gallery

- 0–9. The opening question precedes a date, artist, painting and materials. The lit wall provides a stable plane. The date uses large condensed lettering and an underline. Material labels sit near the artwork.
- 9–15. The narration moves from context to emotion. A brighter pool of light and larger canvas guide the eye. Track canvas corners separately from light falloff.
- 15–19. Three separately stressed ideas receive distinct short sounds. The first label sits high left, the next high right, the last lower left. Earlier words remain. Another bottom caption bar would compete with the picture.
- 19–20.17. A moving light over a reddish grid isolates brief italic words, buying a pause before the count.
- 20.17–26. Four physical frames settle into a two-by-two comparison. The camera reframes selected pairs while small italic labels identify groups. The change from four to two carries the explanation.
- 26–about 36. The inscription brings the viewer close. A subsequent spotlight isolates one canvas again. Adjacent brightness peaks near 33.9 belong to one visual event. The voice and score resolve before promotion.

### Carriage

- 0–5.3 shows the intended result. 5.3–about 29 switches to teaching through boards, isolated assets and depth staging. Exclude the interface from a narrative style profile.
- 29–33.4. Compare two versions of the same movement in aligned panels. Track a rigid feature of the carriage instead of moving legs. See the measurement below.
- 33.4–36. The crop makes the garland readable. Its endpoints belong to the vehicle, while the suspended middle can lag. A future rig must preserve both endpoints and damp the residual swing. This is a reconstruction proposal.
- 36–39. Columns temporarily obscure the subject. Track separate near and far regions. The earlier 4:1 observation holds for one short interval only.
- 39–41. Directional blur bridges an abrupt reframe. Compare the outgoing vector and the incoming subject position before choosing a transition.
- Around 43–49 the voice leaves space for a denser sound-led action montage. The final request to viewers is a separate function.

## Measured motion

[Paired samples](analysis/roof.csv) track the cabin roof at 10 Hz in 216 × 384 tool frames. The 42 × 26 template starts at x 145 and y 27 or 147 at 30.9 s. Minimize mean absolute red-channel error on alternate pixels over x 85–151. Error is stored per match. A horizontal search cannot recover vertical movement or changes of scale. Larger errors around 32.3–32.5 make the exact extremum uncertain.

| Seconds | Upper x | Lower x | Interpretation |
|---|---:|---:|---|
|31.6|146|146|shared start|
|32.1|116|103|upper reaches intended position|
|32.4|116|98|lower beyond target|
|33.0|116|116|first sampled return near target|
|33.2|116|119|small rebound|
|33.3|116|117|near target before cut|

The observed extra travel is roughly 18 pixels over a 30-pixel move. This strong exaggeration belongs to the teaching example. Do not apply 60% overshoot to unrelated subjects. The lower sequence has a reversal even with the noisier observations removed.

## Engineering order

1. Keep source identity, coverage, timing basis and uncertainty with every measurement. See [the evidence register](ANALYSIS.md). The [candidate generator](analysis/direct.py) compares a peak with its local median and groups adjacent peaks. Its constants are provisional. Inspect the output windows and keep false alarms. [PySceneDetect's adaptive detector](https://www.scenedetect.com/docs/latest/api/detectors.html) is a related approach. This implementation uses RGB changes from existing samples.
2. Next ingest the original streams in an authorized cloud workspace. Preserve frame PTS and time base using [PyAV timing](https://pyav.org/docs/stable/api/time.html). Align audio sample positions with those times. Review VFR, duplicate frames, discontinuities, repeated shots and source endings. Keep approximate samples separate.
3. Annotate each event with source span, spoken stress, prop and subject, initial and final poses, local action, contacts, camera, lighting, type bounds and dwell, Foley onset, outgoing direction, continuity and confidence. Unknown fields remain open. Spot-check suspected cuts at native resolution. Separate identical images with different sounds.
4. Before building a renderer choose the mechanism the event actually needs. A handoff needs grip and release. Hanging objects need constrained endpoints and inertia. A diagram needs persistent identities through a change of layout. Camera motion alone cannot pass an action requirement. Use separate tests for these mechanisms.
5. Check the failed umbrella story against that specification. It omitted discovery under the strap, the transfer to the stranger and the return handoff. The woman was frozen mid-stride. A new narrator alone would leave all four issues. Review casting, pronunciation and phrase timing independently. Render no new episode during study.
6. Share decoding, evidence, review and export infrastructure. Keep rigs, palettes, type systems and sound maps project-specific. A single example cannot establish a universal style. A new technique stays experimental until the creator accepts the result.

[Verified workflow](https://github.com/gsmktm/CreatorEngine/actions/runs/52554399107) produced 24 money, 15 gallery, 26 fastener and 16 carriage review windows. These are candidates only.

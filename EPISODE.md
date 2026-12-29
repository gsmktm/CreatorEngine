# A perfect fit

A 51.2-second vertical software demonstration about apparent size. The [script](episodes/shadow.json) follows [NASA's explanation of eclipse geometry](https://science.nasa.gov/eclipses/geometry/). The diagrams simplify distances, tilt and scale. The shadow path is illustrative.

## Where the pictures and sound come from

Python draws the stars, solar surface and rays, city, coin, orbits, shadow, glint, text and compositing. Earth and Moon use two existing [Three.js surface maps](https://github.com/mrdoob/three.js/tree/40928bd579660d633e2bcc888248e28e5361cc12/examples/textures/planets) recorded in [prepare.py](film/prepare.py) and Timeline.json. No image or video generation model was used. No reference frames appear in the film.

[Kokoro ONNX](https://github.com/thewh1teagle/kokoro-onnx) synthesizes the English voice on CPU. Python creates the score and effects, lowers the music under speech and derives caption timing from the spoken lines. FFmpeg assembles the pieces and normalizes the mix. See [audio.py](film/audio.py) and [art.py](film/art.py).

## How the integration test works

The [workflow](.github/workflows/episode.yml) runs when the episode, film code or that workflow changes on the development branch. It builds this known example for software validation. The review setting does not stop that integration test or authorize publication.

1. Prepare assets, synthesize narration, measure timings and draw three timed samples per scene after warmup.
2. Divide expensive shots into shorter intervals. Assign the predicted heaviest pieces first to the least loaded of four workers. Adjacent frames retain their original position in the shot.
3. Collect pieces in timeline order, check hashes, assemble the MP4 and decode all frames and audio. Check count, size, rate, duration agreement and peak level. Extract one still per shot from the actual movie.
4. Change the fourth title, encode just the affected shot, reassemble and check a different output hash. Deliver the original movie. This checks reuse inside one run. A fresh integration run renders the full fixture again.

The workflow runs on standard hosted CPUs. Four is the tested count. Estimated costs, queue times, software installation, transfers and encoding vary. The worker timings cover the picture stage only. [GitHub's Actions terms](https://docs.github.com/en/site-policy/github-terms/github-terms-for-additional-products-and-features#actions) limit hosted jobs to work connected with the repository's software project. Keep ordinary channel production on a cloud worker that permits media processing.

## Boundaries

The episode has bespoke compositions for eight named scenes. Replacing all the dialogue with an unrelated story would leave mismatched visuals. For new material use the [editor guide](EDITING.md). No channel inherits these fonts, colours, music or footage. Automated checks cannot judge the story or certify that every visual is right. Save creative feedback separately.

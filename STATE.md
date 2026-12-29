# Handoff • Reference lab 02

Verified [cloud run](https://github.com/gsmktm/CreatorEngine/actions/runs/52512635043) on 3c7a53ec8d0b7e05663af31ea71eaa8fdb70c309. Tests include both original scenes and a synthetic artwork stack. Open [the comparison](studies/eclipse.jpg). The review package includes Review.html, a one-second vertical HD glint test, two motion previews, stills and measurement files. No production approval or merge.

The [study notes](studies/README.md) document 639 overview samples and 330 selected high-rate samples across four uploads. Only the science demonstration uses the measured 4:1 ratio. Current tracking needs an initial box and can drift. It cannot infer physical optics or the entire scene. No source frames were committed.

Corrections: the glint now dies away after the Moon covers the source. A failing regression test exposed stale approvals when artwork changed. The revision now includes resolved shot inputs and the test rejects earlier approval. Keep these checks in future versions.

Next: review the examples at normal speed, record feedback and scope. Extend the general artwork adapter with independent matte and typography tracks. Benchmark before enabling parallel execution. Continue cloud-only development. Keep the five prior projects untouched.

## Prior milestone

[Run 52509643597](https://github.com/gsmktm/CreatorEngine/actions/runs/52509643597) on 64a8bec passed seven tests and the end-to-end fixture. Frame count 150, cut at 90. Six sampled stills showed the joint remained connected. The two colour variants deliberately restart the movement to test a cut. They are not a continuous story. The detector originally missed the cut with a 0.12 floor. The updated 0.025 floor passed this example. Measure false positives before applying it widely. The timing and quality of real long-form videos remain unknown.

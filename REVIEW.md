# Reference review • evidence and limits

[81 window decisions](analysis/decisions.csv) · [Four hand-marked actions](analysis/beats.csv) · [Prior beat log](DIRECTION.md)

Each candidate received an initial thumbnail review at three positions around its peak. The categories describe what appeared to change. They are not ground truth for edits. There are 33 possible scene changes, 32 changes within scenes, 11 interface or promotional events and five uncertain cases. The first_index column identifies the first sample in a group, which can differ from the peak.

## What closer viewing changed

At 5 samples per second with audio, four short passages revealed edits that a peak list alone misses.

- Money, 11.9–13.9 s. A coin shrinks, two hands approach, the coin fades and a question mark occupies its place around 12.9. The voice is questioning payment. Completing a physical handoff would destroy the point. Check the gap between the hands and the persistence of the centre anchor.
- Fastener, 2.35–4.35 s. The year 1851 carries across the cut from a tabletop to a book. Decades advance about every fifth of a second, then the cover closes on the duration. Preserve the anchor across the first cut. Test page occlusion separately from the number changes.
- Gallery, 22.3–24.3 s. The four works move as a group. The right pair occupies the left of the output while the material label appears in the vacated space. Keep object identities and measure the readable hold after the move.
- Carriage, 39.6–40.6 s. Horizontal blur occurs in the lower panel as the upper panel remains readable. The caption remains legible. Measure the action inside the panel before applying any whole-frame motion rule.

## Tools for the next agent

Run `python analysis/direct.py` for the reviewed queue. The workflow checks the CSV identities and fails on unexpected candidates. Keep human annotations separate from detector settings.

With original media already available on an authorized cloud machine, use `python analysis/native.py input.mp4 new.jsonl`. The report stores presentation timestamps as integers with time bases for the first audio and video streams. Read by timestamp, not packet order. Only accept files ending in a complete marker. RMS is a sound level, not a word boundary. This decoder has only been tested with synthetic footage so far.

Use [contact checks](analysis/contacts.py) with supplied landmark tracks. Normalize all points against two stable markers on the same plane before comparing frames. Translation, uniform zoom and roll cancel. Perspective, changing depth and poor landmark selection can still produce error. Test grip only during the intended attachment interval. A missing point is a failed observation. Use distances in consistent units. A relative displacement can be intentional acting or accidental slipping. Review against the action plan.

## Open items

The five uncertain groups begin at money samples 6 and 14, fastener 463 and carriage 823 and 921. Native source timestamps, full-resolution pose annotation, precise audio onsets and font identification remain unverified. No film is approved.
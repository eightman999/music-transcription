# Stage 9b: pedal marks in the MusicXML (optional)

Continues `.rdsh/tasks/stage9a.md` (commits d128489, fd772ad). Same rules and prohibitions (explicit-path commits only,
nothing under `_staging/`, `data/`, `out/` committed, no test sets, statistics only from the recording, do not touch
`compose/`, `config/`, `songs/`, `tests/test_compose.py`, `ledger.jsonl`, `data/stems`, `mt/synth.py`, `mt/schema.py`).
Test command: `.venv/bin/python -m pytest -q --ignore=tests/test_compose.py --ignore=tests/test_smd.py`.

## Why (operator's measurements)

- Stage 9a's MIDI is right: on the recording the controller-64 events sit within 37 ms (5th - 95th percentile) of the
  detected pedal times, i.e. within half a tick (one tick = 80 ms there).
- But MuseScore drops controller 64 when it imports a MIDI file (`mscore -o x.musicxml out.mid` gives no pedal line), and
  the operator listens in MuseScore. So the sustain is still not heard there.
- MuseScore does honour pedal marks in MusicXML: a small made-up file with two `music21.expressions.PedalMark` spanners
  (music21 10.5.2 writes `<pedal type="start">` / `<pedal type="stop">`) is imported with two pedal lines and exported to
  MIDI with controller 64 = 127, 0, 127, 0.

## You own (may edit / create)

`mt/score/write.py`, `mt/score/check.py`, `mt/score/from_musicxml.py`, `mt/cli.py`, their tests, `tests/test_score_pedal.py`,
`README.md` (Phase 1b section only), `_staging/yt/out_pedal/`. You may commit.

## What to build

1. `write_musicxml(doc, path, pedal_marks=False)`: with `pedal_marks=True` and a `pedal` key in the document, every span
   becomes one pedal mark in the lower staff (staff 2) from its `on_tick` to its `off_tick`.
   - Anchoring: music21's `PedalMark` spans elements. Anchor the start on the element (note, chord or rest) of the lower
     staff that sounds at or begins nearest before `on_tick`, and the stop on the element sounding at / nearest before
     `off_tick`; if the two would be the same element, anchor the stop on the next element; if there is none, drop the
     span. Where the element starts earlier than the tick, set the offset inside it if music21 offers a clean way; if
     not, accept the element's start and report how far the written pedal times are from the ticks (see the report).
   - Spans are written in order and must not overlap after anchoring: when two anchored spans would overlap or touch on
     the same element, merge them.
   - Default `False`: every existing MusicXML stays byte-identical.
2. CLI: `--pedal-marks` (off by default).
3. `check_musicxml`: a file with pedal marks passes all existing checks (the pedal directions must not disturb the
   measure-length and note checks). Add the check that pedal starts and stops alternate (no nested or unclosed marks).
4. Tests (synthetic): simple and compound meters, a span inside one bar, a span across a barline, spans that touch, a span
   in a bar where the lower staff has only a rest, a document with pedal but `pedal_marks=False` (byte-identical to
   today's), `check_musicxml(..., musescore=True)` clean, and the MuseScore round trip: `mscore -o <tmp>.mid` of the
   written MusicXML holds as many controller-64 on / off pairs as marks were written (skip the test when `mscore` is
   not installed, as the existing MuseScore tests do).

## The recording

`.venv/bin/python -m mt.cli transcribe _staging/yt/vajo0DgyZWU.wav --backend transkun --beats beat_this_dbn
--downbeats-from beat_this --beat-fix regrid --pulse-group 3 --midi-tempo performed --pedal-marks -o _staging/yt/out_pedal`
Report: pedal spans in the document, marks written, marks dropped or merged; check and MuseScore results; from
`mscore -o <tmp>.mid` of the written MusicXML: number of controller-64 pairs and the share of the file with the pedal
down (the document's own share is 0.82); the distribution (5th / 50th / 95th percentile, in ticks) of the difference
between each written pedal start / stop and the document's tick. Statistics only.

## Final report

The pytest summary line; test groups pass / fail; the recording's numbers; how the anchoring was done and its measured
error; commit hash; deviations; anything failed or unverified (say plainly that nobody has listened to the result).

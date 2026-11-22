# Stage 4f: the MusicXML writer produces files MuseScore cannot load

Read `.rdsh/tasks/stage4_common.md` first (rules + score JSON), then `mt/score/model.py`, `voices.py`, `write.py`, `check.py`,
`quantize.py`, `tidy.py`, `pipeline.py` and `tests/test_score_write.py`, `tests/test_score_check.py`, `tests/score_helpers.py`.

## You own (may edit / create)

`mt/score/write.py`, `mt/score/check.py`, `mt/score/voices.py`, `mt/score/model.py`, `tests/test_score_write.py`,
`tests/test_score_check.py`, `tests/test_score_model.py`, `tests/score_helpers.py`, `tests/test_score_musescore.py` (new).
Another agent is running the evaluation (`scripts/eval_score.py`, `mt/score/metrics.py`, `mt/score/from_musicxml.py`,
`results/`) at the same time: do not touch those. You may commit (explicit paths only).

## The bug (reproduced by the operator)

```
$ python -m mt.cli transcribe data/smd5/Bach_BWV849-01_001_20090916-SMD.wav --backend transkun --beats beat_this -o out/sample_smd_bach_beatthis
check: OK
$ mscore -o /tmp/x.mscz out/sample_smd_bach_beatthis/out.musicxml ; echo $?
40
```

The same happens with `--beats midi` (`out/sample_smd_bach_midibeats/`). The stage-4a output from the fixed-BPM baseline
(`out/sample_smd_bach_transkun/out.musicxml`, 16ths only) loads fine. Both failing directories still exist with their
`score.json`; use them to reproduce (do not copy them into the repository: they derive from a CC BY-NC-SA dataset).

Note types found in the failing file (duration in quarters, type, dots, tuplet): besides normal values it contains
`(1.667, half, 0, 6:5)` once, `(1.333, half, 0, 3:2)` four times, `(0.667, quarter, 0, 3:2)` five times and 56 triplet eighths
that do not always come in complete groups. In other words: an event that starts or ends on a triplet tick and crosses a beat
boundary is handed to music21 as one duration, and music21 invents a tuplet that is not contained in a beat. MuseScore treats
such a measure as corrupt. Our own checker does not notice, because it only sums durations.

## Required behaviour

Notation must be "beat-contained" wherever triplets are involved. Per staff, after `to_events`:

1. **Beat classes.** For each beat and staff, collect the event boundaries (onsets and ends) that fall strictly inside the
   beat. If any is on tick 4 or 8 (mod 12) the beat is a *triplet beat* for that staff, otherwise a *binary beat*.
2. **No mixed beats.** A beat that has, on one staff, a boundary on tick 4 / 8 and also one on tick 3 / 9 cannot be written
   with 16ths and 8th triplets only. Add this to `validate_score` as a rule on the events of `to_events(doc)` (clear error
   message naming staff and beat). The pipeline's quantiser chooses one grid per beat, so its output satisfies the rule;
   verify that with a test through `make_score`, and if `tidy` or `to_events` can break it, fix the place that breaks it and
   say so in the report. Tick 6 is allowed in a binary beat only.
3. **Splitting.** Every event (and every rest) is split at each boundary of a triplet beat that it crosses, and inside a
   triplet beat everything is expressed in triplet eighths (4 ticks) or triplet quarters (8 ticks), so that the three thirds
   of the beat are always fully accounted for by notes and explicit triplet rests, with one complete 3:2 tuplet bracket
   (start / stop) per triplet beat. Pieces of one event are tied. Events lying entirely in binary territory keep the current
   behaviour (split at barlines, tied), but every written note or rest must have a standard duration: whole, half, quarter,
   eighth, 16th, with at most one dot (so 5 sixteenths become quarter tied to 16th; no double dots, no "complex" durations).
4. The title of the score is `doc["source"]["title"]` when present, else "Transcription"; no composer ("Music21" must not appear).

How you implement it (build measures and tuplets yourself, or pre-split and let music21 finish) is up to you; the checks below
decide.

## Checker (`mt/score/check.py`)

Keep the existing checks and add, still by re-reading the file with music21 and without sharing code with the writer:

6. Every note / rest has a standard type (no `complex`, no `inexpressible`), at most one dot, and its tuplet is either none or
   exactly 3:2.
7. Tuplets are beat-contained and complete: for every measure and voice, the tuplet members can be partitioned into groups
   that each start on a beat boundary and sum to exactly one beat.
8. `check_musescore_loads(path) -> bool | None`: runs `mscore -o <tmp>.mscz <path>` (timeout 120 s) and returns whether the
   exit code is 0; `None` when `mscore` is not on PATH. `check_musicxml(..., musescore=False)` includes it as a problem
   ("MuseScore cannot load the file (exit N)") only when called with `musescore=True`; `python -m mt.score.check` gets a
   `--musescore` flag and `mt.cli transcribe` uses it when `mscore` is available, printing `musescore: OK / FAILED / not installed`.

## Tests

- Regression cases as hand-made score JSONs (4/4 unless stated): (a) a note starting on tick 4 of a beat and lasting 14 ticks;
  (b) a triplet beat with only its first and third slots sounding; (c) a note starting on a beat, ending on tick 8 of the next
  beat; (d) a note from tick 8 of one beat to tick 4 of the beat after the next (crosses a whole binary beat); (e) a triplet
  beat on staff 1 against straight 16ths on staff 2; (f) a triplet event crossing a barline; (g) 2/4 and 3/4 variants of (a);
  (h) durations of 5, 7, 9, 10, 11, 13, 14, 15 sixteenths starting on and off the beat.
  For each: `check_musicxml` reports nothing, and with `mscore` installed `check_musescore_loads` is true (skip that part
  when it is not installed).
- 300 random valid score JSONs with a fixed seed (the generator must respect the no-mixed-beat rule, about a third of the
  beats triplet): the checker reports nothing for any of them; for a sample of 20 of them MuseScore loads the file.
- The checker's new rules each catch a deliberately broken file (build the bad MusicXML by string surgery or with music21
  directly: an incomplete triplet, a double-dotted note, a 6:5 tuplet).
- The mixed-beat rule in `validate_score` has a failing example; `make_score` on the end-to-end synthetic piece of
  `tests/test_score_pipeline.py` still validates.
- The two real failing cases: when `out/sample_smd_bach_beatthis/score.json` exists (skip otherwise), writing it and checking
  it with `musescore=True` reports nothing.

## Run and report

1. `.venv/bin/python -m pytest -q --ignore=tests/test_compose.py --ignore=tests/test_smd.py`
2. Re-run both smoke commands (the `beat_this` one above and the same with `--beats midi -o out/sample_smd_bach_midibeats`)
   and report their `check:` and `musescore:` lines.
3. `mscore -o out/sample_smd_bach_beatthis/out.pdf out/sample_smd_bach_beatthis/out.musicxml; echo $?`
4. Commit.

Final report: the pytest summary line verbatim, the output of steps 2 and 3, which module(s) could break the no-mixed-beat rule
and what you changed there, every deviation, anything failed or unverified.

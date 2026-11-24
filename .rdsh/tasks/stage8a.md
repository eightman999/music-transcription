# Stage 8a: one beat level for the whole piece, "the tracked beat is an eighth of a compound meter", MIDI writer fixes

Read `.rdsh/tasks/stage4_common.md` (rules, score JSON), then `mt/score/beats.py`, `beat_fix.py`, `meter.py`, `pipeline.py`,
`write.py`, `check.py`, `mt/cli.py` and their tests (`tests/test_score_beats.py`, `test_score_beat_fix.py`,
`test_score_write.py`, `test_score_pipeline.py`, `test_score_compound.py`, `test_score_ternary.py`).
Test command: `.venv/bin/python -m pytest -q --ignore=tests/test_compose.py --ignore=tests/test_smd.py`.

## Why (operator's diagnosis on a real recording, `_staging/yt/vajo0DgyZWU.wav`, a piano cover in 6/8)

- The tracker's beat is the eighth note (0.32 s) in 0 - 48 s and 122 - 217 s, but in 49 - 122 s it is two eighths (0.63 s) and
  in 93 - 112 s three (0.88 s), with odd intervals at the switches (0.50, 0.72, 0.78, 0.80 s). The notes keep the 0.29 - 0.32 s
  spacing throughout: the performance does not change tempo. `beat_fix="unify"` changes nothing here (by design it does
  not correct a stretch longer than about 30 s).
- Three throw-away attempts failed: subdividing long intervals by a fixed ratio loses one pulse in the middle (the grouping
  in threes then starts on a different pulse before and after); a walking period estimate damages the good stretches; the
  note-only tracker (`midi_beats`) is steady but drifts by a pulse somewhere.
- `write_midi` writes no time signature (every MIDI says 4/4) and its tempo is `60 / beat interval` even when the beat is a
  dotted quarter. It writes one constant tempo, so a MIDI of this piece lasts 176 s against 220 s of audio.

Everything below is an **explicit option; no default changes** in this stage (`compound` stays `auto` at 0.6).

## You own (may edit / create)

`mt/score/beats.py`, `beat_fix.py`, `pipeline.py`, `write.py`, `mt/cli.py`, their tests, a new `tests/test_score_regrid.py`,
`scripts/eval_score.py` (one new variant, section 5), `results/regrid_*` (new), `README.md` (Phase 1b section only),
`_staging/yt/out_68/` (output of section 6). You may commit (explicit paths only; nothing under `_staging/`, no dataset
files). Do not touch `compose/`, `config/`, `songs/`, `tests/test_compose.py`, `mt/synth.py`, `mt/schema.py`.
`data/asap5` and `data/asap_test2` are test sets: run nothing on them.

## 1. `beat_fix.regrid(beats, downbeats, notes) -> (beats, downbeats, info)`

Keeps the tracker's beats where they are at the piece's main level and re-tracks everything else on the note onsets.

1. `b` = `dedupe`d beats. `G` = median inter-beat interval. An interval is *normal* when `0.75 <= IBI / G <= 1.35`.
   An *anchor* is a maximal run of at least 8 consecutive normal intervals (its beats are kept unchanged). If there is no
   anchor, or the anchors cover the whole piece, return the deduped input (`info["gaps"] = []`).
2. A *gap* is the stretch between the last beat of one anchor and the first beat of the next (plus, when they exist, the
   stretch before the first anchor and after the last one: these have one fixed end only).
3. Inside each gap the pulses are found by dynamic programming on the onset envelope (`beats._envelope`, same FPS and
   smoothing; restricted to the gap):
   - target period `tau` of the gap: the lag in `[0.7 G, 1.4 G]` with the highest autocorrelation of the envelope inside
     the gap; when the gap is shorter than `4 G` or the envelope is empty there, `tau = G`.
   - Ellis recursion as in `beats._dp_beats` (same `LAM`), steps limited to `[0.7 tau, 1.4 tau]`, the path **must start on
     the gap's first fixed beat and end on its last fixed beat** (for a one-ended gap the free end is chosen as
     `_dp_beats` chooses its end / the path is run backwards from the fixed end).
   - the state also carries the number of steps modulo `nb`, where `nb` is the bar length in beats of the neighbouring
     anchors: the most frequent distance (in beats) between consecutive tracker downbeats inside the anchor, taken when
     both neighbours agree and it is 2, 3 or 4; otherwise `nb = 1` (no such state).
     The best path is taken; but when `nb > 1` and both anchors have a *stable* downbeat phase (at least 70 % of the
     anchor's tracker downbeats on one residue of the beat index modulo `nb`), the path whose step count keeps that phase
     across the gap is preferred if its score is at least 0.97 of the best score.
   - The gap's interior beats are replaced by the path's interior points. Tracker downbeats that lie inside a gap are dropped
     (the new pulses carry no downbeat flags); downbeats on anchor beats are kept.
4. `info`: `{"G": .., "anchors": [[t0, t1, n_beats], ..], "gaps": [{"t0", "t1", "tau", "n_before" (tracker intervals),
   "n_after" (pulses), "nb", "phase_kept": true | false | null, "score", "score_best"}]}`. `make_score` stores it under
   `doc["source"]["regrid"]`.

`make_score(..., beat_fix="regrid")`; CLI `--beat-fix regrid`. Method string `;beat_fix=regrid`.

Tests (`tests/test_score_regrid.py`, synthetic; onsets on every pulse with +-10 ms jitter from a seeded generator, some
pulses silent):
- a steady 0.32 s pulse for 200 s whose "tracker" beats are every pulse in 0 - 50 s and 120 - 200 s, every second pulse in
  50 - 95 s, every third in 95 - 120 s, with one 2.5-pulse interval at each switch: `regrid` returns beats within 30 ms of
  every true pulse (same count as the truth); the anchors' beats are unchanged;
- the same with the middle stretch played 8 % faster (pulse 0.295 s): same expectation;
- downbeats every 3 pulses in both anchors, the true pulse count of the gap not a multiple of 3 and a multiple of 3: the
  returned grid keeps the count of the truth in both cases (the phase preference must not override a clearly better path);
- a gap with no onsets at all: evenly spaced pulses at about `G`, count = round(length / G);
- a clean tracker (all intervals normal) and a rubato tracker (intervals varying +-25 % smoothly): output equals the
  deduped input;
- one-ended gaps at the start and at the end.

## 2. "The tracked beat is an eighth": `make_score(..., pulse_group=1 | 3, compound_bar=2)`

`pulse_group=3` (CLI `--pulse-group 3`, `--compound-bar 2|3|4`): after `beat_fix`, the beats are the eighths of a compound
meter.
- Phase of the grouping: the residue (beat index modulo 3) that holds the most tracker downbeats; with no downbeats, or a
  tie, the residue with the largest summed `_pick_downbeats`-style salience (velocity, bass notes below MIDI 55 counted
  twice, onsets within 50 ms of the beat). New beats = every third beat from that phase (the leading one or two eighths are
  covered by `cover` as today).
- The written meter is compound with `compound_bar` beats per bar (time signature `[3 * compound_bar, 8]`); `compound` is
  forced on, `ternary_share` is still computed (on the eighth-level beats, before grouping) and stored. The bar phase among
  the `compound_bar` beats: the residue with the largest mean salience (same salience as above, on the grouped beats);
  ties -> 0. Store `doc["source"]["pulse_group"] = {"phase": .., "bar_phase": .., "salience": [...]}`.
- Method string `;pulse_group=3x<compound_bar>`.
- Tests: a synthetic 6/8 piece (eighth pulse 0.3 s, bass note on every sixth eighth, chord on every third) given eighth-level
  beats with downbeats every 3 -> `[6, 8]`, first note on tick 0 of a bar's first beat, eighths on ticks 0 / 4 / 8,
  validates, `check_musicxml(..., musescore=True)` clean; the same shifted by one and by two eighths (phase found);
  `compound_bar=3` and `4` give `[9, 8]` / `[12, 8]`; `pulse_group=1` leaves every existing output byte-identical.

## 3. `write_midi`

- Bug fix: write the time signature of the score (numerator / denominator as in `time_signature`) and the tempo in
  quarter notes: `60 / (beat interval / quarters per beat)` with 1.5 quarters per beat in compound meters. A compound
  score must read back (MuseScore `mscore -o x.musicxml in.mid`, or `mido`) as 6/8 with eighths lasting half a quarter.
  Note times in seconds stay exactly as today (test: for a simple-meter doc the note on/off times of the new file equal
  those of the old writer; for these docs only the time-signature meta event is new).
- New: `write_midi(doc, path, velocities=None, tempo="constant" | "performed")`, CLI `--midi-tempo` (default `constant`).
  `performed`: a tempo event at every beat so that beat `k` sounds at `doc["beats"][k] - doc["beats"][0]`; note ticks
  (musical positions) are identical to the `constant` file, only the tempo map differs. Test: the sounding time of each
  note-on equals the time interpolated from `doc["beats"]` within 5 ms; total length within 0.1 s of
  `beats[-1] - beats[0]` for a doc whose beats speed up and slow down.

## 4. CLI

`--beat-fix` gains `regrid`; `--pulse-group {1,3}` (default 1), `--compound-bar {2,3,4}` (default 2), `--midi-tempo`.
`--help` texts say what each is for in one sentence. README: one short bullet (options, that they are not defaults, and
that they have been tried on one recording only).

## 5. Development reference run (no choice is made from it)

`eval_score.py` variant `regrid_s3_60` = today's default (`cmp_s3_60`) plus `beat_fix="regrid"`. Run it together with
`cmp_s3_60` on `data/asap_dev` and `data/asap_dev2`, tier `gt`, scope `all` (never on the test sets). Write
`results/regrid_dev.md` (+ the JSON it is made from): per piece and mean `beat_f1`, `downbeat_f1`, `subbeat_acc`,
`barpos_acc`, `barpos_equiv`, the number of gaps and of beats changed, check problems / MuseScore load; how many pieces
change at all. This only shows whether the option is harmless on rubato classical playing; say so in the file.

## 6. The recording

```
.venv/bin/python -m mt.cli transcribe _staging/yt/vajo0DgyZWU.wav --backend transkun --beats beat_this_dbn \
  --downbeats-from beat_this --beat-fix regrid --pulse-group 3 --midi-tempo performed -o _staging/yt/out_68
```
Report: the `regrid` info (anchors, each gap with `n_before`, `n_after`, `tau`, `phase_kept`); min / median / max interval
of the regridded eighths; the written time signature and tempo; check result; the MIDI's time signature, number of tempo
events and total length (audio: 220 s); for each 30 s window the count of bass notes (pitch < 50) by eighth index modulo 3
and modulo 6 (operator's consistency test: the same residue must dominate in every window if no pulse was lost).
If the grid is not consistent, report the numbers as they are; do not tune thresholds on this recording.

## Final report

The pytest summary line; each test group pass / fail (no silent loosening; `xfail` with the measured value and reason if a
specified expectation cannot be met); section 5 means and the pieces that changed; section 6 numbers verbatim; the commit
hash(es); every deviation; anything failed or unverified.

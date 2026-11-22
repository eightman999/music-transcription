# Stage 4d: the score pipeline (beats -> meter -> quantisation -> key -> hands -> tidy)

Read `.rdsh/tasks/stage4_common.md` first (rules + score JSON), then `mt/score/` as it exists after stage 4a
(`model.py`, `voices.py`, `write.py`, `check.py`, `fixed.py`), `mt/gt.py`, `mt/cli.py`.

Everything here is a pure function on note lists (dicts with `pitch`, `onset`, `offset`, `velocity`, sorted by (onset, pitch));
no dataset and no learned model is needed for the code or its tests. Stage 4e will measure all of it on real data, and any
component that does not beat its simple baseline there will be replaced by the baseline, so keep each component separate,
small and swappable. Prefer a simple algorithm that is exactly as specified over a clever one.

## You own (may edit / create)

`mt/score/beats.py`, `mt/score/meter.py`, `mt/score/quantize.py`, `mt/score/key.py`, `mt/score/hands.py`, `mt/score/tidy.py`,
`mt/score/pipeline.py`, `mt/cli.py`, `tests/test_score_beats.py`, `tests/test_score_meter.py`, `tests/test_score_quantize.py`,
`tests/test_score_key.py`, `tests/test_score_hands.py`, `tests/test_score_pipeline.py`. You may commit (explicit paths only).
Do not change `mt/score/model.py`, `voices.py`, `write.py`, `check.py`, `fixed.py` except to fix a real bug; report any such fix.

## A. `beats.py`

- `cover(beats, t_min, t_max) -> list[float]`: extend a beat list backwards with its first inter-beat interval and forwards with
  its last one until `beats[0] <= t_min` and `beats[-1] >= t_max`. Returns the new list and the number of beats prepended
  (the caller needs it to shift downbeat indices).
- `beat_position(beats, t) -> float`: position of time `t` in beats (index of the beat at or before `t` plus the linear
  fraction to the next beat). Vectorised with numpy.
- `midi_beats(notes) -> {"beats": [...], "downbeats": [...]}`: a MIDI-only tracker, the "no audio model" candidate.
  1. Onset envelope at 100 frames/s: each note adds `velocity / 127` at its onset frame; smooth with a Gaussian of sigma 20 ms.
  2. Global tempo: autocorrelation of the envelope over lags for 40..240 BPM, each lag weighted by a log-normal prior centred
     at 100 BPM with a standard deviation of one octave; `tau` = best lag.
  3. Beat sequence by dynamic programming (Ellis 2007): `score[t] = env[t] + max over p in [t - 2 tau, t - tau / 2] of
     (score[p] - lam * log((t - p) / tau) ** 2)`, `lam = 100`; backtrack from the best frame in the last `tau` frames.
  4. Downbeats: for each numerator `n` in (2, 3, 4) and phase `k` in `range(n)`: salience of a beat = sum of `velocity` of the
     notes within 50 ms of it, notes with `pitch < 55` counted twice; `contrast(n, k)` = mean salience of beats at phase `k`
     minus mean salience of the other beats. Take the best `(n, k)`; on ties within 5 % prefer 4, then 2, then 3.
  Document clearly that this assumes a roughly steady tempo.
- `load_beat_json(path)`: reads the output of a beat backend (`{"beats": [...], "downbeats": [...]}`).

## B. `meter.py`

`infer_meter(beats, downbeats) -> (numerator, first_downbeat)`: map each downbeat to the index of its nearest beat (ignore a
downbeat farther than 70 ms from every beat). `numerator` = the most common difference between consecutive downbeat indices,
restricted to 2, 3, 4 (if none of them occurs, 4). `first_downbeat` = the most common `index % numerator`. The denominator is
always 4 in Phase 1b. With an empty downbeat list return `(4, 0)`.

## C. `quantize.py`

`quantize(notes, beats) -> list of {"src", "pitch", "onset_tick", "dur_tick"}` (`beats` already covers all notes):

1. `p = beat_position(beats, onset)`. A note with fraction `> 1 - 1/24` belongs to the next beat with fraction 0.
2. Per beat, choose one grid for all onsets in it: binary `{0, 1/4, 1/2, 3/4, 1}` or triplet `{0, 1/3, 2/3, 1}`.
   Cost of a grid = sum of distances of the onset fractions to their nearest grid point. Choose triplet only when
   `cost_triplet < 0.7 * cost_binary` and at least one onset snaps to 1/3 or 2/3; otherwise binary.
   `onset_tick = 12 * beat + round(12 * snapped_fraction)`.
3. End: quantise `offset` (the key release, never a pedal-extended time) the same way using the grid already chosen for the
   beat it falls in (binary if that beat has no onsets). `dur_tick = max(end_tick - onset_tick, step)` where `step` is the
   distance from `onset_tick` to the next point of that beat's grid.
4. Notes of equal pitch on the same `onset_tick`: keep the one with the larger `dur_tick`, drop the others.

## D. `key.py`

`estimate_key_fifths(notes) -> int`: pitch-class histogram weighted by duration (each note capped at 2 s), correlated with the
24 Krumhansl-Kessler major / minor profiles (write the profile constants in the file). A minor key gives the key signature of
its relative major. Map the major tonic pitch class to fifths in the range -6..5 (C 0, G 1, D 2, A 3, E 4, B 5, F -1, B-flat -2,
E-flat -3, A-flat -4, D-flat -5, G-flat -6).

## E. `hands.py`

- `split_fixed(notes, pitch=60) -> list[int]`: staff 1 when `pitch >= 60`, else 2 (the baseline).
- `split_tracking(notes) -> list[int]`: process onset groups (notes whose onsets are within 30 ms of the first note of the group)
  in time order. Keep two hand centres, upper `cu = 72` and lower `cl = 48` initially. For a group sorted by pitch with `m`
  notes, try every split `s` in `0..m` (the lowest `s` notes go to staff 2): cost = sum of `|pitch - cl|` over the lower notes
  + sum of `|pitch - cu|` over the upper notes + 12 for each hand whose notes span more than 14 semitones.
  Take the cheapest split (ties: the split closest to pitch 60). Then move each centre towards the mean pitch of the notes it
  just received: `c += a * (mean - c)` with `a = 1 - exp(-dt / 2.0)`, `dt` = seconds since that hand last received a note
  (first time: `a = 0.5`). Keep `cu - cl >= 7` (if violated, push both apart symmetrically).
  Returns staff numbers in input order.

## F. `tidy.py`

`tidy(doc) -> doc` on a score JSON with staves assigned: per staff, when a note ends before the next onset on that staff and
the gap is at most 3 ticks, lengthen it to that onset (removes spurious 16th rests after slightly detached notes); the end
tick must stay on the allowed grid. Never shortens a note, never changes an onset.

## G. `pipeline.py` and CLI

`make_score(notes, beat_info=None, hands="tracking", source=None) -> doc`:
beats = `beat_info` or `midi_beats(notes)` -> `cover` over all onsets and offsets -> `infer_meter` (shift indices by the number
of prepended beats) -> `quantize` -> `estimate_key_fifths` -> staff by `hands` ("tracking" or "fixed") -> `tidy` ->
`validate_score`. `doc["source"]["method"]` records which beat source and hand method were used.

CLI: `python -m mt.cli transcribe <wav> --backend <detector> --beats fixed|midi|<beat backend name> [--bpm 120] -o <dir>`:
`fixed` is the stage-4a behaviour; `midi` uses `midi_beats`; a beat backend name runs
`beat_backends/<name>/.venv/bin/python beat_backends/<name>/run.py <wav> <dir>/beats.json` as a separate process.
Always writes `notes.json`, `score.json`, `out.musicxml`, `out.mid` and prints the result of `check_musicxml`.

## Tests (synthetic, deterministic, no dataset)

- `cover` / `beat_position`: exact values on a hand-made grid, including times before the first and after the last beat.
- `midi_beats`: a metronomic 4/4 pattern at 90 BPM and one at 132 BPM (bass note on every downbeat, chords on the other beats,
  some 8th notes): beat F-measure against the true grid (`mir_eval.beat.f_measure`, 70 ms) is >= 0.95 and the downbeat
  F-measure >= 0.9; a 3/4 waltz pattern at 120 BPM gives numerator 3.
- `infer_meter`: 4/4 with a one-beat pickup, 3/4, missing and spurious downbeats, empty list.
- `quantize`: with a perfect beat grid, notes played at exact 16ths +- 15 ms land on the right ticks; a beat with three notes at
  0, 1/3, 2/3 +- 10 ms becomes a triplet while the neighbouring beat of straight 8ths stays binary; a tempo curve
  (accelerando, beats given) still gives the right ticks; duplicates are merged; output passes the grid rule.
- `estimate_key_fifths`: a scale-and-cadence passage transposed to every one of the 12 major keys gives the right fifths; A minor
  gives 0, C minor gives -3.
- `split_tracking`: (a) a left-hand accompaniment around C3 and a melody around C5 are separated perfectly; (b) the same
  texture after both hands move up an octave over 20 seconds is still separated with at most 5 % errors, while `split_fixed`
  makes more errors on it; (c) a single melodic line crossing pitch 60 back and forth is not split note by note
  (at most 2 staff changes).
- `make_score` end to end: build a 16-bar two-hand piece from a known score JSON, render it to performance notes with a tempo of
  100 BPM and +-12 ms timing jitter (fixed seed), run `make_score` with the true beats and with `midi_beats`; with the true
  beats the recovered `(pitch, onset_tick, staff)` multiset equals the original; with `midi_beats` at least 90 % of notes have
  the right `onset_tick % 12`. `write_musicxml` + `check_musicxml` report no problem in both cases.

## Run and report

`.venv/bin/python -m pytest -q --ignore=tests/test_compose.py`, then commit. Final report: the pytest summary line verbatim,
for each test group above whether its thresholds were met as specified or had to be changed (with the measured value), every
deviation from this brief, anything unverified. Do not loosen a threshold silently: if an algorithm as specified cannot meet
it, report the measured value and keep the specified threshold in an `xfail` test with the reason.

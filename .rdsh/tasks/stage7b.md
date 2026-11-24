# Stage 7b: compound meters in the score model, writer, checker and metrics

Read `.rdsh/tasks/stage4_common.md` first (rules and the score JSON definition), then `mt/score/model.py`, `quantize.py`,
`meter.py`, `pipeline.py`, `write.py`, `check.py`, `voices.py`, `tidy.py`, `metrics.py`, `readability.py`, `mt/cli.py`,
`scripts/eval_score.py`, `scripts/eval_readability.py` and their tests.
Test command: `.venv/bin/python -m pytest -q --ignore=tests/test_compose.py --ignore=tests/test_smd.py`.

## Why

Today the score JSON allows 2/4, 3/4, 4/4 only. A piece in 6/8 whose beats are tracked at the dotted quarter is written as 2/4
with triplets everywhere (and since stage 6 a beat with onsets at 0 and 2/3 only is not even a triplet). ASAP annotates
6/8, 9/8, 12/8 with 2, 3, 4 beats per bar (beat = dotted quarter) and 3/8 with 3 beats per bar (beat = eighth).

This stage adds the representation and an **explicit** switch. Deciding automatically whether a piece is compound is the next
stage; **defaults do not change here** and nothing is tuned.

## You own (may edit / create)

`mt/score/model.py`, `quantize.py`, `meter.py`, `pipeline.py`, `write.py`, `check.py`, `voices.py`, `tidy.py`, `metrics.py`,
`readability.py`, `from_musicxml.py`, `mt/cli.py`, `scripts/eval_score.py`, `scripts/eval_readability.py`,
`scripts/make_summary_1b.py`, the tests of all these, `tests/score_helpers.py`, `.rdsh/tasks/stage4_common.md` (the score JSON
definition section only), `results/meter_*` (new). You may commit (explicit paths only).
Another agent is working **at the same time** on `scripts/fetch_asap_subset.py`, `tests/test_asap.py`,
`beat_backends/beat_this/asap_folds.json`, `beat_backends/beat_this/NOTES.md` and is creating `data/asap_dev2`, `data/asap_test2`:
do not touch those, do not read results from the two new sets, and do not fix failures in its tests.
`data/asap5` is the test set: run nothing new on it except the regression in section 6.

## 1. Score JSON

`time_signature` may be `[2|3|4, 4]` (simple, as today) or `[6|9|12, 8]` (compound).

- Compound: one beat = one dotted quarter; a bar has `numerator / 3` beats; `first_downbeat < numerator / 3`. Still 12 ticks per
  beat, so an eighth is 4 ticks and a sixteenth 2 ticks. The allowed grid is `tick % 12` in `{0, 2, 4, 6, 8, 10}` for onsets
  and ends. There are no tuplets in compound meters (duplets etc. are not representable; that is accepted).
- Simple meters are unchanged, including the no-mixed-beat rule.
- Helpers: `model.is_compound(doc)`, `model.beats_per_bar(doc)`; `ticks_per_bar` and every place that uses
  `time_signature[0]` as "beats per bar" must go through them (search all of `mt/score/` and `scripts/`).
- Update the definition in `.rdsh/tasks/stage4_common.md`.

## 2. Quantiser, meter, pipeline, CLI

- `quantize(notes, beats, triplets=..., compound=False)`: with `compound=True` every onset and end snaps to the six-step grid
  (`k / 6` of the beat); `triplets` is ignored. The minimum-duration logic follows the same grid.
- `make_score(..., compound=False)`: with `compound=True` the meter step works on the beats as today (beats per bar 2, 3 or 4
  from the downbeats) and the time signature becomes `[3 * beats_per_bar, 8]`. Method string gets `;compound`.
  `tidy` and `assign_voices` work in ticks and need no change beyond what the grid requires (check and say so).
- CLI: `--compound` (flag; default off).

## 3. Writer

Compound measures: quarter length = ticks / 8. A note or rest is split at barlines and at beat boundaries, except that a span
which starts on a beat and covers whole beats may be written as one value when that value is a standard one (dotted quarter =
1 beat, dotted half = 2 beats, dotted whole = 4 beats; 3 beats = dotted half tied to dotted quarter). Inside a beat only
standard values with at most one dot, aligned the usual way (16th = 2 ticks, eighth = 4, dotted eighth = 6 only from the start
of the beat, quarter = 8 at tick 0 or 4). Rests follow the same splitting. Beams: eighths and shorter are beamed within one
beat (use what music21 does for the time signature if that gives this; otherwise set the beams). Everything written for
voice 2 (stage 6b) follows the same rules.
MIDI writer: tick -> time is unchanged (ticks are relative to beats).

## 4. Checker

`check_musicxml` accepts compound documents: measure length `numerator / 2` quarters, every note found with pitch, onset and
written duration (ties merged), note types standard with at most one dot, no tuplets in a compound score, MuseScore load as
today. Add a failing-case test for each new check.

## 5. Metrics (definitions extended, results for simple meters unchanged)

- `metrics.view_from_score` and `evaluate_view`: use beats per bar (not the numerator) for the downbeats and the bar position.
- `metrics._ref_positions`: for a reference whose time signature is compound (`ann["time_signature"]` = [6|9|12, 8] with
  `beats_per_bar` = numerator / 3) the on-grid ticks are `{0, 2, 4, 6, 8, 10}`; otherwise as today.
- New result key `ts_equiv`: the estimate has the same beats per bar as the reference and the same kind (compound or simple).
  `ts_exact` stays strict. (A 3/8 reference, beat = eighth, is "simple with 3 beats per bar": an estimate of 3/4 is equivalent.)
- `readability`: the reference note value in ticks is `12 * score_dur_q * beats_per_quarter`, with `beats_per_quarter` = 1 for
  x/4, 2 for a simple x/8 reference (3/8), 2/3 for a compound reference; the "one beat or longer" subset is unchanged in ticks.
  Triplet-beat metrics are computed for simple references only (`None` for compound references).
- Scope: evaluation scripts keep a named scope `x4` (references with denominator 4: the definition used so far, so that every
  existing table is reproduced) and add `all` (x/4, 3/8 and compound x/8 references). Existing result files keep the `x4`
  means; new tables say which scope they use.

## 6. Regression (mandatory)

- With default arguments nothing changes: re-run `scripts/eval_score.py` and `scripts/eval_readability.py` on `data/asap_dev`
  and on `data/asap5` (both tiers, the methods already in the committed result files) and compare with the committed
  `results/score_*.json` / `results/readability_*.json`, ignoring timing fields and newly added keys: every existing value
  must be identical. Report the comparison (number of values compared, number different). This is the only run allowed on
  `asap5`.
- The byte-identical MusicXML tests of stage 6b stay green.

## 7. Tests (synthetic)

- Model: valid and invalid compound docs (grid, `first_downbeat`, numerator / denominator combinations).
- Quantiser: in compound mode onsets at 0, 1/3, 2/3 -> ticks 0, 4, 8; at 1/6, 1/2, 5/6 -> 2, 6, 10; at 1/4 -> nearest six-step
  position; ends likewise.
- Writer + checker round trips in 6/8, 9/8 and 12/8 with: eighth runs, quarter + eighth, dotted quarter, dotted half across
  two beats, a note tied across a barline, sixteenths, rests in each position, a chord, two voices in one staff;
  `check_musicxml(..., musescore=True)` returns no problem. Plus 20 random compound pieces (as the existing random test does
  for simple meters).
- Metrics: a compound view scored against a compound reference built by hand (bar positions, on-grid sixteenths, `ts_equiv`);
  a simple reference still gives today's numbers on the existing tests.
- Pipeline: `make_score(compound=True)` on a synthetic 6/8 piece (beats = dotted quarters, downbeat every 2) gives `[6, 8]`,
  validates, passes `check_musicxml`.

## 8. Measurement on the development set (reference rows only, no choice)

Add to `eval_score.py`: `oracle_compound` = annotated beats with `compound=True` when the reference is compound and
`compound=False` otherwise (upper bound with the meter kind given), and `rd_default_compound_on` = today's default beats with
`compound=True` for every piece (to see what the switch does when it is wrong). Run on `data/asap_dev`, both tiers, scope
`all`, together with `oracle` and `ours_default`; run `eval_readability.py` for the same methods. Write
`results/meter_asap_dev_<tier>.md` with per-piece and mean `beat_f1`, `downbeat_f1`, `ts_exact`, `ts_equiv`, `subbeat_acc`,
`barpos_acc`, `notevalue_acc`, check problems and MuseScore load. Also export the 6/8 development piece
(`Liszt__Transcendental_Etudes__3`) with `oracle_compound` to `_staging/stage7b/te3_oracle_compound.musicxml` and report its
check result.

## Final report

The pytest summary line; each test group pass / fail as specified (no silent loosening; `xfail` with the measured value and
the reason if the specified rule cannot meet an expectation); the regression comparison counts; the `meter_asap_dev` mean rows
and the per-piece rows of the two out-of-`x4` pieces (3/8 and 6/8) verbatim; how the writer handles beams; the commit hash;
every deviation; anything failed or unverified.

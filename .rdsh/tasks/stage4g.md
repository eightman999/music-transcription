# Stage 4g: two measured ablations (downbeat-anchored meter, key profiles)

Read `.rdsh/tasks/stage4_common.md` first (rules + score JSON), then `mt/score/meter.py`, `beats.py`, `pipeline.py`, `key.py`,
`mt/score/metrics.py`, `scripts/eval_score.py`, `scripts/make_summary_1b.py`, and `results/score_asap5_gt.md`.

## Why

Measured on `data/asap5`, tier `gt` (means over 5 pieces): with annotated beats (`oracle`) the bar-position accuracy is 0.889;
with the audio beat tracker (`ours_audio`) it is 0.269. Part of the loss is ours, not the tracker's: the tracker's own
downbeats score F1 0.654 / 0.743 / 0.706 / 0.397 / 0.844 on the five pieces (`raw_tracker_downbeat_f1`), but after
`infer_meter` forces one numerator and one phase for the whole piece, the score's downbeats score 0.515 / 0.245 / 0.450 /
0.281 / 0.533. One missing or extra beat shifts every later bar. Separately, the key signature is wrong on one piece
(Beethoven: +2 estimated, +1 annotated) while the MuseScore baseline gets 5/5.

These are experiments. Each new variant is an option next to the existing behaviour; the numbers decide.

## You own (may edit / create)

`mt/score/meter.py`, `mt/score/key.py`, `mt/score/pipeline.py`, `mt/cli.py`, `scripts/eval_score.py`,
`scripts/make_summary_1b.py`, `tests/test_score_meter.py`, `tests/test_score_key.py`, `tests/test_score_pipeline.py`,
`tests/test_eval_score.py`, `results/score_asap5_*`, `results/phase1b_summary.md`, `README.md` (Phase 1b section only).
Do not change `mt/score/metrics.py` (the metric definitions stay fixed while variants are compared), `write.py`, `check.py`,
`model.py`, `quantize.py`. You may commit (explicit paths only).

## A. `meter.anchor_beats(beats, downbeats) -> (beats2, numerator, first_downbeat)`

1. Map each tracker downbeat to the index of its nearest beat; ignore one farther than 70 ms from every beat; deduplicate.
2. `numerator` = the most common difference between consecutive downbeat indices among 2, 3, 4 (none of them: 4), exactly as
   `infer_meter` does today.
3. Rebuild the beat list segment by segment between consecutive downbeats `(i, j)` with `k = j - i` beats:
   `m = max(1, round(k / numerator))` bars. If `k == m * numerator`, keep the tracker's beats of that segment unchanged.
   Otherwise replace the beats strictly between the two downbeats by `m * numerator - 1` equally spaced times.
4. Beats before the first downbeat and after the last downbeat are kept unchanged.
5. `first_downbeat` = (number of beats before the first mapped downbeat) mod `numerator`.
   After this, every mapped tracker downbeat is a bar start of the regular grid.
With fewer than two usable downbeats, return the input beats and `infer_meter`'s result.

`make_score(..., meter="global")` keeps today's behaviour; `meter="anchored"` uses `anchor_beats` before `cover`
(remember that `cover` may prepend beats: shift `first_downbeat` accordingly). `doc["source"]["method"]` records the meter mode.
CLI: `--meter global|anchored`.

Tests (synthetic): a 4/4 grid with one beat deleted in bar 5 and one beat inserted in bar 9, true downbeats given: after
anchoring every true downbeat is a bar start, while `infer_meter` on the same input leaves later downbeats off the grid;
a clean grid is returned unchanged; a segment of `2 * numerator` beats (one missing downbeat) stays unchanged and becomes two
bars; fewer than two downbeats falls back.

## B. `key.estimate_key_fifths(notes, profile="krumhansl")`

Add the profiles `"temperley"` (Temperley-Kostka-Payne), `"aarden"` (Aarden-Essen), `"bellman"` (Bellman-Budge). Take the
weights from `music21.analysis.discrete` (the classes `KrumhanslSchmuckler`, `TemperleyKostkaPayne`, `AardenEssen`,
`BellmanBudge`, method `getWeights("major" / "minor")`): print them once and paste them into `key.py` as constants with a
comment naming the music21 class, and add a test asserting that each constant equals music21's weights (so a typo cannot
survive). Check first that the existing Krumhansl constants equal music21's `KrumhanslSchmuckler` weights; if they differ,
report the difference and keep the existing ones.

## C. Evaluation

- `scripts/eval_score.py`: add the method `ours_audio_anchored` (= `ours_audio` with `meter="anchored"`, same held-out
  checkpoints) and `ours_audio_final0_anchored` (reference only, same labelling and exclusion as `ours_audio_final0`).
- Add a key-profile table, independent of beats: for each piece and each of the four profiles, the estimated fifths and whether
  it equals the annotation, computed on the tier's input notes; stored in the result JSON under `key_profiles` and shown as a
  table in the `.md` and in the summary.
- Summary: a section "採否" that applies these rules mechanically to the `gt` tier and prints the numbers used:
  - meter: adopt `anchored` when its mean `barpos_acc` is higher than `global`'s **and** its mean `downbeat_f1` is not lower;
    otherwise keep `global`. Also print mean `beat_f1` and `subbeat_acc` of both, and the same four numbers for the
    `transkun` tier, so that a regression elsewhere is visible.
  - key: adopt the profile with the most exact matches over the five pieces; on a tie keep `krumhansl`.
  The section must say that five pieces are too few to generalise and that these choices were made on the evaluation set
  itself (no separate validation set).

## D. Apply the decisions

After the measurement, set the defaults of `make_score` (and the CLI) to the adopted meter mode and key profile, and make
`ours_midi` / `ours_audio` in `eval_score.py` name the variants explicitly so that the tables keep comparing fixed variants
regardless of the defaults (i.e. `ours_audio` stays "global meter, krumhansl key", and a new row `ours_default` shows
`make_score` with its defaults and the held-out audio beats). Re-run both tiers and the summary once more.

## Run

1. `.venv/bin/python -m pytest -q --ignore=tests/test_compose.py --ignore=tests/test_smd.py`
2. `.venv/bin/python scripts/eval_score.py --dataset data/asap5 --tier gt`
3. `.venv/bin/python scripts/eval_score.py --dataset data/asap5 --tier transkun`
4. `.venv/bin/python scripts/make_summary_1b.py`
5. Apply section D, repeat 1-4, commit.

## Final report

The pytest summary line; the mean rows of both tables verbatim (final run); the per-piece `downbeat_f1`, `barpos_acc`,
`beat_f1` for `ours_audio` vs `ours_audio_anchored`; the key-profile table; the "採否" section verbatim; the defaults you set;
whether the Krumhansl constants matched music21; every deviation; anything failed or unverified. Every check must still show
0 problems and MuseScore loading for all outputs: report the counts.

# Stage 5a: a development set for beat work (so that tuning does not happen on the test pieces)

Read `.rdsh/tasks/stage4_common.md` first (its rules apply; "stage 4" there means all Phase 1b work), then
`scripts/fetch_asap_subset.py`, `tests/test_asap.py`, `scripts/eval_score.py`, `scripts/make_summary_1b.py`,
`beat_backends/beat_this/NOTES.md`, `beat_backends/beat_this/asap_folds.json`, `beat_backends/beat_this/setup.sh`.

## Why

All Phase 1b numbers so far are on `data/asap5`, and two design choices (anchored meter, Temperley key profile) were already
made on those same five pieces. The next stage will try several beat post-processing ideas; choosing among them on the same
five pieces again would make the reported numbers meaningless. From now on: **`data/asap_dev` is for choosing, `data/asap5` is
the test set and is only evaluated, never used to choose.**

## You own (may edit / create)

`scripts/fetch_asap_subset.py`, `tests/test_asap.py`, `scripts/eval_score.py`, `scripts/make_summary_1b.py`,
`tests/test_eval_score.py`, `beat_backends/beat_this/asap_folds.json`, `beat_backends/beat_this/NOTES.md`, `data/asap_dev/`,
`data/models/beat_this/` (new checkpoints only), `results/score_asap_dev_*`, `results/detect_asap_dev.*`, `README.md`
(Phase 1b section only). You may commit (explicit paths only).
Another agent is working at the same time on `mt/score/beat_fix.py`, `mt/score/pipeline.py`, `mt/cli.py`,
`beat_backends/beat_this/run.py`, `beat_backends/beat_this_dbn/`, and tests named `tests/test_score_beat_fix.py`,
`tests/test_score_pipeline.py`: do not touch those. Do not change `mt/score/metrics.py`.

## A. `fetch_asap_subset.py`: selection options

Keep the current behaviour as the default (it must still select exactly the five `asap5` pieces; the existing test stays).
Add:

- `--exclude-manifest <manifest.json>` (repeatable): skip every row whose piece folder (`folder` column) belongs to a piece in
  that manifest (the same composition in another performance must not be in both sets).
- `--allow-key-changes`: drop the "exactly one key signature" condition (the one-time-signature condition stays).
  With several key signatures, `key_fifths` in `ann.json` is that of the first one and `ann.json` gets `"key_changes": true`.
- `--one-per-piece`: instead of "one per composer", pick the first qualifying performance of each piece folder.

The development set is then:
`fetch_asap_subset.py --out data/asap_dev --exclude-manifest data/asap5/manifest.json --allow-key-changes --one-per-piece --n 20`

The operator expects nine pieces from this (Beethoven sonata movements 12-1, 16-1, 18-1, 5-1; Chopin Polonaise op. 53;
Liszt Concert Etude S145/1 and Transcendental Etude 3; Schubert Impromptu op. 90 no. 4; Schumann Toccata), about 47 minutes
and 500 MB of audio. That list comes from a quick manual reading, not from running the rule: report what the rule really
gives, and if it differs, explain which condition causes each difference rather than adjusting the rule to match.
Check free disk space first (about 18 GB free; stop if less than 5 GB would remain).

## B. Held-out beat checkpoints for the development pieces

Extend `beat_backends/beat_this/asap_folds.json` with the development slugs, derived exactly as documented in `NOTES.md` for
the first five (split file of `beat_this_annotations`; `fold: null` when a piece is absent from the split file, in which case
`final0` is used). Download the additional `fold<N>` checkpoints that are needed with `setup.sh`. Update `NOTES.md`.

## C. Evaluation scripts for any dataset

`scripts/eval_score.py --dataset <dir>` must work for any dataset directory with the `asap5` layout: all cache and output
paths use the directory's base name (`out/score/<name>/...`, `out/beats/<name>/...`, `results/score_<name>_<tier>.*`).
Check for hard-coded `asap5` and remove it. `scripts/make_summary_1b.py` gets `--dataset <name>` (default `asap5`) and writes
`results/phase1b_summary.md` for `asap5` and `results/phase1b_summary_<name>.md` otherwise.
Re-running on `data/asap5` must reproduce the committed `results/score_asap5_*.json` exactly (compare the JSON files
before / after, ignoring timing fields; report the comparison).

## D. Baseline numbers on the development set

1. `.venv/bin/python scripts/eval_detect.py --dataset data/asap_dev --backends transkun`
2. `.venv/bin/python scripts/eval_score.py --dataset data/asap_dev --tier gt`
3. `.venv/bin/python scripts/eval_score.py --dataset data/asap_dev --tier transkun`
4. `.venv/bin/python scripts/make_summary_1b.py --dataset asap_dev`

## Final report

The pytest summary line (`.venv/bin/python -m pytest -q --ignore=tests/test_compose.py --ignore=tests/test_smd.py`); the
selected development pieces with duration, notes, label coverage, time signature, held-out checkpoint; `du -sh data/asap_dev`
and remaining free space; the mean rows of both development tables verbatim; per piece on the development set, for
`ours_audio` (global meter) and `ours_audio_anchored`: beat F1, downbeat F1, bar-position accuracy, and the raw tracker
beat / downbeat F1; the key-profile table on the development set; whether the two earlier choices (anchored meter, Temperley
profile) would also have been made on the development set by the same mechanical rules (state the numbers; do not change
any default); the asap5 reproduction check; the commit hash; every deviation; anything failed or unverified.

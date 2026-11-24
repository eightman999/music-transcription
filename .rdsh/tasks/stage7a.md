# Stage 7a: development and test pieces for meter work (compound meters, fast 3/4)

Read `.rdsh/tasks/stage4_common.md` first (its rules apply), then `.rdsh/tasks/stage5a.md` (how `data/asap_dev` was built; this
stage does the same for two more sets), `scripts/fetch_asap_subset.py`, `tests/test_asap.py`, `scripts/add_score_labels.py`,
`scripts/eval_detect.py`, `beat_backends/beat_this/NOTES.md`, `beat_backends/beat_this/asap_folds.json`.
Test command: `.venv/bin/python -m pytest -q --ignore=tests/test_compose.py --ignore=tests/test_smd.py`.

## Why

The next experiment adds compound meters (6/8, 9/8, 12/8) and a correction of the beat level (fast 3/4 tracked one beat per
bar). `data/asap5` (test) has no such piece and `data/asap_dev` only one 3/8, one 6/8 and one fast 3/4. The MAESTRO test split
has no other usable compound piece, so these sets take recordings from the MAESTRO train / validation splits. Consequence, to
be written into both manifests (`"detector_leak": true` and a sentence in `selection_rule`): the note detectors were trained on
these recordings, so the `transkun` tier is optimistic there; the `gt` tier and the beat tracker (held-out checkpoints) are not
affected.

## You own (may edit / create)

`scripts/fetch_asap_subset.py`, `tests/test_asap.py`, `beat_backends/beat_this/asap_folds.json`, `beat_backends/beat_this/NOTES.md`,
`data/asap_dev2/`, `data/asap_test2/` (new), `data/models/beat_this/` (new checkpoints only), new `*.labels.json` in the two new
sets, `results/detect_asap_dev2.*`, `results/detect_asap_test2.*`. You may commit (explicit paths only; never dataset files).
Another agent is working **at the same time** on `mt/score/*.py`, `mt/cli.py`, `scripts/eval_score.py`,
`scripts/eval_readability.py`, `scripts/make_summary_1b.py` and their tests: do not touch those, and do not fix failures in
its tests (re-run later, report what you saw). Never modify or delete an existing file under `data/`.

## A. Selection by explicit list

Add to `fetch_asap_subset.py` (the default behaviour and both existing selections must stay exactly as they are; the existing
tests stay):

- `--folders <f1,f2,...>` (or `--folders-file`): take, for each listed piece folder in the given order, the first performance
  (rows sorted by `midi_performance`) that has a MAESTRO v3 row **in any split**, empty `start` / `end`, is aligned, has exactly
  one time signature, and a MAESTRO duration within `--min-duration` / `--max-duration` (defaults 90 / 420 as today). With
  `--folders` the one-key-signature condition is dropped (`key_changes` as in stage 5a) and no other selection rule applies.
  A listed folder with no qualifying performance is an error naming the folder and the failed condition.
- The manifest records per piece the MAESTRO split and the ASAP time signature string.

The two sets (operator's lists; assignment was made mechanically by alternating through the sorted candidates of each time
signature, before looking at any result). Expected MAESTRO durations in seconds are given so that you can see at once if the
rule picked something else; a difference is reported, not "fixed":

`data/asap_dev2` (`--min-duration 60 --max-duration 600`):
`Beethoven/Piano_Sonatas/4-1` (6/8, 333), `Chopin/Ballades/3` (6/8, 418),
`Liszt/Gran_Etudes_de_Paganini/2_La_campanella` (6/8, 282), `Bach/Prelude/bwv_874` (12/8, 153), `Chopin/Barcarolle` (12/8, 520),
`Beethoven/Piano_Sonatas/27-1` (3/4, 309), `Chopin/Etudes_op_25/5` (3/4, 182), `Chopin/Scherzos/31` (3/4, 581),
`Rachmaninoff/Preludes_op_23/4` (3/4, 281), `Schubert/Moment_Musical_no_1` (3/4, 351).

`data/asap_test2` (same duration limits):
`Chopin/Ballades/2` (6/8, 341), `Chopin/Berceuse_op_57` (6/8, 256), `Beethoven/Piano_Sonatas/23-1` (12/8, 593),
`Chopin/Etudes_op_10/10` (12/8, 125), `Schubert/Piano_Sonatas/894-2_no_repeat` (3/8, 411),
`Beethoven/Piano_Sonatas/31-1` (3/4, 363), `Chopin/Scherzos/20` (3/4, 506), `Chopin/Scherzos/39` (3/4, 433),
`Schubert/Impromptu_op.90_D.899/2` (3/4, 223).

About 110 minutes, roughly 1.2 GB of audio. Check free disk space first (stop if less than 10 GB would remain). The download
path (single members of the MAESTRO zip via `remotezip`, IPv4 forced) is the one the script already uses.

## B. Held-out beat checkpoints

Extend `asap_folds.json` for all 19 pieces exactly as documented in `NOTES.md` (`fold: null` -> `final0`), download missing
`fold<N>` checkpoints with `setup.sh`, update `NOTES.md`.

## C. Labels, detection, beat caches

1. `scripts/add_score_labels.py --dataset data/asap_dev2` and `--dataset data/asap_test2` (its mandatory consistency check
   must pass; if it fails for a piece, report it and continue with the others).
2. `scripts/eval_detect.py --dataset data/asap_dev2 --backends transkun`, the same for `asap_test2` (this fills the detection
   cache the score evaluation needs).
3. Beat caches for both sets and both beat backends with each piece's held-out checkpoint: call the cache-filling functions of
   `scripts/eval_score.py` (`piece_checkpoint`, `variant_beat_info(..., "hybrid")`) from a small throw-away loop in `_staging/`.
   **Do not run the score evaluation** (`eval_score.py`, `eval_readability.py`) on either new set: the other agent is changing
   those scripts, and `asap_test2` must not be evaluated before the choice is fixed.

## Final report

The pytest summary line; for both sets a table of the pieces: slug, performance, MAESTRO split, duration, expected duration,
notes, time signature, beats per bar, number of key signatures, label coverage (labelled / gt notes), held-out checkpoint,
Transkun onset F1; `du -sh` of both sets and the remaining free space; confirmation that the default selection still gives
the five `asap5` pieces and the stage-5a command still gives the ten `asap_dev` pieces (test or dry run); the commit hash;
every deviation; anything failed or unverified.

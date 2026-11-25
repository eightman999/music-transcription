# Stage 12d: evaluation on real orchestral recordings with reference notes (PHENICX-Anechoic), merge gap decided there

Continues `.rdsh/tasks/stage12c.md` (commit a67b026). Same rules (`.rdsh/tasks/stage4_common.md`), same prohibitions
(explicit-path commits only; nothing under `_staging/`, `data/`, `out/`, `backends/yourmt3/vendor/` committed; nothing
run on `data/asap5` or `data/asap_test2`; nothing installed or downloaded; do not touch `compose/`, `config/`,
`songs/`, `tests/test_compose.py`, `ledger.jsonl`, `data/stems`, `mt/synth.py`, `mt/schema.py`, `mt/backends.py`,
`mt/score/*`). Do not run the `yourmt3` backend (all detections exist).

## What exists (operator)

- The operator approved downloading PHENICX-Anechoic (Zenodo record 840025, `PHENICX-Anechoic.zip`, 763,716,294
  bytes, md5 `7fec47568263476ecac0103aef608629`, verified). Its Readme: CC BY-NC-SA 3.0, non-commercial, annotations
  not to be redistributed or modified. **Nothing of it, and nothing derived from it (mixes, reference JSON, detections,
  note lists), is committed; result files contain statistics only.** Extracted (audio and annotations only) at
  `data/phenicx/PHENICX-Anechoic/`.
- Four orchestral excerpts, 10 - 39 separately recorded tracks each, note annotations (onset, offset, note name) per
  instrument: beethoven (20 tracks, 191 s, 3,075 notes), bruckner (39, 87 s, 2,789), mahler (30, 132 s, 2,822),
  mozart (10, 227 s, 2,724).
- **Split, fixed before any measurement: development = beethoven, bruckner; test = mahler, mozart.**
- `out/phenicx/` (git-ignored) already holds `<piece>.wav` (mono sum of all tracks, peak 0.9), `<piece>.gt.json` and
  `det/<piece>.<backend>.json` for `basic_pitch`, `transkun`, `yourmt3` (the two test pieces may still be finishing
  when you start: do not start a backend yourself; wait for the files).
- Operator's scripts to copy (keep the definitions exactly):
  `/private/tmp/claude-501/-Users-eightman-dev/ca983d25-977d-4820-8064-921331277a96/scratchpad/phx/make_phenicx.py`,
  `.../phx/eval_phx.py`, `.../phx/merge_grid.py`.

## Definitions (fixed)

- Reference events: reference notes of the same pitch whose onsets lie within 0.05 s are one event.
- Onset score: same pitch, onset within 80 ms, each event used once (also reported at 150 ms). Frame score: 10 ms grid
  of sounding pitches. "Pieces per reference note": detected notes of the same pitch that overlap a reference event,
  mean over the events that have at least one. Recall below C3. Family right: of the detected notes matched at an
  onset, the share whose instrument family (Strings -> strings; Reed, Pipe -> woodwind; Brass -> brass) is among the
  families playing that event.
- Rules written before the measurement: (1) the multi-instrument configuration is the better of "YourMT3+ restricted +
  merge" and "fused + merge" by the mean onset F1 of the two development pieces (difference below 0.01: by frame F1);
  (2) the merge stays the default only if it does not lower the development mean onset F1 by more than 0.01 and lowers
  the pieces per reference note.

## Operator's development results (your scripts must reproduce them; report any difference as it is)

Mean of beethoven and bruckner:

| configuration | onset F1 | P | R | F1 at 150 ms | frame F1 | pieces | recall below C3 | family right |
|---|---|---|---|---|---|---|---|---|
| transkun | 0.432 | 0.815 | 0.298 | 0.441 | 0.159 | 1.44 | 0.457 | - |
| basic_pitch | 0.546 | 0.612 | 0.493 | 0.623 | 0.711 | 1.75 | 0.369 | - |
| basic_pitch + merge (gap 0.3) | 0.508 | 0.673 | 0.409 | 0.583 | 0.712 | 1.35 | 0.315 | - |
| yourmt3 | 0.605 | 0.636 | 0.582 | 0.617 | 0.532 | 1.94 | 0.482 | 0.864 |
| yourmt3 restricted | 0.607 | 0.642 | 0.580 | 0.619 | 0.523 | 1.91 | 0.479 | 0.874 |
| yourmt3 restricted + merge (gap 0.3) | 0.588 | 0.704 | 0.511 | 0.601 | 0.538 | 1.56 | 0.424 | 0.874 |
| fused | 0.639 | 0.596 | 0.691 | 0.664 | 0.674 | 1.93 | 0.599 | 0.844 |
| fused + merge (gap 0.3) | 0.626 | 0.654 | 0.604 | 0.653 | 0.688 | 1.56 | 0.523 | 0.842 |

- Rule (1): fused (0.626 against 0.588 with the merge; 0.639 against 0.607 without).
- Rule (2): with the stage 12b numbers (gap 0.3 s, 6 dB) the merge lowers the fused onset F1 by 0.013: **it fails the
  rule**. Of the 2,764 pairs of consecutive fused notes of one instrument and pitch with a gap of at most 0.3 s, 1,778
  (64 %) have a reference onset at the second note: real orchestral music repeats notes far more than the synthetic
  clips did (by gap: overlapping 0.54, 0 - 0.05 s 0.45, 0.05 - 0.1 s 0.80, 0.1 - 0.3 s 0.74).
- The two numbers of the merge on the development pieces (fused notes; onset F1 mean, per piece, pieces):

| gap (s) | dip (dB) | onset F1 | beethoven / bruckner | frame F1 | pieces |
|---|---|---|---|---|---|
| no merge | | 0.639 | 0.640 / 0.638 | 0.674 | 1.93 |
| 0.05 | 1.5 | 0.643 | 0.647 / 0.640 | 0.674 | 1.87 |
| 0.05 | 3.0 | 0.648 | 0.650 / 0.647 | 0.674 | 1.80 |
| 0.05 | 4.5 | 0.654 | 0.653 / 0.655 | 0.675 | 1.73 |
| **0.05** | **6.0** | **0.655** | 0.652 / 0.658 | 0.675 | 1.66 |
| 0.10 | 1.5 | 0.643 | 0.647 / 0.640 | 0.674 | 1.86 |
| 0.10 | 3.0 | 0.647 | 0.646 / 0.647 | 0.676 | 1.78 |
| 0.10 | 4.5 | 0.647 | 0.640 / 0.654 | 0.678 | 1.69 |
| 0.10 | 6.0 | 0.642 | 0.626 / 0.657 | 0.680 | 1.61 |
| 0.30 | 1.5 | 0.642 | 0.646 / 0.638 | 0.675 | 1.86 |
| 0.30 | 3.0 | 0.642 | 0.640 / 0.644 | 0.680 | 1.75 |
| 0.30 | 4.5 | 0.637 | 0.623 / 0.651 | 0.684 | 1.65 |
| 0.30 | 6.0 | 0.626 | 0.600 / 0.652 | 0.688 | 1.56 |

  **Choice (highest development mean onset F1): gap 0.05 s, dip 6.0 dB.** It passes rule (2) (+0.016, pieces 1.93 ->
  1.66).

## You own (may edit / create)

`mt/ensemble.py` (the constant `MERGE_GAP` only), `tests/test_ensemble.py`, `tests/test_tracks.py` (only where a test
depends on the old gap), `scripts/make_phenicx.py`, `scripts/eval_phenicx.py` (new), `scripts/
eval_ensemble_cleanup.py` (only if it needs the old gap to keep reproducing its stage 12b table: then pass 0.3
explicitly there and say so in its output), `results/phenicx_*` (new), `results/ensemble_cleanup.md` (one added
sentence), `README.md`. You may commit.

Test command: `.venv/bin/python -m pytest -q --ignore=tests/test_compose.py --ignore=tests/test_smd.py
--ignore=tests/test_yourmt3_backend.py` (before your change: `1033 passed, 2 xfailed`).

## Steps, in this order

1. `scripts/make_phenicx.py` (the operator's script; `<dataset dir> <out dir>`), `scripts/eval_phenicx.py`:
   `--dir out/phenicx --pieces beethoven bruckner [--grid] [--out-md FILE --out-json FILE]`; the configuration table
   (with the module's current merge numbers for the "+ merge" rows) and, with `--grid`, the pair statistics and the
   grid above. The grid sets the two numbers through function arguments or by temporarily setting the module
   constants and restoring them; say which.
2. Run it on the two development pieces **with the stage 12b numbers (0.3 / 6.0) still in place**: it must reproduce
   the two tables above. Write `results/phenicx_dev.md` + `.json` (both tables, the pair statistics, the rules, the
   choice) and `results/phenicx_choice.json` (`{"configuration": "fused + merge", "merge_gap": 0.05,
   "merge_dip_db": 6.0, "chosen_on": ["beethoven", "bruckner"], "test": ["mahler", "mozart"]}`).
3. Set `MERGE_GAP = 0.05` in `mt/ensemble.py`. Update the tests that depend on the gap (a held tone cut into touching
   or overlapping pieces is still merged; pieces 0.1 s apart on a held tone are **not** merged any more; say which
   tests changed). The stage 12b synthetic measurements in `results/ensemble_cleanup.*` were made with 0.3: keep them
   as they are and add one sentence to the `.md` that the default gap is 0.05 since stage 12d and why (pointer to
   `results/phenicx_dev.md`).
4. README: the evaluation on real orchestral recordings (dataset, licence, split, where the results are), the two
   findings (fusing helps on real orchestral audio although it did not on the synthetic clips; the 0.3 s gap merged
   real repeated notes, the default is now 0.05 s).
5. Full test suite, then **commit 1** (code, scripts, development results, choice).
6. Only after commit 1: run `scripts/eval_phenicx.py` **once** on `mahler mozart` (no `--grid`), write
   `results/phenicx_test.md` + `.json` (the configuration table per piece and mean, the commit hash the choice was
   fixed in, and for the chosen configuration the comparison with "fused" without merge and with "yourmt3
   restricted + merge"), **commit 2**. Whatever the test numbers are, change nothing afterwards.
7. The result files state: anechoic recordings mixed by plain summation (no hall, no reverberation), four excerpts,
   so these numbers are not concert recordings; the reference is one note per instrument section; whether the two
   detectors saw this dataset in training was not checked.

## Final report

The pytest summary line; which tests changed and why; whether the development tables were reproduced (differences as
they are); the test table (per piece and mean) for all configurations; the two commit hashes (Conventional Commits,
each ending with `Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>`); every deviation; anything failed or
unverified.

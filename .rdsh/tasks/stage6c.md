# Stage 6c: choose the readability settings on the development set, then report on the test set

Read `.rdsh/tasks/stage4_common.md` (rules), `.rdsh/tasks/stage6a.md` and `.rdsh/tasks/stage6b.md` (what exists), the code
both stages left (`mt/score/readability.py`, `scripts/eval_readability.py`, `mt/score/pipeline.py`, `voices.py`, `tidy.py`,
`quantize.py`), `scripts/eval_score.py`, `scripts/make_summary_1b.py`.
Test command: `.venv/bin/python -m pytest -q --ignore=tests/test_compose.py --ignore=tests/test_smd.py`.

## Discipline

- **Choose on `data/asap_dev` only** (tier `gt`). `data/asap5` is evaluated once at the end with whatever was chosen. Do not
  look at any asap5 readability number before both choices are fixed and written down, and do not revise them afterwards; an
  observation that another variant would have done better on asap5 is reported as an observation.
- No new variants, no threshold changes: the variants below are the whole experiment.
- `mt/score/metrics.py` and `mt/score/readability.py` (metric definitions) do not change. A bug in `readability.py` is
  reported with a failing example before it is fixed, and all numbers are then recomputed.

## You own (may edit / create)

`scripts/eval_score.py`, `scripts/eval_readability.py`, `scripts/make_summary_1b.py`, `tests/test_eval_score.py`,
`tests/test_summary.py`, `mt/score/pipeline.py` and `mt/cli.py` (defaults only), `tests/test_score_pipeline.py` (expected
defaults only), `results/score_*`, `results/readability_*`, `results/readability_choice.json` (new),
`results/phase1b_summary*.md`, `README.md` (Phase 1b section only). You may commit (explicit paths only).

## Variants

All with today's default beat configuration (the beats of `ours_default`: DBN beats + plain downbeats, held-out checkpoint per
piece, global meter, tracking hands, Temperley key). Method name `rd_<triplets>_<voices>_g<max_gap>`:

- Step 1 (triplet rule; voices `single`, `max_gap` 3): `rd_t0_single_g3` (= today's default, must equal `ours_default`
  before the defaults change: verify on one piece that the two `score.json` are identical), `rd_both_single_g3`,
  `rd_none_single_g3`.
- Step 2 (with the triplet rule chosen in step 1, called `T`): `rd_T_<voices>_g<gap>` for voices in
  `single, sustain3, sustain6` and gap in `3, 6, 12` (nine variants, one of which already exists from step 1).

For reading only (not used by the rules, except the guard in step 2): the same variants with annotated beats, named
`ord_<triplets>_<voices>_g<max_gap>` (the beats of the existing method `oracle`).

`eval_score.py` builds them like its other methods (cached under `out/score/<dataset>/<tier>/<method>/<slug>/`, with the
checks and the MuseScore load as for every method). `eval_readability.py` evaluates them; extend its output with a column for
the checks if useful, but the metric code stays as it is.

## Choice rules (mechanical; `asap_dev`, tier `gt`, the in-scope pieces; write the numbers used into
`results/readability_choice.json` and into `results/phase1b_summary_asap_dev.md`, section "読みやすさの設定の採否")

**Step 1, triplets.** Pooled triplet-beat F1 (pooled counts over pieces; an undefined F1 counts as 0).
Candidates are the variants whose mean `subbeat_acc` (from `eval_score.py`) is not more than 0.002 below that of
`rd_t0_single_g3`. Among them the highest pooled F1 wins; it replaces `t0` only when its pooled F1 exceeds t0's by more than
0.02. Within 0.01 of the best, prefer `both` over `t0` over `none`.

**Step 2, voices and gap.** Rank the nine variants by mean `notevalue_acc`. The best one replaces `(single, 3)` only when all
of these hold:
1. its mean `notevalue_acc` exceeds that of `(single, 3)` by more than 0.01;
2. its mean `voice_link_f1` is not more than 0.01 below that of `(single, 3)`;
3. with annotated beats (`ord_` twin) its mean `notevalue_acc` is not below that of the `ord_` twin of `(single, 3)`;
4. every output of the variant on `asap_dev` (both tiers) passes the checks with 0 problems and loads in MuseScore.
If the best fails a condition, try the next in rank (state which condition failed). Within 0.005 of the best mean
`notevalue_acc`, prefer `single` over `sustain6` over `sustain3`, then the smaller gap.

For both steps the summary shows, per variant: the means, the per-piece values, the pooled triplet counts, `notevalue_acc`,
`notevalue_short`, `notevalue_long`, `notevalue_acc_long`, the voice-link P / R / F1, the share of notes in voice 2, the
`xml_stats` per 100 notes next to the reference score's, and how many pieces improve / worsen against today's default.
State the number of pieces, that two of them are the same composition, that one piece (`Toccata_repeat`) has labels for only
27 % of its notes, and that this is a small sample.

## Then

1. Set the defaults of `make_score` and the CLI to the chosen values (`triplets`, `voices`, `max_gap`). `ours_default`
   follows the defaults. Keep `rd_t0_single_g3` as the name of the previous default.
2. Run on `data/asap_dev` (both tiers): `eval_score.py`, `eval_readability.py` for `oracle`, `rd_t0_single_g3`,
   `ours_default` and the twelve / nine variants as needed for the tables.
3. Run on `data/asap5`, once, both tiers: `eval_score.py` (all its existing methods plus `rd_t0_single_g3` and all step-1 /
   step-2 variants) and `eval_readability.py`. In `results/phase1b_summary.md` add the section
   "読みやすさ: 開発セットで選んだ設定のテスト結果": the chosen setting next to the previous default (`rd_t0_single_g3`), means
   and per piece, both tiers, readability metrics and the existing metrics (`beat_f1`, `downbeat_f1`, `subbeat_acc`,
   `barpos_acc`, `hand_acc`); the other variants' means labelled "参考 (選択には不使用)".
4. Checks: report for both datasets and both tiers how many outputs have 0 problems and load in MuseScore, per method.
5. Run the test command; commit.

## Final report

The pytest summary line; the step-1 table and decision with the numbers the rule used; the step-2 ranking table (all nine,
means and per piece `notevalue_acc`) and the decision, including each condition's numbers; the asap5 table (chosen vs previous
default, per piece and mean, both tiers); the other variants' asap5 means; check / MuseScore-load counts; the defaults you
set; the commit hash; every deviation; anything failed or unverified.

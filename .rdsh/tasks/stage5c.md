# Stage 5c: choose the beat post-processing on the development set, then report on the test set

Read `.rdsh/tasks/stage4_common.md` (rules), `.rdsh/tasks/stage5b.md` (what the candidates are), `mt/score/beat_fix.py`,
`mt/score/pipeline.py`, `beat_backends/beat_this_dbn/NOTES.md`, and the evaluation scripts as left by stage 5a.

## Discipline

- **Choose on `data/asap_dev` only.** `data/asap5` is evaluated once at the end, with whatever was chosen, and its numbers are
  reported next to the old ones. Do not look at asap5 results before the choice is fixed and written down, and do not revise the
  choice afterwards. If you notice after the test run that another variant would have been better on asap5, report that as an
  observation; the choice stands.
- No new variants, no threshold changes. The eight variants below are the whole experiment.
- `mt/score/metrics.py` does not change.

## You own (may edit / create)

`scripts/eval_score.py`, `scripts/make_summary_1b.py`, `tests/test_eval_score.py`, `mt/score/pipeline.py` and `mt/cli.py`
(defaults only), `tests/test_score_pipeline.py` (expected defaults only), `results/score_*`, `results/phase1b_summary*.md`,
`README.md` (Phase 1b section only). You may commit (explicit paths only).

## Variants (all with the held-out checkpoint per piece, hands = tracking, key = temperley)

Beat source x beat fix x meter mode:

| name | beat backend | `beat_fix` | `meter` |
|---|---|---|---|
| `bt_none_global` | beat_this | none | global |
| `bt_none_anchored` (= today's default) | beat_this | none | anchored |
| `bt_dedupe_anchored` | beat_this | dedupe | anchored |
| `bt_unify_global` | beat_this | unify | global |
| `bt_unify_anchored` | beat_this | unify | anchored |
| `dbn_none_global` | beat_this_dbn | none | global |
| `dbn_none_anchored` | beat_this_dbn | none | anchored |
| `dbn_dedupe_anchored` | beat_this_dbn | dedupe | anchored |

Add them to `eval_score.py` as methods (keep the existing methods `fixed`, `musescore`, `ours_midi`, `oracle`,
`oracle_fixedhands`, `ours_default`; the older `ours_audio*` rows may be dropped where a variant above is identical, but say
which name replaces which). The DBN backend is called like the plain one
(`beat_backends/beat_this_dbn/.venv/bin/python beat_backends/beat_this_dbn/run.py <wav> <out.json> <checkpoint>`), cached at
`out/beats/<dataset>/beat_this_dbn/<slug>.<checkpoint>.json`. For every variant also store the raw tracker beat / downbeat F1
of its beat source (before any fix) as today, and additionally the beat / downbeat F1 right after `beat_fix`
(`fixed_beat_f1`, `fixed_downbeat_f1`), so that the effect of each step is visible.

## Choice rule (mechanical, tier `gt` of `asap_dev`)

1. Rank the eight variants by mean `barpos_acc`.
2. The winner replaces today's default only when its mean `barpos_acc` exceeds that of `bt_none_anchored` by more than 0.01;
   otherwise the default stays.
3. Ties within 0.005 of the best: prefer, in this order, fewer moving parts: no DBN over DBN (madmom is an extra dependency),
   then `none` over `dedupe` over `unify`, then `anchored` over `global`.
Write the ranking table and the decision into `results/phase1b_summary_asap_dev.md` (section "拍の後処理の採否"), including for
each variant the mean and the per-piece `barpos_acc`, `downbeat_f1`, `beat_f1`, `subbeat_acc`, and how many pieces each variant
improves / worsens against `bt_none_anchored`. State the number of development pieces and that this is a small sample.

## Then

1. Set the defaults of `make_score` / CLI to the chosen variant (if the DBN wins, the CLI default of `--beats` for the documented
   command in the README becomes `beat_this_dbn`; `make_score` itself only takes `beat_fix` and `meter`). `ours_default` in the
   evaluation follows the defaults.
2. Run both tiers on `data/asap_dev` again and on `data/asap5`, then both summaries. In `results/phase1b_summary.md` (asap5) add a
   section "開発セットで選んだ構成のテスト結果" with: the chosen variant's means on asap5 next to the previous default
   (`bt_none_anchored`), the per-piece numbers, and all eight variants' means on asap5 labelled as "参考 (選択には不使用)".
3. Every output must still pass the checks (0 problems, MuseScore loads): report the counts for both datasets.
4. `.venv/bin/python -m pytest -q --ignore=tests/test_compose.py --ignore=tests/test_smd.py`, commit.

## Final report

The pytest summary line; the development ranking table (means and per piece) verbatim; the decision with the numbers the rule
used; the asap5 table of the chosen variant vs the previous default, per piece and mean, both tiers; the eight-variant asap5
means; `fixed_beat_f1` / `fixed_downbeat_f1` vs raw for the chosen variant on both sets; check and MuseScore-load counts; the
defaults you set; the commit hash; every deviation; anything failed or unverified.

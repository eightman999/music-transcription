# Stage 7c: decide automatically when a piece is written in a compound meter; choose on the development sets, report on the test sets

Read `.rdsh/tasks/stage4_common.md` (rules), `.rdsh/tasks/stage7a.md` (the two new datasets), `.rdsh/tasks/stage7b.md` (the
compound representation you built), then the code as stage 7b left it.
Test command: `.venv/bin/python -m pytest -q --ignore=tests/test_compose.py --ignore=tests/test_smd.py`.

## What the measurements say (operator's diagnosis on the 20 development pieces, default beat tracker)

Statistic `S3` of a piece: take the distinct onset times, their position inside the tracker's beat, rounded to twelfths of a
beat; `S3 = (n4 + n8) / (n4 + n8 + n3 + n9)` (onsets near 1/3 and 2/3 against onsets near 1/4 and 3/4).

| group | pieces (S3 with the default beats) |
|---|---|
| compound, tracked at the dotted quarter | Bach BWV 874 0.88, Beethoven 4-1 0.70, Liszt TE3 0.68, Barcarolle 0.66, Ballade 3 0.60 |
| 3/4 tracked one beat per bar (the "beat" is the bar) | Beethoven 5-1 0.69, Scherzo 31 0.63, Etude 25-5 0.63 (mixed levels) |
| 3/4 with pervasive written triplets | Moment Musical 0.62, Rachmaninoff 23-4 0.61 |
| 6/8 tracked at the eighth | La campanella 0.57 |
| everything else (2/4, 3/4, 4/4, 3/8) | 0.30 - 0.50 (highest: Liszt S145/1 0.50, Beethoven 27-1 0.42) |

A 6/8 bar and a fast 3/4 bar tracked "in one" cannot be told apart from the rhythm: both are a beat divided in three. The
candidates therefore write every such piece in a compound meter (a fast 3/4 then comes out as 6/8 with halved note values and
two real bars per written bar: rhythmically equivalent, different from the printed score). A relaxed metric (below) measures
that equivalence; the strict metrics stay as they are.

## Discipline

- Development = `data/asap_dev` + `data/asap_dev2` (20 pieces). Test = `data/asap5` + `data/asap_test2` (14 pieces). Choose on
  development, tier `gt`, only. The test sets are evaluated once, after the choice is fixed, written down and committed. Do
  not look at any score-level number of `asap_test2` before that (nothing has been run on it yet).
- No new variants, no other thresholds. Metric definitions do not change after the first development run; a bug is reported
  with a failing example before it is fixed and everything is recomputed.
- `asap_dev2` and `asap_test2` are MAESTRO train / validation recordings (`detector_leak` in their manifests): every table
  that contains them says that the `transkun` tier is optimistic there.

## You own (may edit / create)

`mt/score/meter.py`, `beats.py`, `pipeline.py`, `metrics.py` (additions only: the relaxed metric), `mt/cli.py`,
`scripts/eval_score.py`, `scripts/eval_readability.py`, `scripts/make_summary_1b.py`, their tests, `results/score_*`,
`results/readability_*`, `results/meter_*`, `results/meter_choice.json` (new), `results/phase1b_summary*.md`, `README.md`
(Phase 1b section only). You may commit (explicit paths only).

## 1. Code

- `meter.ternary_share(onsets, beats) -> float`: `S3` exactly as defined above (distinct onset times after rounding to 1 ms;
  position via `beats.beat_position` on the covered beats; bin = `round(frac * 12) % 12`); 0.0 when `n4 + n8 + n3 + n9 < 20`.
- `make_score(..., compound=False | True | "auto", compound_threshold=0.6)`: `"auto"` = compound when
  `ternary_share >= compound_threshold`, computed on the beats the meter step uses (after `beat_fix`, before quantising).
  The value is stored in `doc["source"]["ternary_share"]` in every mode; the method string records `;compound=auto@<thr>` and
  whether it fired. CLI: `--compound off|on|auto` and `--compound-threshold`. Defaults unchanged until the choice.
- `beats.subdivide3(beats, downbeats) -> (beats, downbeats)`: two equally spaced beats inserted between consecutive beats;
  every original beat becomes a downbeat. `make_score(..., ternary="compound" | "subdivide")`: what to do when the compound
  decision is positive; `"subdivide"` keeps a simple meter with numerator 3 on the subdivided beats (the "3/4 in one" reading).
  Reference rows only.
- **Relaxed bar position** `metrics.barpos_equiv(view, ref, inputs)` (strict `barpos_acc` untouched): "right up to a factor 2
  in note values and up to grouping or splitting whole bars".
  Written position of a note in its bar, in quarters: estimate `Pe = ((bi - fd) mod bpb_e) * q_e + tick / 12 * q_e` with
  `q_e` = 1 (simple) or 1.5 (compound) and bar length `Be = bpb_e * q_e`; reference `Pr`, `Br` likewise from the annotation
  (`q_r` = 4 / denominator for a simple reference, 1.5 for a compound one; `Pr` from the same `_ref_positions` as the strict
  metric, same notes, same denominator `pos_n`, dropped notes wrong). For each scale `s` in {1/2, 1, 2}: `Br' = s * Br`,
  `Pr' = s * Pr`; when `Be / Br'` or `Br' / Be` is an integer from 1 to 4, `m = min(Be, Br')` and a note is right when
  `Pe mod m == Pr' mod m` (compare in integer units of 1/48 quarter); otherwise that scale is not applicable.
  Result: the best accuracy over the applicable scales (`barpos_equiv`), the scale and the bar ratio that gave it. With
  `s = 1` and `Be == Br` it is the strict metric, so `barpos_equiv >= barpos_acc` always (test this property).
- Tests (synthetic): `ternary_share` on a 6/8-like and a 2/4-like onset pattern and on the too-few-onsets case; `auto` fires
  / does not fire; `subdivide3`; `barpos_equiv` on (a) a 3/4 reference against a 6/8 estimate whose beats are the reference
  bars, (b) a 6/8 reference against a 3/4 estimate whose beats are the reference eighths, (c) a 12/8 reference against a 6/8
  estimate (half bars), (d) an unrelated estimate (stays low), (e) the property above.

## 2. Variants (default beats, everything else default)

`cmp_off` (= today's default; verify identical to `ours_default` on one piece), `cmp_s3_55`, `cmp_s3_60`, `cmp_s3_65`
(`compound="auto"` with threshold 0.55 / 0.60 / 0.65). Reference rows, not in the choice: `sub3_s3_<thr>` for the three
thresholds (`ternary="subdivide"`), `oracle`, `oracle_compound`.

## 3. Choice rule (mechanical; 20 development pieces, tier `gt`, scope `all`; numbers into `results/meter_choice.json`
and `results/meter_summary_dev.md`)

Rank the four `cmp_*` variants by mean strict `barpos_acc`. The best replaces `cmp_off` only when all of these hold:
1. its mean `barpos_acc` exceeds that of `cmp_off` by more than 0.01;
2. its mean `subbeat_acc` is not below that of `cmp_off`;
3. on the pieces for which it does **not** fire, its output is identical to `cmp_off` (verify by comparing the `score.json`
   files; this must hold by construction);
4. every output of the variant on both development sets and both tiers passes the checks (0 problems) and loads in MuseScore.
If the best fails a condition, state which, and try the next. Within 0.005 of the best mean `barpos_acc`: prefer `cmp_off`,
then the higher threshold (fewer pieces switched).

The summary shows per variant and per piece: `S3`, fired or not, time signature written, `ts_exact`, `ts_equiv`, `beat_f1`,
`downbeat_f1`, `subbeat_acc`, `barpos_acc`, `barpos_equiv` (with scale and bar ratio), `notevalue_acc`; means over all 20,
and separately over the annotated-compound pieces, the simple pieces, and the pieces that fired; how many pieces improve /
worsen by more than 0.02 in `barpos_acc` against `cmp_off`. State that 20 pieces is a small sample and that the thresholds
sit in a gap of the diagnosis table above (0.50 to 0.57), which was read from these same pieces.

## 4. Then

1. Commit the choice (`results/meter_choice.json`, the development summary) **before** any test run.
2. Set the defaults (`compound`, `compound_threshold`) to the chosen variant (if `cmp_off` stays, nothing changes);
   `ours_default` follows; keep `cmp_off` as the name of the previous default. Update the README command section.
3. Test, once, both tiers: `data/asap5` and `data/asap_test2`, methods `fixed`, `musescore`, `oracle`, `oracle_compound`,
   `cmp_off`, `ours_default`, the other `cmp_*` and the `sub3_*` (reference), plus `eval_readability.py`.
   `results/meter_summary_test.md`: chosen vs `cmp_off`, per piece and means (all 14, `asap5` only, `asap_test2` only,
   annotated-compound pieces, simple pieces), the same columns as the development summary; the other variants labelled
   "参考 (選択には不使用)". The existing `results/phase1b_summary.md` (asap5) keeps its tables; add a pointer to the new file.
4. Checks: per dataset and tier, how many outputs have 0 problems and load in MuseScore, per method.
5. Export for the operator into `out/phase1b_sample/meter/`: MusicXML of the chosen default for one development piece that
   fired and is annotated compound, and one that fired and is annotated 3/4 (name the files after the pieces).
6. Test command; commit.

## Final report

The pytest summary line; the development table of the four `cmp_*` variants (means and per piece `S3`, fired, written time
signature, `barpos_acc`, `barpos_equiv`) and the decision with each condition's numbers; the `sub3_*` means; the test table
(chosen vs `cmp_off`, per piece and the five means, both tiers); on the test sets which pieces fired and their `S3`; check and
MuseScore-load counts; the defaults you set; the commit hashes (choice, defaults, test results); every deviation; anything
failed or unverified.

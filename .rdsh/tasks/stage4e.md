# Stage 4e: evaluation of score writing on ASAP, with baselines

Read `.rdsh/tasks/stage4_common.md` first (rules + score JSON), then `PLAN.md` section 5 (Japanese), `mt/score/` (all modules),
`scripts/eval_detect.py` (style, caching), `scripts/fetch_asap_subset.py` and one `data/asap5/*.gt.json` / `*.ann.json` pair.

## You own (may edit / create)

`scripts/eval_score.py`, `scripts/make_summary_1b.py`, `mt/score/from_musicxml.py`, `mt/score/metrics.py`,
`tests/test_score_metrics.py`, `tests/test_score_from_musicxml.py`, `tests/test_eval_score.py`, `results/score_*`,
`results/detect_asap5.*`, `results/phase1b_summary.md`, `README.md` (add a Phase 1b section; do not rewrite the compose section).
You may commit (explicit paths only). Do not change the pipeline modules to improve a score; if you find a real bug in them,
fix it minimally, add a test, and list it in the report.

## Data

`data/asap5/` (five performances from the MAESTRO test split with ASAP annotations):
`<slug>.wav`, `<slug>.gt.json` (notes with the extra fields `hand`: 1 upper / 2 lower / null and `score_beat`: position of the
note in the original score measured in annotated beats, float, or null), `<slug>.ann.json`
(`beats`, `downbeats` in seconds, `time_signature`, `beats_per_bar`, `key_fifths`), `<slug>.score.musicxml` (original score).
About 3-19 % of the notes have no label (ornaments, rolled chords): metrics use labelled notes only and report the coverage.

## Two tiers (PLAN 5.1)

- `--tier gt`: the input notes are the ground-truth performance notes (`gt.json`, without the label fields). Post-processing only.
- `--tier transkun`: the input notes are the adopted detector's output. First run
  `.venv/bin/python scripts/eval_detect.py --dataset data/asap5 --backends transkun` (this also gives detection scores on this
  set) and read the cached outputs `out/detect/asap5/transkun/<slug>.json`. Labels are transferred from the ground truth by
  `mir_eval.transcription.match_notes` (onset 0.05 s, equal pitch, `offset_ratio=None`); an unmatched detected note has no label.

## Methods (`--methods`, comma separated; default all)

| name | what |
|---|---|
| `fixed` | baseline (i): `fixed_bpm_score(notes, 120)` |
| `musescore` | baseline (ii): the input notes written as a one-track MIDI at 120 BPM, converted by `mscore -o <x>.musicxml <x>.mid`, read back with `from_musicxml` |
| `ours_midi` | `make_score(notes)` with `midi_beats` |
| `ours_audio` | `make_score(notes, beat_info)` with the audio beat tracker (see below) |
| `oracle` | `make_score(notes, beat_info = annotated beats and downbeats)`: the upper bound for everything after beat tracking |
| `oracle_fixedhands` | as `oracle` with `hands="fixed"`: isolates the hand-split method |

Beat tracker for `ours_audio`: `beat_backends/beat_this/run.py`. Its default checkpoint was trained on ASAP, so the evaluation
uses, per piece, the cross-validation checkpoint that did not see that piece: read the checkpoint name per slug from
`beat_backends/beat_this/asap_folds.json` and pass it to `run.py` (read `beat_backends/beat_this/NOTES.md` for the exact
command line). Cache each run at `out/beats/asap5/beat_this/<slug>.<checkpoint>.json` and reuse it. If `asap_folds.json` has no
usable entry for a piece, run the default checkpoint for that piece and mark the row "学習データに含まれる" in every table.
MuseScore conversions are cached at `out/score/asap5/<tier>/musescore/<slug>.musicxml` and reused.

## `mt/score/from_musicxml.py`

`read_musicxml(path, seconds_per_quarter=0.5) -> view` for a MusicXML produced by MuseScore from a 120 BPM MIDI:
`{"time_signature": [n, d], "key_fifths": int, "beats": [...], "downbeats": [...], "notes": [{"pitch", "staff", "onset_beats"}]}`
with ties merged, `onset_beats` = absolute onset in quarter notes (float), `beats` = one per quarter from 0 to past the last
note, converted to seconds with `seconds_per_quarter`, `downbeats` = measure start times (handles a pickup measure).
Staff: MuseScore writes one part with `<staves>2</staves>`; staff 1 = upper. Use the first time and key signature.

## `mt/score/metrics.py`: every method is reduced to the same "view" and scored by the same code

`view_from_score(doc)` turns a score JSON into the view above plus `src` per note (`onset_beats = onset_tick / 12`).
For `musescore`, `src` is recovered by matching the view notes (time = `onset_beats * 0.5` s) to the input notes with
`match_notes` (onset tolerance 0.25 s, equal pitch).

Per piece and method:

1. `beat_f1`, `downbeat_f1`: `mir_eval.beat.f_measure(reference, estimated, f_measure_threshold=0.07)`, with the estimate first
   restricted to `[reference[0] - 0.07, reference[-1] + 0.07]` (methods extend their grids beyond the music). Do not call
   `mir_eval.beat.trim_beats`.
2. `ts_exact` (numerator and denominator equal), `ts_numerator` (numerator equal), `key_exact`, `key_diff` (signed difference
   in fifths).
3. `hand_acc`: over input notes that have a `hand` label and appear in the method's output, the fraction with the right staff.
   `hand_n` = how many, `hand_coverage` = that count / all labelled input notes.
4. Metrical position. Reference per labelled note: `bi = floor(score_beat)`, `tick = round(12 * frac(score_beat))`
   (12 carries to the next beat). The note is "on grid" when `|12 * frac - round(12 * frac)| < 0.25` and the tick is one of
   0, 3, 4, 6, 8, 9; other notes (32nds, quintuplets, ...) are outside the Phase 1 grid and are excluded from 4a/4b but counted
   in `offgrid_n`. Reference bar position = `((bi - d) * 12 + tick)` where `d` is the beat index of the last annotated
   downbeat at or before beat `bi` (notes before the first downbeat: use `(bi - d0) mod (12 * beats_per_bar)` with `d0` the
   first downbeat index).
   Method side: `tick` and beat index from `onset_beats` the same way; bar position =
   `((beat_index - first_downbeat_index) mod numerator) * 12 + tick`.
   - 4a `subbeat_acc`: fraction of on-grid labelled notes whose method tick equals the reference tick.
   - 4b `barpos_acc`: fraction whose method bar position equals the reference bar position.
   A labelled on-grid note that the method dropped counts as wrong. Report `pos_n`.
5. Consistency: for every method except `musescore`, write `score.json`, `out.musicxml`, `out.mid` to
   `out/score/asap5/<tier>/<method>/<slug>/` and store the number of problems from `check_musicxml` (`check_problems`,
   must be 0) plus the first three messages. For `musescore`: `parses` (music21 can parse it) and `bar_sum_problems`
   (number of measures whose voice durations do not sum to the bar length).

Unit tests for the metrics with hand-made views: a perfect method scores 1.0 everywhere; a method whose beats are at double
tempo gets a low `beat_f1` precision and `subbeat_acc` < 1; a method shifted by one beat in a 4/4 bar keeps `subbeat_acc` = 1 but
`barpos_acc` = 0; swapped hands give `hand_acc` = 0; off-grid reference notes are excluded and counted; dropped notes count as
wrong. A round-trip test for `from_musicxml`: write a known score JSON with `write_musicxml`, read it back, same pitches,
staves and onsets.

## Outputs

- `results/score_asap5_<tier>.json` (all values, per piece and method) and `.md`: one table per method group with the columns
  `Piece | Method | beat F1 | downbeat F1 | time sig | key | hand acc (n, coverage) | sub-beat acc | bar-pos acc (n) | checks`,
  and one mean row per method (mean over pieces; `ts_exact` / `key_exact` as `k/5`).
- `scripts/make_summary_1b.py` -> `results/phase1b_summary.md` (Japanese), generated only from the two JSON files and
  `results/detect_asap5.json`. No literal measurements in the script. Content: the mean tables of both tiers; the detection
  scores of transkun on asap5; per component which variant is best by the measured mean and by how much
  (beats: `ours_audio` vs `ours_midi` vs `fixed` vs `musescore` by beat F1 and downbeat F1; hands: `oracle` vs
  `oracle_fixedhands` vs `musescore` by hand accuracy; quantisation given correct beats: `oracle` sub-beat accuracy; end to end:
  bar-position accuracy of `ours_audio` / `ours_midi` vs `fixed` / `musescore`); the list of failed consistency checks;
  a fixed "注意" section (text only): 5 曲のみであること、ラベルは原譜 MIDI を拍注釈で写して対応付けた派生ラベルで被覆率が
  100% でないこと、beat_this は交差検証の保留側チェックポイントで測ったこと、声部分離は未実装で 1 譜表 1 声部であること、
  拍の単位は 4 分音符固定であること。

## Run (each as its own command)

1. `.venv/bin/python -m pytest -q --ignore=tests/test_compose.py`
2. `.venv/bin/python scripts/eval_detect.py --dataset data/asap5 --backends transkun`
3. `.venv/bin/python scripts/eval_score.py --dataset data/asap5 --tier gt`
4. `.venv/bin/python scripts/eval_score.py --dataset data/asap5 --tier transkun`
5. `.venv/bin/python scripts/make_summary_1b.py`
6. `.venv/bin/python -m pytest -q --ignore=tests/test_compose.py`, then commit.

## Final report

The pytest summary line; the mean rows of both result tables copied verbatim; the list of consistency-check failures with
their messages; anything that failed; every deviation from this brief. Do not interpret the numbers beyond what the tables
show, and never report a step as done without having run its command to completion.

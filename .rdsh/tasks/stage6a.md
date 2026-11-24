# Stage 6a: reference labels (note value, voice) and readability metrics

Read `.rdsh/tasks/stage4_common.md` first (its rules apply; "stage 4" there means all score work), then
`mt/score/metrics.py`, `mt/score/voices.py`, `scripts/fetch_asap_subset.py`, `scripts/eval_score.py`, `tests/test_asap.py`.
Test command for this stage: `.venv/bin/python -m pytest -q --ignore=tests/test_compose.py --ignore=tests/test_smd.py`.

## Why

The next experiment changes how the score is written (fewer wrong triplets, two voices per staff, fewer tiny rests). The
existing metrics (`metrics.py`: beat, bar position, hand) do not see any of that. This stage builds the reference labels and the
metrics; it changes nothing in the pipeline.

Operator's diagnosis on `data/asap_dev` (tier `gt`, the 8 pieces with denominator 4): with annotated beats the pipeline writes
131 triplet beats, of which 47 are triplets in the score; with the default beat tracker 232, of which 35. One voice per staff
cuts 5-15 % of the notes short (6-17 % of the total written duration).

## Discipline

- `data/asap_dev` is for choosing, `data/asap5` is the test set. In this stage: create labels for both datasets, but **run the
  evaluation on `data/asap_dev` only**. Do not compute or look at readability numbers on `asap5`.
- `mt/score/metrics.py` does not change.

## You own (may edit / create)

`scripts/add_score_labels.py` (new), `scripts/eval_readability.py` (new), `mt/score/readability.py` (new),
`tests/test_score_readability.py` (new), `tests/test_score_labels.py` (new), `scripts/fetch_asap_subset.py` (additions only:
existing functions keep their exact behaviour and `tests/test_asap.py` stays green), `results/readability_asap_dev_*`,
and new files `data/<dataset>/<slug>.labels.json` (for this stage `data/` is writable, for these new files only: never modify
or delete an existing file there). You may commit (explicit paths only; never data files).

Another agent is working **at the same time** on `mt/score/quantize.py`, `voices.py`, `tidy.py`, `model.py`, `write.py`,
`check.py`, `pipeline.py`, `mt/cli.py` and their tests. Do not touch those. While it works, tests of those files may fail for
a while: if a failure is in a file you do not own, do not fix it; re-run later and report what you saw.
Contract you can rely on before and after its change: `mt.score.voices.to_events(doc)` returns a dict whose **values** are
lists of events `{"onset_tick", "dur_tick", "pitches", "srcs"}` (one list per written voice; today the keys are staves, later
`(staff, voice)`). `dur_tick` of an event is the duration as written (ties merged). Use only `.items()` / `.values()`.

## A. Labels: `scripts/add_score_labels.py --dataset data/<name>`

For every piece writes `data/<name>/<slug>.labels.json`:

```json
{"source": {"musicxml_sha256": "...", "score_midi_sha256": "...", "gt_sha256": "..."},
 "coverage": {"gt_notes": 0, "labelled": 0, "xml_notes": 0, "midi_notes": 0, "xml_matched_to_midi": 0},
 "labels": [{"score_dur_q": 1.0, "score_voice": "1:1", "score_staff": 1}, ...]}
```

`labels[i]` belongs to note `i` of `gt.json` notes sorted by `(onset, pitch)` (the `src` order of the evaluation); all three
values are `null` for a note without a label.

1. Read `<slug>.score.musicxml` **directly with `xml.etree`** (not music21: music21 drops the voice number of single-voice
   measures). Walk every part / measure keeping the position in divisions (`<divisions>`, `<backup>`, `<forward>`, `<chord/>`);
   skip `<grace/>`, cue and unpitched notes and rests. For each pitched note: onset in quarter notes from the start of the
   score, MIDI pitch (`<alter>` included), `<staff>` (missing: 1; with several parts, staff = part number), `<voice>` (missing:
   "1"), duration in quarters. Merge tie chains (`<tie type="stop">` continues the note of the same pitch and staff that ends
   where this one starts): one note, summed duration, voice and staff of its first segment. `score_voice` = `"<staff>:<voice>"`.
2. Match the MusicXML notes to the notes of `<slug>.score.mid` by equal pitch and onset position in quarters
   (MIDI tick / resolution; tolerance 0.02 quarter). Report per piece how many notes on each side stay unmatched. Do not add
   heuristics to rescue a piece (repeats, different measure structure): report the coverage and the cause you can see.
3. Score-MIDI note -> performance note: this is the matching that produced `hand` / `score_beat` in `gt.json`
   (`warp_and_match` in `scripts/fetch_asap_subset.py`, with `midi_score_beats` / `performance_beats` from
   `data/_downloads/asap/asap_annotations.json`; the performance path of a piece is in `data/<name>/manifest.json`). Add a
   variant that also returns the index of the matched score-MIDI note (keep `warp_and_match` itself unchanged in behaviour).
   **Consistency check, mandatory**: the `hand` and `score_beat` you recompute must equal the values stored in `gt.json` for
   every note of every piece; print the comparison and stop if it differs (then report, do not work around).
4. `score_dur_q` is the MusicXML duration in quarters (not the MIDI duration).

Run it for `data/asap_dev` and `data/asap5`. Tests (synthetic, small MusicXML strings written in the test): two voices with
`<backup>`, a chord, a tie across a barline, a grace note, a single-voice measure without `<voice>`.

## B. `mt/score/readability.py`

`evaluate_readability(doc, ref, inputs, labels) -> dict`; `doc` = score JSON, `ref` = `ann.json`, `inputs` as in `metrics.py`
(index = `src`, with `hand` / `score_beat`), `labels` = list aligned with `inputs` (the three keys above, possibly `None`).
For the `transkun` tier the labels are transferred to the detected notes exactly like `metrics.label_notes` does for
`hand` / `score_beat` (same matcher, same parameters): `transfer_labels(inputs_notes, gt_notes, gt_labels)`.
Only pieces with denominator 4 are evaluated (1 beat = 1 quarter).

1. **Triplet beats** (does a written triplet correspond to a triplet in the score?). Use `metrics._ref_positions(inputs, ref)`
   for the reference tick of each labelled note (`on_grid` as there).
   - An *estimated triplet beat* is a beat of the doc (`onset_tick // 12`) containing a note with `onset_tick % 12` in {4, 8}.
     It is *correct* when at least one of its notes written at tick 4 / 8 has a reference tick of 4 or 8 (on grid).
     Estimated triplet beats in which no note has an on-grid reference position are not counted at all.
   - A *reference triplet beat* is a reference beat (`floor(score_beat)`, after the same carry as `_ref_positions`) that has a
     labelled note at reference tick 4 or 8 and no off-grid labelled note. It is *found* when at least one of its notes with
     reference tick 4 / 8 is written at tick 4 or 8.
   - Report `triplet_est_n`, `triplet_est_correct`, `triplet_ref_n`, `triplet_ref_found`, and precision / recall / F1
     (`None` when a denominator is 0). Summaries pool the counts over pieces (and also give the per-piece values).
2. **Note value accuracy.** Written duration of a note = `dur_tick` of the event that carries its `src` in `to_events(doc)`.
   Reference = `round(12 * score_dur_q)`; a note is evaluated when it has `score_dur_q`, `abs(12 * score_dur_q - round) < 0.25`
   and the reference is at least 1 tick; others are counted in `dur_excluded_n`. A dropped note is wrong.
   `notevalue_acc` (equal ticks), `notevalue_short` / `notevalue_long` (shares written shorter / longer than the reference),
   and `notevalue_acc_long` = the same accuracy restricted to references of at least 12 ticks (one beat or longer), with `_n`.
3. **Voice links.** Reference voices: notes with `score_voice` and `score_beat`, grouped by `score_voice`, ordered by
   `score_beat`; notes with equal `score_beat` (within 1e-3) form a group; every note of a group is linked to every note of
   the next group of that voice when the onsets are at most 4 beats apart. Estimated links: the same construction on each
   event list of `to_events(doc)` (consecutive events, onsets at most 48 ticks apart), keeping only pairs whose two notes both
   have a reference voice. `voice_link_p`, `voice_link_r`, `voice_link_f1`, and the counts.
4. `xml_stats(path) -> dict` (ElementTree, works for our `out.musicxml` and for the reference `score.musicxml`): pitched notes
   (tie continuations not counted), rests (whole-measure rests counted separately), tie starts, tuplet starts, measures, and
   measures in which some staff has more than one voice. `evaluate_readability` does not call it; the script does.

Tests (synthetic docs / labels, no dataset): each metric on hand-made cases where the expected counts are obvious, including
a dropped note, an off-grid reference, a correct and a wrong triplet beat, a two-list `to_events` (monkeypatch or a doc that
already yields two lists) for the voice links.

## C. `scripts/eval_readability.py --dataset data/<name> --tier gt|transkun --methods <m> ...`

Reads the cached `out/score/<name>/<tier>/<method>/<slug>/score.json` and `out.musicxml` written by `scripts/eval_score.py`
(same input note lists and `src` order as there: import its loaders rather than re-implementing them), evaluates, and writes
`results/readability_<name>_<tier>.{md,json}`: per piece and method all values, means over the in-scope pieces, pooled triplet
counts, and the `xml_stats` of each method per 100 notes next to those of the reference `score.musicxml`. A missing cached
score is an error naming the command that creates it; do not silently skip.

Run: `--dataset data/asap_dev --tier gt --methods oracle ours_default` and the same for `--tier transkun`.

## Final report

The pytest summary line; per piece of both datasets the label coverage (xml notes, midi notes, matched, labelled gt notes /
all gt notes) and the consistency check result; the voice ids found per piece (how many notes in each `staff:voice`); on
`asap_dev` both tiers, for `oracle` and `ours_default`: the mean rows and the pooled triplet counts verbatim, and the
reference-vs-ours `xml_stats` per 100 notes; the commit hash; every deviation from this brief; anything failed or unverified.

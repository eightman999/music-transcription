# Stage 9a: use the sustain pedal (MIDI playback; note lengths as an experiment chosen on the development sets)

Read `.rdsh/tasks/stage4_common.md` (rules, score JSON), `.rdsh/tasks/stage6b.md` and `stage6c.md` (voices, the readability
metrics and how a choice is made), then `mt/score/model.py`, `quantize.py`, `voices.py`, `tidy.py`, `pipeline.py`, `write.py`,
`readability.py`, `mt/cli.py`, `scripts/eval_score.py`, `scripts/eval_readability.py`, `scripts/make_meter_summary.py`.
Test command: `.venv/bin/python -m pytest -q --ignore=tests/test_compose.py --ignore=tests/test_smd.py`
(now `927 passed, 2 xfailed`).

## Why (operator's measurements)

- The note detector reports sustain-pedal spans (`"pedal": [{"onset", "offset"}, ...]` in the detection JSON and in every
  `data/<set>/<slug>.gt.json`), but nothing under `mt/score/`, `mt/cli.py` or the evaluation scripts reads them.
- On a real recording 88 % of the notes are released while the pedal is down: the keys are held 0.11 s (median), the sound
  lasts 0.57 s. Notes sounding 0.9 s or longer: 35 by key, 447 with the pedal. In the written MIDI every note stops at key-up
  or at the next note of its hand, so the sound "disappears".
- Key-down lengths are just as short in the reference data (medians 0.06 - 0.11 s on three development pieces), so the
  stage 6 rule "a held note goes to a second voice" (`sustain3` / `sustain6`) had almost nothing to work with. Whether the
  pedal changes that is not known: this stage measures it.

## You own (may edit / create)

`mt/score/pedal.py` (new), `model.py`, `pipeline.py`, `write.py`, `mt/cli.py`, their tests, `tests/test_score_pedal.py` (new),
`scripts/eval_score.py`, `scripts/eval_readability.py`, a new `scripts/make_pedal_summary.py`, `results/pedal_*` (new),
`README.md` (Phase 1b section only), `.rdsh/tasks/stage4_common.md` (score JSON definition only), `_staging/yt/out_pedal/`.
You may commit (explicit paths only; nothing under `_staging/`, `data/`, `out/`). Do not touch `compose/`, `config/`,
`songs/`, `tests/test_compose.py`, `ledger.jsonl`, `data/stems`, `mt/synth.py`, `mt/schema.py`.

## Discipline

- Development = `data/asap_dev` + `data/asap_dev2` (20 pieces); test = `data/asap5` + `data/asap_test2` (14 pieces).
  Choose on development, tier `gt`, scope `all`, only. The test sets are evaluated once, after the choice is written down
  and committed; nothing of this stage is run on them before. Say in the test summary that these test sets were already
  used once for earlier choices (stages 5, 6 and 7c).
- The variants and the rule below are the whole experiment: no further variants, no threshold changes, metric definitions
  unchanged. A bug in a metric is reported with a failing example before it is fixed.

## 1. Pedal in the score document and in the MIDI (not part of the experiment)

- `mt/score/pedal.py`:
  - `clean_spans(pedal) -> [(on, off)]`: sorted, `off > on`, overlapping or touching spans merged.
  - `sounding_offsets(notes, pedal) -> list[float]` (same order as `notes`): a note whose key-up time lies inside a span
    `[on, off)` sounds until that span's `off`, but not beyond the next onset of the same pitch (strictly later onset); a
    note released outside every span keeps its key-up time. Never earlier than the key-up time.
- Score JSON: optional `"pedal": [[on_tick, off_tick], ...]` (integers, `0 <= on < off`, sorted, not overlapping), ticks
  from `beat_position` on the covered beats. `validate_score` accepts and checks it; update the definition in
  `stage4_common.md`. `make_score(..., pedal=None)` stores it when spans are given. A document without the key is exactly
  today's document.
- `write_midi`: when the document has `pedal`, controller 64 = 127 at each `on` and 0 at each `off`, on both instruments,
  placed by the same tick-to-time mapping as the notes, in both tempo modes. MusicXML gets no pedal marks in this stage.
- CLI: the backend's pedal spans are passed on by default; `--no-pedal` omits them.
- Tests: `clean_spans`; `sounding_offsets` (released inside a span, released outside, re-struck pitch inside the span,
  key held past the span); round trip of `pedal` through `make_score` / `validate_score` (valid and invalid);
  the MIDI holds the controller events at the expected times (within 5 ms) in `constant` and `performed` tempo;
  a document without `pedal` gives a byte-identical MIDI to today's.

## 2. Note ends from the sounding length: `make_score(..., offsets="key" | "pedal" | "pedal_outer")`

Applied to the note list before quantising (onsets untouched), needs `pedal`; without spans all three are identical.
- `"key"`: today.
- `"pedal"`: every note's offset is its sounding offset.
- `"pedal_outer"`: only the outer lines get the sounding offset: per onset group (onsets within 30 ms) and hand (the
  hand assignment the pipeline already computes), the highest note of the upper hand and the lowest note of the lower
  hand; all other notes keep the key-up time.
Method string `;offsets=<mode>` (nothing for `key`). CLI `--offsets` (default `key` until the choice).
Tests: `pedal_outer` on a hand-made example (melody over an inner chord, bass under a chord); `offsets="key"` and missing
pedal leave every existing output byte-identical.

## 3. Variants

`pd_<offsets>_<voices>` for offsets in `key, pedal, pedal_outer` and voices in `single, sustain3, sustain6` (nine), everything
else today's default (hybrid beats, `compound` auto at 0.6, triplets `both`, `max_gap` 12). Tier `gt` takes the pedal spans
of `<slug>.gt.json`, tier `transkun` those of the cached detection. `pd_key_single` must equal `ours_default`: verify on
one piece per development set that the two `score.json` files are identical apart from the stored `pedal` key and the
method string.

## 4. Choice rule (mechanical; 20 development pieces, tier `gt`, scope `all`)

Rank the nine by mean `notevalue_acc`. The best replaces `pd_key_single` only when all of these hold:
1. its mean `notevalue_acc` exceeds that of `pd_key_single` by more than 0.01;
2. its mean `voice_link_f1` is not more than 0.01 below that of `pd_key_single`;
3. its mean `subbeat_acc` and `barpos_acc` equal those of `pd_key_single` (onsets are not touched; a difference is a bug to
   report);
4. every output of the variant on both development sets and both tiers passes the checks (0 problems) and loads in MuseScore.
If the best fails a condition, say which, and try the next. Within 0.005 of the best mean `notevalue_acc`: prefer `key`
over `pedal_outer` over `pedal`, then `single` over `sustain6` over `sustain3`.

`results/pedal_choice.json` and `results/pedal_summary_dev.md` (+ the JSON behind it): per variant the means of
`notevalue_acc`, `notevalue_acc_long`, voice-link P / R / F1, share of notes in voice 2, rests and ties per 100 notes next
to the reference score's, check / MuseScore counts; per piece `notevalue_acc` for all nine; how many pieces improve /
worsen by more than 0.02 against `pd_key_single`; the same means on tier `transkun` for reading only. State that 20 pieces
is a small sample and that `asap_dev2`'s transkun tier is optimistic (`detector_leak`).

## 5. Then

1. Commit the code, the choice and the development summary **before** any test run.
2. If a variant was chosen: set the defaults of `make_score` and the CLI (`offsets`, `voices`); `ours_default` follows;
   `pd_key_single` stays the name of the previous default; README. If `pd_key_single` stays, nothing changes.
3. Test, once, both tiers, `data/asap5` and `data/asap_test2`: the nine variants plus `ours_default`; `results/
   pedal_summary_test.md` with the chosen variant against `pd_key_single` (means over all 14, each set, and per piece),
   the others labelled "参考 (選択には不使用)".
4. The recording: `.venv/bin/python -m mt.cli transcribe _staging/yt/vajo0DgyZWU.wav --backend transkun --beats
   beat_this_dbn --downbeats-from beat_this --beat-fix regrid --pulse-group 3 --midi-tempo performed -o
   _staging/yt/out_pedal` (defaults as they stand after step 2). Report: number of controller-64 events in the MIDI, the
   MIDI's length, the share of the piece with the pedal down computed from the MIDI, check result; statistics only.
5. Test command; commit.

## Final report

The pytest summary line; test groups pass / fail; the development table of the nine variants (means, and the per-piece
`notevalue_acc`), the decision with each condition's numbers; the transkun-tier means; the test table (chosen vs
`pd_key_single`, per piece and means); check / MuseScore counts; the recording's numbers; the defaults as they now
stand; commit hashes (code + choice, defaults, test); every deviation; anything failed or unverified.

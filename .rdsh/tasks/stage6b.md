# Stage 6b: candidates for a more readable score (triplet rule, two voices per staff, gap filling)

Read `.rdsh/tasks/stage4_common.md` first (its rules and the score JSON definition apply; "stage 4" there means all score
work), then `mt/score/quantize.py`, `voices.py`, `tidy.py`, `model.py`, `write.py`, `check.py`, `pipeline.py`, `mt/cli.py`
and their tests. Test command: `.venv/bin/python -m pytest -q --ignore=tests/test_compose.py --ignore=tests/test_smd.py`.

## Why (operator's diagnosis on `data/asap_dev`, tier `gt`, 8 pieces with denominator 4)

- With annotated beats the quantiser writes 131 triplet beats; 47 are triplets in the score. Of the 84 wrong ones, 80 have
  onsets at only one of the two triplet positions (1/3 or 2/3); all 47 right ones have onsets at both.
- One voice per staff (`voices.to_events`) cuts 5-15 % of the notes short: a held melody or bass note ends at the next onset
  of its staff.
- `tidy` closes gaps of up to 3 ticks only, so staccato playing produces many short rests.

These are candidates. **Defaults do not change in this stage**; a later stage measures them on the development set and
chooses. Do not run anything on `data/asap5`, and do not tune thresholds: implement exactly what is specified.

## You own (may edit / create)

`mt/score/quantize.py`, `voices.py`, `tidy.py`, `model.py`, `write.py`, `check.py`, `pipeline.py`, `mt/cli.py`,
`tests/test_score_quantize.py`, `test_score_voices.py` (new), `test_score_tidy.py` (new or existing), `test_score_model.py`,
`test_score_write.py`, `test_score_check.py`, `test_score_musescore.py`, `test_score_pipeline.py`, `tests/score_helpers.py`.
You may commit (explicit paths only). Do not touch `mt/score/metrics.py`, `scripts/`, `data/`, `results/`.
Another agent is working **at the same time** on `mt/score/readability.py`, `scripts/add_score_labels.py`,
`scripts/eval_readability.py` and their tests; it relies on this contract, which you must keep:
`mt.score.voices.to_events(doc)` returns a dict whose **values** are lists of events
`{"onset_tick", "dur_tick", "pitches", "srcs"}`, one list per written voice, `dur_tick` = the duration as written.

## 1. Triplet rule: `quantize(notes, beats, triplets="t0")`

- `"t0"`: today's behaviour, unchanged.
- `"both"`: a beat gets the triplet grid only when today's condition holds **and** the onsets of that beat, snapped to the
  triplet grid, include both 1/3 and 2/3.
- `"none"`: never the triplet grid (reference point).

## 2. Score JSON: optional note key `"voice"`

`"voice"`: 1 or 2, per staff (absent = 1). Voice 1 is the upper / main voice, voice 2 the second one. `validate_score` accepts
1 and 2 only. Everything else in the definition is unchanged (the no-mixed-beat rule stays per staff).

`to_events(doc)` returns `{(staff, voice): [event, ...]}` for the voices that have notes (always including `(1, 1)` and
`(2, 1)`, possibly empty): notes of one voice starting on the same tick form a chord with the longest member's duration, cut
at the next onset **of that voice**. Update every caller.

## 3. `voices.assign_voices(doc, method) -> doc` (new doc, every note gets `"voice"`)

- `"single"`: all notes voice 1 (today's result).
- `"sustain3"` and `"sustain6"`: the rule below with `H` = 3 and 6 ticks.

Per staff independently. Group the staff's notes by `onset_tick`; `next_onset(t)` = the smallest onset of that staff after `t`.
A note is **held** when `onset_tick + dur_tick >= next_onset(onset_tick) + H` (it still sounds at least `H` ticks into the
next group); notes of the last group are never held. Walk through the groups in time order with `busy[v]` = the tick until
which voice `v` is occupied by a held note (0 at the start). For the group `G` at tick `t`, `held(G)` = its held notes:

- **Exactly one voice is busy** (`busy[v] > t`): all of `G` goes to the other voice `u`.
- **No voice is busy**:
  - `held(G)` empty: all of `G` to voice 1.
  - `held(G)` and the rest are both non-empty: if the mean pitch of `held(G)` is at least the mean pitch of the rest, the held
    notes go to voice 1 and the rest to voice 2; otherwise the held notes go to voice 2 and the rest to voice 1.
  - all notes of `G` are held: look at the notes of that staff that start after `t` and before the latest end of `G`; if
    their mean pitch is higher than the mean pitch of `G`, `G` goes to voice 2 (a held bass), otherwise to voice 1.
- **Both voices are busy**: all of `G` goes to the voice whose `busy` is smaller (ties: voice 2).

After placing `G`: for each voice that received held notes of `G`, `busy[voice] = max(end of those held notes)`; a voice that
received notes of `G` of which none is held gets `busy[voice] = t` (it is free again: its previous note is cut here).
Voice numbers are not swapped afterwards. No other smoothing: the measurement decides whether this simple rule is enough.

## 4. `tidy(doc, max_gap=3)`

Works per `(staff, voice)` instead of per staff: a note that ends before the next onset of its voice is lengthened to that
onset when the gap is at most `max_gap` ticks. Never shortens, never moves an onset. With all notes in voice 1 and
`max_gap=3` the result equals today's.

## 5. Pipeline and CLI

`make_score(..., triplets="t0", voices="single", max_gap=3)`: order quantise -> staves -> `assign_voices` -> `tidy` ->
validate. Each non-default value is appended to `doc["source"]["method"]` (`;triplets=both`, `;voices=sustain3`,
`;max_gap=6`); with the defaults the method string and the whole doc are exactly today's (no `"voice"` key is required to be
absent: decide, but see the regression check below). CLI: `--triplets t0|both|none`, `--voices single|sustain3|sustain6`,
`--max-gap N`.

## 6. Writer and checker

- Voice 1 of each staff is written in every measure, complete (rests fill it), as today.
- Voice 2 of a staff is written only in the measures in which it sounds (an event starting there or tied into it), and in
  those measures it is complete (rests fill the remainder). All existing notation rules apply per voice: split at barlines and
  at the edges of triplet beats, complete 3:2 brackets, standard durations with at most one dot, ties.
- In a measure where a staff has two voices: voice 1 stems up, voice 2 stems down. Elsewhere nothing changes.
- **Regression, mandatory**: for a doc without voice 2 the MusicXML is byte-identical to today's. Check it on three cached
  scores: regenerate `out.musicxml` from `out/score/asap_dev/gt/ours_default/<slug>/score.json` (into `_staging/`) and compare
  with the cached `out.musicxml` next to it; report the three results.
- `check_musicxml(path, doc, musescore=False)` verifies per `(staff, voice)`: every note of the doc is found with its pitch,
  onset and written duration (ties merged) in the right staff and voice; the existing notation checks (note types, dots,
  tuplet completeness, measure lengths) run for every voice; a measure in which voice 2 appears must have voice 2 complete.
- `write_midi` keeps writing every note with its own `dur_tick` (voices do not matter there); say so in a test.

## Tests

- Quantiser: the three `triplets` values on beats with onsets at {0, 1/3, 2/3}, {0, 1/3}, {0, 2/3}, {0, 1/4, 1/2, 3/4}
  (expected grids are obvious); `"t0"` equals today's output on the existing tests.
- `assign_voices` (synthetic docs): (a) right hand, half-note melody over eighth-note accompaniment below: melody voice 1
  written as half notes, accompaniment voice 2; (b) left hand, whole-note bass under quarter-note chords above: bass voice 2,
  chords voice 1; (c) no held note anywhere: identical to `"single"`; (d) a held chord followed by moving notes above, and
  the same with moving notes below (the look-ahead case); (e) both voices busy; (f) `sustain6` does not treat an overlap of
  3 ticks as held while `sustain3` does.
- `tidy`: per-voice behaviour and `max_gap` 3 / 6 / 12.
- Writer + checker round trip with two voices: (a) and (b) above in one piece of 8 bars in 3/4 and one in 4/4, including a
  voice-2 note tied across a barline, a triplet beat in voice 2, and a measure where voice 2 starts in the middle;
  `check_musicxml(..., musescore=True)` must return no problem (MuseScore is installed: `mscore`).
- A checker test for each new failure it must catch (note in the wrong voice, incomplete voice 2).
- Pipeline: `make_score` on the synthetic end-to-end piece with every combination of `triplets` x `voices` x `max_gap`
  in {3, 6, 12} validates and passes `check_musicxml`.

## Smoke run on real data (development set only)

For three development pieces (`out/detect` is not needed: use `data/asap_dev/<slug>.gt.json` notes and the cached beats the
evaluation uses for `ours_default`; reading how `scripts/eval_score.py` builds `ours_default` is allowed, editing it is not),
build the score with `triplets="both", voices="sustain3", max_gap=6`, write MusicXML into `_staging/stage6b/<slug>/`, run
`check_musicxml(..., musescore=True)` and report: problems, MuseScore load result, the share of notes in voice 2 per staff,
and the number of measures with two voices. This is a smoke test of the code path, not a measurement of quality.

## Final report

The pytest summary line; for each test group whether it passes as specified (no silent loosening: `xfail` with the measured
value if the specified rule cannot meet an expectation, and say why); the three regression comparisons; the smoke-run table;
the commit hash; every deviation from this brief; anything failed or unverified.

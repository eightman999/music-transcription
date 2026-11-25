# Stage 12c: notes of a second detector added, and the tempo map of the performance in the multi-track MIDI

Continues `.rdsh/tasks/stage12b.md` (commit 1e0fdb3). Same rules (`.rdsh/tasks/stage4_common.md`), same prohibitions
(explicit-path commits only; nothing under `_staging/`, `data/`, `out/`, `backends/yourmt3/vendor/` committed; nothing
run on `data/asap5` or `data/asap_test2`; nothing installed or downloaded; statistics only from the operator's
recording, never note lists; do not touch `compose/`, `config/`, `songs/`, `tests/test_compose.py`, `ledger.jsonl`,
`data/stems`, `mt/synth.py`, `mt/schema.py`, `mt/backends.py`, `mt/score/*`).

## Why (operator's feedback and measurements)

The operator listened to the stage 12b rendering: still fragments; quiet notes are missing, e.g. the low notes of the
introduction; there is some percussion after all (a chime-like sound); "spectrum analysis after all?"; and the tempo
moves, which should be written down too.

- In the first 20 s the spectrogram shows a dozen clear low notes (MIDI 31 - 45). YourMT3+ reports three of them;
  Basic Pitch (a spectrogram model) reports all of them. Of Basic Pitch's 3,340 notes on this recording, 2,185 overlap
  a YourMT3+ note of the same pitch and 1,155 do not (456 of those below C3).
- A hand-written spectrum-analysis detector (spectral peaks linked into ridges, harmonics absorbed) was tried on eight
  synthetic clips with known notes (1,653 notes): F1 0.483 (precision 0.414), against Basic Pitch 0.755. Rejected.
- Adding Basic Pitch's missing notes to YourMT3+ and merging by the stage 12b rule, on six synthetic clips (1,340
  notes): YourMT3+ alone F1 0.225; Basic Pitch alone 0.782; Basic Pitch with the stage 12b merge 0.810; fused 0.725;
  fused with the merge 0.754. YourMT3+ is poor on synthetic timbres, so on these clips the fusion is below Basic Pitch
  alone; for real orchestral audio there is no reference yet. A further rule ("merge two pieces when one Basic Pitch
  note covers both") lowered the correct notes from 1,060 to 931 and is **rejected: do not implement it**.
- The beat tracker follows this recording: `beat_this_dbn` gives 832 beats, 277 downbeats, 3 beats in every bar,
  tempo 103 - 177 per minute (5th - 95th percentile), median per 30 s between 79 and 167.

## You own (may edit / create)

`mt/ensemble.py`, `mt/tracks.py`, `mt/cli.py` (the `tracks` command only), `tests/test_ensemble.py`,
`tests/test_tracks.py`, `scripts/eval_ensemble_cleanup.py`, `results/ensemble_cleanup.*`, `README.md`. You may commit.

Test command: `.venv/bin/python -m pytest -q --ignore=tests/test_compose.py --ignore=tests/test_smd.py
--ignore=tests/test_yourmt3_backend.py` (before your change: `1016 passed, 2 xfailed`). Do not run the `yourmt3`
backend at all in this stage (detections exist; see section 4). `basic_pitch` and the beat backends may be run.

Reference implementation of section 1 (operator's prototype; your function must give the same notes):
`add_from` in `/private/tmp/claude-501/-Users-eightman-dev/ca983d25-977d-4820-8064-921331277a96/scratchpad/spec/fuse.py`
(ignore `merge_spanned` there: rejected).

## 1. `mt/ensemble.py`: `add_notes(notes, second) -> (notes, report)`

`notes`: the first detector's notes after the instrument restriction (each has `program` and `instrument`); `second`:
the notes of another detector (pitch / onset / offset; no instruments needed).

- The reference set is `notes` as given (fixed before anything is added). Drum events of `second` are ignored.
- A note of `second`, taken in the order (onset, pitch), is skipped ("already present") when a note of the reference
  set with the same pitch overlaps it in time (`a.onset < n.offset and a.offset > n.onset`).
- Otherwise it is added with the instrument chosen exactly as stage 12b moves a note: among the pitched reference
  notes within 12 semitones and with onsets within 2.0 s, the one with the nearest onset (ties: smaller pitch distance,
  then earlier in the list); none: the instrument with the most notes in the reference set (ties: lower program).
  The added note has `pitch`, `onset`, `offset`, `velocity` (the second detector's, default 64), `program`,
  `instrument`, `is_drum: false` and `"added_from": "second"`.
- Result sorted by (onset, pitch); inputs not modified. `report`: `already_present`, `added`, `added_to` {name: count}.
- No pitched note in `notes`: `ValueError`.

## 2. `mt/tracks.py`: tempo map

`write_tracks_midi(notes, path, velocities=None, beats=None, downbeats=None)`; without `beats` nothing changes (bytes
identical to stage 12b). With `beats` (seconds, increasing, at least 2) the file is written with `mido`:

- Extended beat list: beats are prepended with the first interval until the first one is `<= min(0, earliest onset)`,
  and appended with the last interval until the last one is `>= latest note end`.
- 480 ticks per beat; beat `k` of the extended list is tick `480 * k`; a time `t` between beats `k` and `k + 1` is tick
  `round(480 * (k + (t - b[k]) / (b[k + 1] - b[k])))`. A note's end tick is at least its start tick + 1.
- Track 0: a `set_tempo` at every beat `k` (`round((b[k + 1] - b[k]) * 1e6)` microseconds per quarter note; the last
  beat repeats the previous value), and the time signature. Numerator: with `downbeats`, each downbeat is mapped to
  the index of the nearest extended beat; the numerator is the most common difference between consecutive indices
  (ties: the smaller); without `downbeats`, or with fewer than two, 4. Denominator 4. Pickup: `p = (index of the
  first downbeat) % numerator`; when `p > 0` the file starts with a time signature `p/4` and switches to
  `numerator/4` at tick `480 * p`.
- One track per instrument in the stage 12a order with a track name and a program change; pitched instruments use
  channels 0 - 8 and 10 - 15 in that order (a 16th and later pitched instrument: `ValueError`), drums channel 9.
- Returns the same track dicts as before; when `beats` is given a dict `tempo` is attached to the function's result as
  a second return value **only through a new function** `tempo_summary(beats, downbeats, notes)` (so the existing
  return type does not change): `beats` (extended count), `numerator`, `pickup`, `bars`, and the 5 / 25 / 50 / 75 /
  95th percentiles of 60 / interval.

## 3. `mt/cli.py`, command `tracks`

- `--add-from NAME` (run that backend on the wav) and `--add-json FILE` (an existing detection of the second
  detector; the backend is not run). Order: detection -> sort -> restriction -> **add** -> merge -> dynamics -> MIDI.
  `--add-from` / `--add-json` without `--instruments` is allowed (then every instrument of the first detector is the
  reference set).
- `--beats NAME` (a beat backend), `--downbeats-from NAME` (as in `transcribe`), `--beats-json FILE` (an existing
  beat JSON with `beats` and `downbeats`; no backend run). With beats: `tracks.mid` carries the tempo map, and
  `tempo.json` (`tempo_summary` plus the beat backend's name) is written; one printed line
  (`tempo: N beats, numerator/4, pickup p, bpm p5/p50/p95 a/b/c`).
- `tracks_notes.json`: the `clean-up` report gains `"added": report or null`.
- Without the new options every output is byte-identical to stage 12b.

## 4. Tests

`tests/test_ensemble.py` (additions): a second-detector note overlapping a same-pitch note is skipped; a missing one is
added with the nearest instrument; far from everything -> the largest instrument; drum events of the second detector
ignored; `added_from` set; inputs not modified; `ValueError` without pitched notes.

`tests/test_tracks.py` (additions): with `beats` at an uneven spacing (e.g. 0.5, 1.0, 1.4, 1.9, 2.5 ...) the note
times read back with `pretty_midi` equal the onsets within 3 ms; the number of tempo events equals the number of
extended beats; `downbeats` on every third beat give 3/4; a first downbeat on the third beat gives a 2/4 pickup bar
followed by 3/4; no `downbeats` gives 4/4; a note before the first beat and one after the last are still at their
times (within 3 ms); without `beats` the bytes equal stage 12b's; the CLI with `--add-json` and `--beats-json` writes
`tempo.json` and the `added` report and runs no backend.

## 5. Measurement

- `scripts/eval_ensemble_cleanup.py`: add a third part "second detector added": for the clips with seeds 11, 22, 33
  (their `yourmt3` detections are under `out/ensemble_cleanup/` from stage 12b; run `basic_pitch` on the three clips
  and keep its output there too): detected / at a true onset for YourMT3+ alone, Basic Pitch alone, Basic Pitch with
  `merge_fragments`, fused (`add_notes`), fused with `merge_fragments`. No expected values are given for this
  three-clip subset; report what you measure. Add the table to `results/ensemble_cleanup.md` together with the
  operator's six-clip numbers from this brief under "operator's measurement before the implementation", and the
  sentence that YourMT3+ is poor on synthetic timbres so these clips cannot decide whether fusing helps on real
  orchestral audio.
- The operator's recording (statistics only; beats: run the backend once):
  `.venv/bin/python -m mt.cli tracks _staging/yt/kidKrks1FmA.wav --notes-json _staging/yt/orch/yourmt3.json
  --add-json _staging/yt/orch/basic_pitch.json --instruments "Strings,Reed,Pipe,Brass,Chromatic Percussion"
  --beats beat_this_dbn -o _staging/yt/orch_fused`.
  Expected: 4,454 detected; 6 drum events and 362 duplicates dropped; 823 moved (802 by context, 21 to the largest;
  810 Strings, 12 Reed, 1 Brass); 4,086 after the restriction; second detector: 2,185 already present, 1,155 added
  (Strings 1,085, Reed 57, Pipe 8, Chromatic Percussion 5); 5,241 before merging; 1,535 merges; 3,706 written
  (Strings 3,549, Reed 122, Pipe 22, Chromatic Percussion 9, Brass 4); velocity percentiles 5 / 25 / 50 / 75 / 95 =
  20 / 40 / 63 / 83 / 112 (25th: 40.25), 8 at the floor, 66 at 127; beats: 832 from the backend, 3 beats per bar.

## 6. README

Extend the stage 12 bullets: the new options, the rule for added notes in one sentence, the tempo map (a tempo event
at every beat, time signature from the tracker's downbeats, one signature for the whole piece: changes of meter are
not detected), the rejected alternatives (hand-written spectral detector; merging by the second detector's notes), the
limits (added notes inherit the second detector's errors, mainly harmonics of sounding notes; no reference for real
orchestral audio).

## Final report

The pytest summary line; new tests pass / fail; the synthetic table; the recording's printed lines next to the
expected values; commit hash (Conventional Commits, ending with
`Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>`); every deviation; anything failed or unverified.

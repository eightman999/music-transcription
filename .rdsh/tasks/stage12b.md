# Stage 12b: clean-up of a multi-instrument detection (allowed instruments, fragments of held notes)

Continues `.rdsh/tasks/stage12a.md` (commit 585b74e). Same rules (`.rdsh/tasks/stage4_common.md`), same prohibitions
(explicit-path commits only; nothing under `_staging/`, `data/`, `out/`, `backends/yourmt3/vendor/` committed; nothing
run on `data/asap5` or `data/asap_test2`; nothing installed or downloaded; statistics only from the operator's
recording, never note lists; do not touch `compose/`, `config/`, `songs/`, `tests/test_compose.py`, `ledger.jsonl`,
`data/stems`, `mt/synth.py`, `mt/schema.py`, `mt/backends.py`, `mt/score/*`).

## Why (operator's feedback and measurements)

The operator listened to the stage 12a rendering of the orchestral recording: better, still unnatural; and the piece
has no piano and no percussion (strings and winds only). In the YourMT3+ detection of that recording (4,454 notes):

- 1,133 notes are labelled "Acoustic Piano", 6 are drum events, 57 more are guitar / voice / bass / chromatic
  percussion. The model decodes 13 instrument channels separately, so an instrument cannot be forbidden inside the
  model: the notes have to be dropped or moved afterwards. Of the piano-labelled notes 30 % overlap a Strings note of
  the same pitch in time.
- Held notes are cut into pieces: of the 3,171 Strings notes, 1,757 start within 0.1 s of the end of a Strings note of
  the same pitch (504 of them overlap it).
- Whether the second of two such notes is a real new note can be read from the audio: between two real notes the level
  at that pitch falls, inside a held note it does not. Tested without a detector on five synthetic clips (four voices,
  held notes with slow loudness changes, 35 % true repeated notes; pairs taken from the truth): with a window of 4096,
  "level falls by less than 6 dB" merges 332 of 347 artificial splits of held notes, and wrongly merges 25 of 338 true
  repeated notes and 5 of 57 fast ones (shorter than 0.2 s). Windows of 2048 / 1024 were worse (41 + 12 and 62 + 21
  wrong merges). On the detector's output for three of the clips (130 detected notes, 71 at a true onset) the rule
  removes 18 notes and none of the 71: precision 0.546 -> 0.634. A rule on the rise at the second note was tried
  and rejected (it merged true onsets).

The numbers below are fixed. Do not adjust them against measurements.

## You own (may edit / create)

`mt/ensemble.py` (new), `mt/cli.py` (the `tracks` command only), `tests/test_ensemble.py` (new), `tests/test_tracks.py`
(additions), `scripts/make_sustain_clip.py` (new), `scripts/eval_ensemble_cleanup.py` (new),
`results/ensemble_cleanup.*` (new), `README.md`. You may commit.

Test command: `.venv/bin/python -m pytest -q --ignore=tests/test_compose.py --ignore=tests/test_smd.py
--ignore=tests/test_yourmt3_backend.py` (before your change: `1003 passed, 2 xfailed`).
The `yourmt3` backend may be run **only** on the three 60 s synthetic clips of section 4 (about 30 s each), one at a
time, and never while the test suite runs. Do not run it on the operator's recording (its detection exists).

Reference implementation (operator's prototype; your functions must give the same notes):
`/private/tmp/claude-501/-Users-eightman-dev/ca983d25-977d-4820-8064-921331277a96/scratchpad/dyn/ens_proto.py`
(`restrict`, `merge`). Write clean code of your own, but keep the rules, the order of operations and the tie-breaks.

## 1. `mt/ensemble.py`

`restrict_instruments(notes, allowed) -> (notes, report)`; `allowed`: instrument names as the detector writes them in
`"instrument"` (compared case-insensitively after stripping blanks), e.g. `["Strings", "Reed", "Pipe", "Brass"]`.

- An allowed note: not a drum event and its instrument name is in the list. `A` = the allowed notes as detected (fixed
  before anything is moved). No allowed note at all: `ValueError` naming the instruments that are present.
- Drum events are dropped.
- Another pitched note is dropped as a duplicate when a note of `A` with the same pitch overlaps it in time
  (`a.onset < n.offset and a.offset > n.onset`).
- Otherwise it is moved to an allowed instrument: among the notes of `A` within 12 semitones and with onsets within
  2.0 s, the one with the nearest onset (ties: smaller pitch distance, then earlier in `A`); its `program` and
  `instrument` are taken. No such note: the allowed instrument with the most notes in `A` (ties: lower program). The
  moved note gets `"reassigned_from": <its old instrument name>`.
- Result sorted by (onset, pitch); input dicts are not modified. `report`: counts `drums_dropped`,
  `duplicates_dropped`, `reassigned_context`, `reassigned_largest`, and `reassigned_to` {instrument name: count}.

`merge_fragments(samples, sr, notes) -> (notes, merged)`; constants `MERGE_NFFT = 4096`, `MERGE_HOP = 256` (both at
44.1 kHz, scaled like stage 12a), `MERGE_GAP = 0.3`, `MERGE_DIP_DB = 6.0`.

- Spectrogram in dB: `10 * log10(|Z|^2 + 1e-12)` from `scipy.signal.stft` (Hann, `padded=False`, `boundary=None`).
  The level of a pitch at a frame = the maximum over the three bins `k - 1, k, k + 1`, `k = round(f0 / df)`.
- Notes are grouped by (program, pitch); drum events and pitches whose `k` is not in `1 <= k < bins - 1` are passed
  through. Inside a group, in the order (onset, offset): `cur` = a copy of the first note, `last` = the first note.
  For every next note `b`: when `b.onset - cur.offset <= 0.3` (negative = overlapping), compute
  `dip = median(level over the frames with last.onset <= t <= max(last.offset, last.onset + 0.05))
       - min(level over the frames with min(cur.offset, b.onset) - 0.1 <= t <= b.onset + 0.05)`;
  when both frame sets are non-empty and `dip < 6.0`: `cur.offset = max(cur.offset, b.offset)`, `last = b`, the merge
  is counted, and `b` is not kept. Otherwise `cur` is emitted and `b` becomes the new `cur` and `last`.
- A merged note carries `"fragments": <number of detected notes it was made of>` (not set on unmerged notes). Result
  sorted by (onset, pitch); input dicts are not modified.

## 2. `mt/cli.py`, command `tracks`

- `--instruments "Strings,Reed,Pipe,Brass"` (default: none = keep everything, as today).
- `--merge audio|off` (default `audio`).
- Order: detection -> sort -> `restrict_instruments` (when given) -> `merge_fragments` (when `audio`) -> dynamics
  (stage 12a, on the cleaned notes) -> `tracks.mid`.
- `notes.json` stays the raw detection. New `tracks_notes.json`: the notes that were written (with the velocity that
  was written) and `clean-up` report (`{"instruments": report or null, "merged": count or null, "detected": n,
  "written": m}`). One printed line each for the restriction and for the merge.
- With `--merge off` and no `--instruments`, `tracks.mid` is byte-identical to stage 12a's output for the same input.

## 3. Tests

`tests/test_ensemble.py`:
- restriction: drums dropped; duplicate (same pitch, overlapping an allowed note) dropped; a note next to a reed line
  goes to the reed, one far from everything goes to the largest instrument; the tie-breaks; `reassigned_from` set;
  names compared case-insensitively; no allowed note -> `ValueError`; input not modified;
- merge (signals made in the test): one held tone detected as three touching pieces -> one note with
  `"fragments": 3` and the last offset; two separated tones of the same pitch (silence between, gap 0.1 s) -> two
  notes; two overlapping pieces of one held tone -> one; pieces farther apart than 0.3 s -> not merged even on a held
  tone; the same pitch in two different programs -> never merged with each other; a drum event passes through; a
  sample rate of 22,050 Hz gives the same decisions.

`tests/test_tracks.py` (additions): `tracks --notes-json ... --instruments ...` writes `tracks_notes.json` with the
report and only allowed programs appear in `tracks.mid`; `--merge off` without `--instruments` reproduces the stage
12a bytes (compare with `write_tracks_midi` called as stage 12a did).

## 4. Measurement (`scripts/make_sustain_clip.py`, `scripts/eval_ensemble_cleanup.py`, `results/ensemble_cleanup.*`)

- `scripts/make_sustain_clip.py`: copy the operator's generator
  `/private/tmp/claude-501/-Users-eightman-dev/ca983d25-977d-4820-8064-921331277a96/scratchpad/dyn/make_sustain.py`
  unchanged except for the header (original random notes, synthetic timbres).
- `scripts/eval_ensemble_cleanup.py --out <dir>` (default `out/ensemble_cleanup`, git-ignored):
  - clips: seeds 11, 22, 33 (60 s) and seeds 44, 55 with the `fast` argument;
  - **rule without a detector** (all five clips): the pairs exactly as in the operator's script
    `/private/tmp/claude-501/-Users-eightman-dev/ca983d25-977d-4820-8064-921331277a96/scratchpad/dyn/dipfeat.py`
    (same random generator seed 5, same order: true repeated notes of a voice with a gap of at most 0.3 s, and one
    artificial split per held note of at least 1 s), the dip computed with the same formula as `merge_fragments`.
    Expected at 6 dB: 332 of 347 artificial splits merged; 25 of 338 true repeated notes and 5 of 57 fast ones merged.
  - **with the detector** (seeds 11, 22, 33; run `yourmt3` once per clip, keep the detection under `--out`): detected
    notes, notes at a true onset (same pitch, onset within 0.08 s, each truth note used once, nearest first), before
    and after `merge_fragments`. Expected: 130 detected / 71 at a true onset before, 112 / 71 after.
  - Report every difference from the expected numbers as it is.
- `results/ensemble_cleanup.md` states: synthetic timbres; the detector finds few of the notes of these clips (71 of
  556), so the detector part is a small sample (38 close pairs); nothing here measures real orchestral recordings; the
  instrument restriction is a heuristic that has not been validated against a reference.
- The operator's recording (statistics only):
  `.venv/bin/python -m mt.cli tracks _staging/yt/kidKrks1FmA.wav --notes-json _staging/yt/orch/yourmt3.json
  --instruments "Strings,Reed,Pipe,Brass" -o _staging/yt/orch_clean`. Expected: 4,454 detected; 6 drum events and 362
  duplicates dropped; 828 moved (807 by context, 21 to the largest; 815 to Strings, 12 to Reed, 1 to Brass); 4,086
  notes before merging; 1,211 merges; 2,875 notes written (Strings 2,781, Reed 74, Pipe 16, Brass 4); velocity
  percentiles 5 / 25 / 50 / 75 / 95 = 20 / 39 / 62 / 82 / 112, 5 at the floor, 49 at 127.

## 5. README

Extend the stage 12a bullet (or add a 12b bullet): the two options, the two rules in one sentence each, the result
file, the limits (the restriction is a heuristic: a note the detector heard as piano is played by the nearest allowed
instrument, usually the strings; merging can join real repeated notes that are not separated by a fall in level, 7 to
9 % on the synthetic clips; nothing validated on real orchestral recordings).

## Final report

The pytest summary line; new tests pass / fail; the two synthetic tables next to the expected values; the recording's
printed lines next to the expected values; commit hash (Conventional Commits, ending with
`Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>`); every deviation; anything failed or unverified.

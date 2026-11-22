# Stage 4a: score model, MusicXML / MIDI writer, consistency checker, fixed-BPM baseline

Read `.rdsh/tasks/stage4_common.md` first: its rules and the score JSON definition are part of this brief.
Then read `mt/cli.py`, `mt/score_naive.py`, `mt/schema.py`, `tests/`.

## You own (may edit / create)

`mt/score/` (new package), `mt/cli.py`, `mt/score_naive.py` (delete it once nothing imports it), `tests/test_score_model.py`,
`tests/test_score_write.py`, `tests/test_score_check.py`, `tests/test_score_fixed.py`, existing tests that import
`mt.score_naive` or test `mt.cli`, `pyproject.toml`. **You may commit** (explicit paths only, see the common rules).
Two other agents work at the same time on `scripts/fetch_asap_subset.py` and `beat_backends/`: do not touch those.

## What is wrong today

`.venv/bin/python -m mt.cli transcribe out/synth/test.wav --backend naive --bpm 120 -o out/sample_synth_naive` writes an
`out.musicxml` with **zero notes** (`<part-list />` is empty) for every input: `mt/score_naive.py` puts plain `Stream`
objects into the score instead of parts. The existing test only checks that music21 can parse the file, so it passes.

## A. `mt/score/model.py`

`validate_score(doc) -> None` raises `ValueError` with a precise message for every violation of the score JSON definition
(time signature support, strictly increasing beats, grid rule for onset and end ticks, `dur_tick >= 1`, staff in {1, 2},
`first_downbeat` range, sorted notes, unique `src`, notes inside the beat range). `load_score(path)`, `save_score(doc, path)`.
Helpers: `ticks_per_bar(doc)`, `bar_start_tick(doc)` (= `first_downbeat * 12`), `tick_to_time(doc, tick)` (linear
interpolation inside a beat).

## B. `mt/score/voices.py`: one voice per staff (Phase 1b scope)

`to_events(doc) -> {1: [event, ...], 2: [...]}`: for each staff, notes that start on the same `onset_tick` form one chord event
`{"onset_tick", "dur_tick", "pitches": [...], "srcs": [...]}`. The event duration is the longest `dur_tick` of its notes, cut so
that the event ends no later than the next event onset of that staff. Events of a staff therefore never overlap.
This is a deliberate simplification (no independent voices yet); say so in the module docstring.

## C. `mt/score/write.py`

- `write_musicxml(doc, path)` with music21: a `Score` containing two `PartStaff` objects joined by a `layout.StaffGroup`
  (brace, name "Piano"), treble clef on staff 1 and bass clef on staff 2, the time signature, the key signature
  (`key.KeySignature(key_fifths)`), a metronome mark computed from the median inter-beat interval.
  Timeline: tick 0 of the score JSON is placed so that `first_downbeat` falls on a barline: if `first_downbeat > 0`, the first
  written measure is a full measure that starts with rests of `numerator - first_downbeat` beats (no anacrusis measure in
  Phase 1b). Event offsets in quarter lengths are exact `fractions.Fraction` values (a tick is 1/12 quarter in x/4 meters), so
  triplets come out as real tuplets. Events crossing a barline are split and tied; gaps become rests
  (use `makeMeasures` / `makeNotation` or build measures yourself, whichever gives a file that passes section D).
  Pitch spelling: choose sharps or flats per pitch class from the key signature (`key_fifths >= 0`: C# D# F# G# A#,
  otherwise Db Eb Gb Ab Bb; plus for `key_fifths >= 6` use E# and for `<= -6` use Cb, Fb). Keep it this simple.
- `write_midi(doc, path)` with pretty_midi: constant tempo taken from the median inter-beat interval, two instruments
  ("Right", "Left"), note times from ticks at that tempo (this is the quantised performance, not the original timing),
  velocity from the input notes when a `velocities` mapping `src -> velocity` is passed, else 80.

## D. `mt/score/check.py`: consistency checks, independent of the writer's internals

`check_musicxml(path, doc) -> list[str]` returns the list of problems (empty = pass). It re-reads the file with
`music21.converter.parse` and checks:

1. It parses and has exactly two staves (parts) with at least one note in total when `doc["notes"]` is not empty.
2. In every measure of every staff, the durations of notes + rests of each voice sum exactly to the bar length.
3. Inside a voice no two notes / chords overlap.
4. Round trip: after merging ties (`stripTies`), the multiset of `(staff, midi pitch, absolute onset in ticks from the first
   barline)` in the file equals the multiset expected from `to_events(doc)` (same shift as the writer uses).
5. The written time signature and key signature equal the ones in `doc`.

`python -m mt.score.check <file.musicxml> <score.json>` prints the problems and exits 1 when there are any.

## E. `mt/score/fixed.py`: baseline (i), the old fixed-BPM method expressed as a score JSON

`fixed_bpm_score(notes, bpm=120.0, hand_split_pitch=60) -> doc`: beats every `60 / bpm` s starting at 0.0 and extended past the
last onset, time signature 4/4, `first_downbeat` 0, `key_fifths` 0, onset and end rounded to the nearest 16th
(ticks 0, 3, 6, 9; `dur_tick >= 3`), staff 1 when `pitch >= hand_split_pitch` else 2. When two notes of the same pitch land on
the same `onset_tick`, keep the first and drop the other.

## F. `mt/cli.py`

`transcribe` keeps its interface and now goes through `fixed_bpm_score` -> `write_musicxml` / `write_midi`, also writes
`score.json`, runs `check_musicxml` and prints `check: OK` or the problems (exit code 1 on problems).

## Tests (no dataset, no learned backend)

- Model: each validation rule has a failing example.
- Writer + checker on hand-made score JSONs: (a) a C major scale in quarters; (b) a note that crosses a barline (tie);
  (c) an 8th-note triplet; (d) a pickup (`first_downbeat = 3` in 4/4); (e) chords on both staves; (f) 3/4 and 2/4;
  (g) `key_fifths` -3 and +4 (spelling: pitch 63 is written E-flat with -3 and D-sharp with +4);
  (h) 300 random valid notes with a fixed seed. For every case `check_musicxml` returns no problem, and the number of
  `<note>` elements that are not rests is > 0.
- The checker catches errors: take a correct file, break it in three different ways (delete one note, change one pitch,
  change the time signature in the score JSON) and assert that each is reported.
- CLI on the synthetic clip (`scripts/make_test_wav.py` output, naive backend): `out.musicxml` contains exactly the 16 notes
  (pitch multiset equal to the ground truth), `check: OK`.
- `mt/score_naive.py` is gone and nothing imports it.

## Run and report

1. `.venv/bin/python -m pytest -q --ignore=tests/test_compose.py`
2. `.venv/bin/python scripts/make_test_wav.py && .venv/bin/python -m mt.cli transcribe out/synth/test.wav --backend naive --bpm 120 -o out/sample_synth_naive`
3. `grep -c "<note" out/sample_synth_naive/out.musicxml`
4. Commit.

Final report: the pytest summary line, the output of steps 2 and 3 copied verbatim, anything that failed, every deviation.

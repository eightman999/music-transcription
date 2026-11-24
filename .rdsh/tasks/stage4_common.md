# Phase 1b (score writing): rules common to every stage-4 brief

Working directory: `/Users/eightman/dev/tools/music-transcription`. Plan context: `PLAN.md` section 5 (Japanese).

## Other people's work in this repository: do not disturb it

Somebody else is working in this repository **right now** on a different feature and has uncommitted changes in
`compose/`, `config/`, `songs/`, `tests/test_compose.py`, `ledger.jsonl`, `data/stems`.

- Never edit, move, format or delete anything there. Do not edit `mt/synth.py` or `mt/schema.py` (they are used by that work).
- **Forbidden git commands**: `git add -A`, `git add .`, `git commit -a`, `git stash`, `git checkout`, `git restore`, `git reset`,
  `git clean`, `git rebase`. Losing the other person's uncommitted work would be a serious incident.
- Unless your brief says you may commit, run no git command that writes. If you may commit: `git add <explicit paths>` only,
  then `git commit` with a Conventional Commits message; check `git status --short` before and after and make sure that only
  your own files were staged.
- Run tests with `.venv/bin/python -m pytest -q --ignore=tests/test_compose.py` (the other test file is slow and not yours).

## Hard rules

- No sudo. Never type or print credentials. If something asks for a login or registration, stop that item and report it.
- Do not invent numbers. Every number in a result file or in your report must have been printed by a command you ran in this
  session. Never write "done" for a step whose command you did not run to completion. Anything not measured is "未測定".
- Do not weaken or delete an existing test to make it pass.
- Run everything with `.venv/bin/python` (Python 3.11). New core dependencies: `uv pip install --python .venv/bin/python <pkg>`
  and add them to `pyproject.toml`.
- The sandbox lets you write only inside the working directory. `./data` is a symlink to a shared directory: you can read it,
  you cannot write to it. Scripts take `--out <dir>`; for your own runs use `_staging/<name>/` (git-ignored).
- Shell commands may run up to 15 minutes. Free disk space is limited (about 19 GB): do not download anything large that the
  brief does not ask for.
- Datasets are CC BY-NC-SA (evaluation only): never add audio, MIDI or MusicXML of a dataset to git.

## The score JSON (the one intermediate representation of Phase 1b)

Every method (ours and the baselines) is converted to this representation; the writer and all metrics work from it.

```json
{
  "source": {"notes": "path or description", "method": "fixed_bpm"},
  "time_signature": [4, 4],
  "key_fifths": -3,
  "beats": [0.50, 1.01, 1.49, ...],
  "first_downbeat": 1,
  "notes": [
    {"src": 0, "pitch": 60, "onset_tick": 0, "dur_tick": 12, "staff": 1}
  ]
}
```

- `time_signature`: `[2|3|4, 4]` (simple) or `[6|9|12, 8]` (compound, stage 7b). One beat is one unit of the beat of that
  meter: a quarter note in x/4, a dotted quarter in 6/8, 9/8 and 12/8. A bar has `numerator` beats (x/4) or `numerator / 3`
  beats (compound); `model.is_compound(doc)` and `model.beats_per_bar(doc)` give the two (never use `time_signature[0]` as
  "beats per bar"). A 3/8 piece is not representable (the quantiser path gives 3/4 with the eighth as the beat).
- `beats`: beat times in seconds, strictly increasing, one entry per beat as defined above. The list must cover every note:
  the first beat is at or before the earliest note onset and the last beat is at or after the latest note onset (a method
  extrapolates its grid with the first / last inter-beat interval when needed).
- Positions are integers in **ticks, 12 ticks per beat**, counted from `beats[0]` (tick 0). The allowed grid inside a beat is
  16th notes and 8th-note triplets in a simple meter: `tick % 12` must be one of `0, 3, 4, 6, 8, 9`, for `onset_tick` and for
  `onset_tick + dur_tick`. `dur_tick >= 1` therefore means at least 1 tick between two grid points (the smallest is 1: 3 -> 4).
  In a compound meter the grid is `tick % 12` in `0, 2, 4, 6, 8, 10` (eighths and sixteenths of the dotted-quarter beat; an
  eighth is 4 ticks, a sixteenth 2 ticks); there are no tuplets and the no-mixed-beat rule does not apply.
- `first_downbeat`: index into `beats` of the first downbeat, `0 <= first_downbeat < beats_per_bar`. Bars start every
  `beats_per_bar` beats from there. Beats before it form a pickup.
- `key_fifths`: number of sharps (positive) or flats (negative), -7..7.
- `staff`: 1 = upper staff (right hand), 2 = lower staff (left hand).
- `voice` (optional, stage 6b): 1 or 2 within the staff; absent = 1. `voices.to_events(doc)` returns the written events per
  `(staff, voice)`. The default pipeline writes one voice per staff (no `voice` key).
- `src`: index of the note in the input note list (sorted by (onset, pitch)) from which this score note was made. Input notes
  may be dropped (then no score note has that `src`); a `src` appears at most once.
- `notes` is sorted by `(onset_tick, pitch)`.
- `pedal` (optional, stage 9a): `[[on_tick, off_tick], ...]`, sustain-pedal spans as integer ticks (`0 <= on < off`), sorted and not
  overlapping, counted from `beats[0]` like the notes (they are not on the note grid). A document without the key has no pedal. The MIDI
  writer turns each span into controller 64 = 127 at `on` and 0 at `off` on both instruments; MusicXML has no pedal marks.
- `cents` (optional per note, stage 10a): the note's measured pitch in cents relative to A = 440 Hz equal temperament (float, -70..70, raw value; absent = not
  measured; `mt.score.cents.measure_cents`). `tuning` (optional, top level): `{"offset_cents", "a4_hz", "measured", "notes", "spread_50", "spread_90"}`, the summary of the
  measured values (offset = their median, 0.0 with fewer than 20 measured; spread = half / 90 % of the measured notes lie within that many cents of the offset). A
  note's deviation is its `cents` minus `tuning.offset_cents`. The writers use it only on request: `--microtones quarter` writes a note with a deviation of at least 25 cents
  a quarter tone above / below its detected pitch (alter +-0.5 added to the usual spelling), `--midi-cents bend` plays a note with a deviation of at least 10 cents with a
  pitch bend equal to it (extra piano channels). Without these options the keys are ignored by every writer.

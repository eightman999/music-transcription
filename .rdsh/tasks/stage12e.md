# Stage 12e: a MIDI renderer that keeps the MIDI's timing, and the strings split into five parts

Continues `.rdsh/tasks/stage12d.md` (commits 4f770eb, aa84205). Same rules (`.rdsh/tasks/stage4_common.md`), same
prohibitions (explicit-path commits only; nothing under `_staging/`, `data/`, `out/`, `backends/yourmt3/vendor/`
committed; nothing run on `data/asap5` or `data/asap_test2`; nothing installed or downloaded; statistics only from
the operator's recording and from PHENICX-Anechoic, never note lists; do not touch `compose/`, `config/`, `songs/`,
`tests/test_compose.py`, `ledger.jsonl`, `data/stems`, `mt/synth.py`, `mt/schema.py`, `mt/backends.py`, `mt/score/*`).
Do not run any note-detection backend (all detections exist).

## Why (operator's feedback and measurements)

The operator listened to the stage 12d rendering: "everything is lumped into one Strings part: expect at least 1st,
2nd, 3rd strings; still unbearable to listen to; compare the spectrograms and you will see".

- The spectrograms of the recording and of the MuseScore rendering side by side (first 20 s): the rendering is 0.7 to
  1.2 s late, notes are smeared into each other, the upper partials are far too strong. MuseScore is a notation
  program: it turns the real-time MIDI into a score (its "human performance" import, measured in stage 12c) and plays
  that. Correlation of the loudness contours (0.5 s windows): 0.581.
- The same MIDI rendered with macOS's built-in General MIDI synthesizer in exact MIDI time (operator's prototype
  `/private/tmp/claude-501/-Users-eightman-dev/ca983d25-977d-4820-8064-921331277a96/scratchpad/render/
  render_midi.swift`, 3 s for a 355 s file): the notes start where they start in the recording, correlation 0.935.
  One defect of the prototype: the wav it writes is read as empty by `soundfile` (the `AVAudioFile` is never closed
  before the process exits; `ffmpeg` could still read it).
- Strings into parts, measured on the two PHENICX development pieces (operator's prototype `.../scratchpad/phx/
  split_proto.py`; reference classes violin / viola / cello / doublebass, the two violin parts count as violin):
  with the **reference** string notes (3,281) the class is right for 0.648 by register alone and for 0.729 with
  continuity (2,392); with the **detected** string notes of the chosen configuration that lie at a reference string
  onset (2,213) the class is among the instruments playing that note for 0.708 (1,566). Rule: the variant with the
  higher share on the reference notes -> register + continuity.
- Sound of the split strings on the operator's recording (long-term spectrum in 24 bands against the recording, mean
  absolute difference): the string-ensemble program on every part 1.7 dB; solo violin / viola / cello / contrabass
  programs 6.1 dB (the bass is 11 - 28 dB too weak). So for listening the parts keep the ensemble program; for a score
  they need the solo programs (clefs and instrument names in a notation program).

## You own (may edit / create)

`tools/render_midi.swift` (new), `mt/render.py` (new), `mt/ensemble.py`, `mt/tracks.py`, `mt/cli.py` (the `tracks`
command and a new `render` command), `tests/test_ensemble.py`, `tests/test_tracks.py`, `tests/test_render.py` (new),
`scripts/eval_phenicx.py`, `results/phenicx_split_*` (new), `README.md`. You may commit.

Test command: `.venv/bin/python -m pytest -q --ignore=tests/test_compose.py --ignore=tests/test_smd.py
--ignore=tests/test_yourmt3_backend.py` (before your change: `1035 passed, 2 xfailed`).

## 1. Renderer

- `tools/render_midi.swift`: the operator's prototype (system sound bank
  `/System/Library/Components/CoreAudio.component/Contents/Resources/gs_instruments.dls`, offline rendering, every
  program used by the file preloaded, 3 s of tail), with the file-closing defect fixed so that `soundfile` reads the
  whole wav. Keep the command line `render_midi <in.mid> <out.wav> [sound bank]`.
- `mt/render.py`: `render_midi(mid_path, wav_path) -> dict` builds the tool with `swiftc -O` into
  `out/tools/render_midi` when the binary is missing or older than the source, runs it and returns
  `{"seconds": ..., "bank": ...}`; a clear `RuntimeError` when not on macOS, when `swiftc` is missing or when the
  sound bank file does not exist. `available() -> bool`.
- CLI `python -m mt.cli render <in.mid> -o <out.wav | out.mp3>`: `.mp3` goes through `ffmpeg` (error message when
  `ffmpeg` is missing). `tracks --render` writes `<dir>/tracks.wav` and, when `ffmpeg` exists, `<dir>/tracks.mp3`.
- `tests/test_render.py` (skipped when `available()` is false): a small MIDI with two notes at 0.5 s and 1.5 s; the
  wav is read by `soundfile` with a length within 0.2 s of MIDI length + 3 s; it is silent before 0.45 s (below 1 %
  of the peak) and the first sample above 10 % of the peak lies between 0.45 and 0.60 s, likewise for the second note
  after a silent gap if the first note is short enough to have decayed (choose lengths so that it has).

## 2. `mt/ensemble.py`: `split_strings(notes, programs="ensemble") -> (notes, report)`

Exactly the operator's prototype (`split_strings` in `split_proto.py`, the `continuity=True` variant; keep the
constants: parts and their program / lowest / highest / centre pitch, slice 0.05 s, memory 2.0 s, range cost 100,
centre weight 0.25; keep the order of operations and the tie-breaks):

- Only notes whose instrument is `"Strings"` (case-insensitive) are split; everything else passes through unchanged.
- Each split note gets `"instrument"` = the part's name (`Violin I`, `Violin II`, `Viola`, `Cello`, `Contrabass`),
  `"part": 0..4`, `"split_from": "Strings"`, and `"program"`: with `programs="ensemble"` the note keeps its program
  (48); with `programs="solo"` 40 / 40 / 41 / 42 / 43.
- Result sorted by (onset, pitch); inputs not modified; `report`: notes per part.
- `ValueError` for an unknown `programs`.

## 3. `mt/tracks.py` and CLI

- Tracks are grouped by (program, is_drum, **instrument name**), so that Violin I and Violin II are two tracks. For
  every detection used so far one program has one name, so existing outputs must stay byte-identical: check it on the
  operator's recording (`tracks` without the new options against the existing `_staging/yt/orch_v4_listen/tracks.mid`)
  and say so in the report.
- Track order: unchanged ("more notes first") unless parts are present; `write_tracks_midi(..., order="count" |
  "score")`, and `order="score"` is: Pipe, Reed, Brass, Chromatic Percussion, then any other instrument by note count,
  then Violin I, Violin II, Viola, Cello, Contrabass, drums last. The CLI uses `order="score"` when `--split-strings`
  is given.
- CLI `tracks --split-strings ensemble|solo` (default: not split). Order: detection -> restriction -> add -> merge ->
  **split** -> dynamics -> MIDI. `tracks_notes.json`'s report gains `"split": report or null` (only written when the
  option is used, as stage 12c did for `added`).

## 4. Measurement (order matters)

1. `scripts/eval_phenicx.py --split --pieces beethoven bruckner`: for each piece and in total, the three shares above
   (reference notes by register only; reference notes with continuity; detected notes of the chosen configuration)
   with their counts, and per true class the share right. Expected totals: 0.648 (2,127 / 3,281), 0.729
   (2,392 / 3,281), 0.708 (1,566 / 2,213). Write `results/phenicx_split_dev.md` + `.json`. The "register only"
   variant exists only in the evaluation script.
2. Full test suite, **commit 1** (everything except the test-piece results).
3. Only after commit 1, once: the same on `mahler mozart` -> `results/phenicx_split_test.md` + `.json`, **commit 2**.
   Change nothing afterwards.
4. The result files state: four classes only (the reference does not distinguish first and second violins, so that
   split is not validated at all); the registers of the string instruments overlap, so register and continuity cannot
   separate them reliably; anechoic recordings mixed by summation.
5. The operator's recording (statistics only):
   `.venv/bin/python -m mt.cli tracks _staging/yt/kidKrks1FmA.wav --notes-json _staging/yt/orch/yourmt3.json
   --add-json _staging/yt/orch/basic_pitch.json --instruments "Strings,Reed,Pipe,Brass,Chromatic Percussion"
   --split-strings ensemble --render -o _staging/yt/orch_v5_listen`, and the same with `--split-strings solo
   --beats-json _staging/yt/orch_fused/beats.json --quantize 4 -o _staging/yt/orch_v5_score` (no `--render`).
   Expected parts: Violin I 799, Violin II 972, Viola 921, Cello 522, Contrabass 538 (3,752 string notes).

## 5. README

The renderer (why: the MuseScore numbers above; macOS only; the sound bank is Apple's and is not copied anywhere),
`--split-strings` (rule in two sentences, the measured shares, the limits), the advice "listen with `--render`, read
the score with `--beats ... --quantize 4 --split-strings solo`".

## Final report

The pytest summary line; new tests pass / fail; the byte-identity check of section 3; the development shares next to
the expected values; the test shares; the printed lines of the two runs on the recording and the duration of the
rendered wav; the two commit hashes (Conventional Commits, each ending with
`Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>`); every deviation; anything failed or unverified.

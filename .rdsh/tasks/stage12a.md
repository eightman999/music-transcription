# Stage 12a: dynamics measured on the audio, and a multi-track MIDI for multi-instrument detections

Read `.rdsh/tasks/stage4_common.md` (rules: other people's uncommitted work, forbidden git commands, no invented
numbers), then `mt/score/cents.py` (the pattern for "measure something per detected note on the audio") and the
`transcribe` command in `mt/cli.py`.

## Why (operator's measurements)

- The operator listened to the multi-track MIDI made from the YourMT3+ detection of an orchestral recording and said
  the dynamics are missing. That detector reports velocity 64 for every note.
- The level of a note can be measured on the audio at the note's own pitch. The operator's assistant compared variants
  on two synthetic clips with known per-note level (4 voices, 60 s each, 276 + 285 notes, 24 dB range) and on the ten
  piano recordings of `data/asap_dev` (reference notes, compared with the reference key velocity). Spearman
  correlation, mean over the recordings:

  | variant | synthetic (level against the true level) | piano (level against the key velocity) |
  |---|---|---|
  | fundamental, peak over the note, 4096 | 0.942 | 0.620 |
  | fundamental, peak, 8192 | 0.960 | 0.596 |
  | **fundamental, shared, peak, 4096** | **0.957** | **0.621** |
  | fundamental, shared, peak, 8192 | 0.968 | 0.596 |
  | fundamental, mean over the note, 4096 | 0.948 | 0.606 |
  | partials 1-2, peak, 4096 | 0.866 | 0.629 |
  | partials 1-2, shared, peak, 4096 | 0.901 | 0.633 |
  | partials 1-3, shared, peak, 4096 | 0.896 | 0.624 |
  | partials 1-5, peak, 4096 | 0.815 | 0.586 |
  | partials 1-5, shared, peak, 4096 | 0.868 | 0.595 |
  | partials 1-5, shared, mean, 4096 | 0.891 | 0.570 |
  | partials 1-5, shared, peak, 8192 | 0.883 | 0.566 |
  | partials 1-5, shared, peak, 2048 | 0.806 | 0.586 |
  | partials 1-8, shared, peak, 4096 | 0.856 | 0.579 |

  Rule (fixed before the second round): the variant with the highest mean of the two columns. That is "fundamental,
  shared, peak, 4096" (0.789). On the synthetic clips its error after removing the median offset is 1.17 dB on average
  (90 % of the notes within 2.11 dB).
- On the piano the detector's own velocity is far better: Transkun's velocity against the reference on the same ten
  recordings has correlation 0.985 and a mean error of 2.0 velocity steps (40,235 matched notes of 42,035). So the
  measurement is **not** the default of `transcribe`; it is for detectors that give no velocity.
- On the orchestral recording (4,448 pitched notes from YourMT3+), a plain synthetic rendering of the notes follows the
  loudness contour of the recording (0.5 s windows, dB) with correlation 0.468 when every note has velocity 64 and
  0.865 with the measured velocities; the rendering's range (5th to 95th percentile) goes from 13.4 dB to 30.4 dB
  against 29.1 dB in the recording.

The numbers of the chosen variant are fixed below. Do not adjust them against measurements.

## You own (may edit / create)

`mt/score/dynamics.py` (new), `mt/tracks.py` (new), `mt/cli.py`, `tests/test_score_dynamics.py` (new),
`tests/test_tracks.py` (new), `scripts/make_dynamics_clip.py` (new), `scripts/eval_dynamics.py` (new),
`results/dynamics_*` (new), `README.md`. You may commit (explicit paths only; never anything under `data/`, `out/`,
`_staging/`, `backends/yourmt3/vendor/`). Do not touch `compose/`, `config/`, `songs/`, `tests/test_compose.py`,
`ledger.jsonl`, `data/stems`, `mt/synth.py`, `mt/schema.py`, `mt/backends.py`, `mt/score/write.py`.

Test command: `.venv/bin/python -m pytest -q --ignore=tests/test_compose.py --ignore=tests/test_smd.py
--ignore=tests/test_yourmt3_backend.py` (before your change: `987 passed, 2 xfailed`). Do not run
`tests/test_yourmt3_backend.py` and do not run the `yourmt3` backend at all (it needs 8 GB and 8 minutes; the
detection of the operator's recording already exists).

## 1. `mt/score/dynamics.py`

Constants: `NFFT = 4096`, `HOP = 512` (both at 44.1 kHz), `MAX_SPAN = 1.0`, `REF_PERCENTILE = 95.0`,
`REF_VELOCITY = 112`, `DB_PER_DECADE = 40.0`, `VEL_MIN = 8`, `VEL_MAX = 127`, `FALLBACK_VELOCITY = 64`.

`measure_levels(samples, sr, notes) -> List[Optional[float]]` (dB, arbitrary reference, same order as `notes`):

- Window length `n = round(NFFT * sr / 44100)` made even (`n += n % 2`), hop `round(HOP * sr / 44100)`. Power
  spectrogram `P = |Z|^2` (float32 is enough) from `scipy.signal.stft(x, fs=sr, nperseg=n, noverlap=n - hop,
  window="hann", padded=False, boundary=None)`; the frame times are the ones `stft` returns; `df = sr / n`.
- A note with `is_drum` true is not measured (`None`). For the others: `k = round(f0 / df)` with
  `f0 = 440 * 2 ** ((pitch - 69) / 12)`; when not `1 <= k < number_of_bins - 1` the note is not measured. Its bins are
  `k - 1, k, k + 1`.
- Its frames: indices `a .. b - 1` with `a = searchsorted(times, onset - 1e-9)` and
  `b = searchsorted(times, min(offset, onset + MAX_SPAN))`. When `b <= a`: the single frame whose time is nearest to
  `onset + 0.05`.
- Sharing: count, for every (bin, frame), how many measured notes have that bin among their three bins in that frame.
  The note's energy in a frame is the sum over its three bins of `P / count`. Its level is
  `10 * log10(max over its frames + 1e-12)`.
- Empty audio or no frames: every note `None`.

`velocities_from_levels(levels) -> List[int]`: `ref` = the 95th percentile (`numpy.percentile`) of the measured
levels; a measured note gets `round(112 * 10 ** ((level - ref) / 40))` clipped to 8..127; a note without a level gets
the median of the measured notes' velocities (rounded to int); when nothing was measured every note gets 64.
(40 dB per decade is the standard velocity-to-level curve of sample-based synthesizers: amplitude proportional to the
square of the velocity. With it the played-back level differences equal the measured ones.)

`dynamics_summary(levels, velocities) -> dict`: `notes`, `measured`, `ref_db`, the 5 / 25 / 50 / 75 / 95th percentiles
of `level - ref` (measured notes) and of the velocities of the measured notes, `at_floor` (velocity 8), `at_ceiling`
(velocity 127).

`load_mono` is in `mt/score/cents.py`; import it, do not copy it.

## 2. `mt/tracks.py`

`write_tracks_midi(notes, path, velocities=None) -> List[dict]`: a MIDI in real time (`pretty_midi.PrettyMIDI(
initial_tempo=120)`, note start = onset, end = `max(offset, onset + 0.03)`), one instrument per `(program, is_drum)`
in the order "more notes first, then lower program". A note without `"program"` counts as program 0, without
`"is_drum"` as false. Instrument name = the notes' `"instrument"` when present, else `"Program <n>"`; drum instruments
are created with `is_drum=True`. Velocity = `velocities[i]` when given (list aligned with `notes`), else the note's
`"velocity"`, clipped to 1..127. Returns one dict per track (`program`, `is_drum`, `name`, `notes`, `velocity_median`).

## 3. `mt/cli.py`

- `transcribe --dynamics backend|measure` (default `backend`: every existing output stays byte-identical). With
  `measure`: the velocities that go into `write_midi` are `velocities_from_levels(measure_levels(...))` computed on the
  sorted note list (the same list `velocities` is built from today); `dynamics.json` (the summary) is written to the
  output directory and one line is printed (`dynamics: measured M of N notes, velocity p5/p50/p95 a/b/c`).
- New subcommand `tracks <input_wav> -o <dir> [--backend NAME (default yourmt3)] [--notes-json FILE]
  [--dynamics measure|backend (default measure)]`: runs the backend unless `--notes-json` gives an existing detection
  JSON (then the backend is not run), sorts the notes by (onset, pitch), writes `<dir>/notes.json` (the detection),
  `<dir>/tracks.mid` (`write_tracks_midi`) and, with `measure`, `<dir>/dynamics.json`; prints the summary line and one
  line per track (name, program, notes, median velocity). Drum events keep the backend's velocity.

## 4. Tests

`tests/test_score_dynamics.py` (synthetic signals made in the test; tolerances as stated):

- two sine tones of the same pitch at different times, amplitudes 0.1 and 0.4: level difference 12.04 dB within 0.5;
- two simultaneous tones a twelfth apart with different amplitudes: each level follows its own tone (difference
  between the two levels = 20 log10 of the amplitude ratio within 0.7 dB);
- the same pitch twice at the same time (two entries in `notes`, one tone in the audio): each level is 3.01 dB (within
  0.3) below the level measured with a single entry;
- a drum note, and a pitch whose bin is out of range (pitch 0 at 44.1 kHz): `None`; no notes: `[]`; empty audio: all
  `None`;
- a note shorter than one hop is still measured (the nearest-frame rule);
- the amplitude-ratio test at 22,050 Hz gives the same difference within 0.5 dB;
- `velocities_from_levels`: the 95th-percentile level maps to 112; a level 12.04 dB below it to 56; clipping at 8 and
  at 127; an unmeasured note gets the median; nothing measured gives 64 everywhere.

`tests/test_tracks.py`: tracks by program in the stated order; drum flag; given velocities are written and clipped;
note times read back with `pretty_midi` equal the onsets within 1 ms; notes without `"program"` give one track with
program 0; the `tracks` subcommand with `--notes-json` (a small detection JSON and wav made in the test) writes the
three files and does not call the backend; `transcribe` on a small synthetic wav (as the existing CLI tests do) gives a
byte-identical `out.mid` with and without `--dynamics backend`, and with `--dynamics measure` writes `dynamics.json`
and an `out.mid` that has the same note count.

## 5. Measurement (`scripts/make_dynamics_clip.py`, `scripts/eval_dynamics.py`, `results/dynamics_synth.*`,
`results/dynamics_dev.*`)

- `scripts/make_dynamics_clip.py`: copy the operator's generator
  `/private/tmp/claude-501/-Users-eightman-dev/ca983d25-977d-4820-8064-921331277a96/scratchpad/dyn/make_dyn.py`
  unchanged except for the header (original random notes, synthetic timbres; the truth has `rms_db` per note).
- `scripts/eval_dynamics.py --out <dir>` (default `out/dynamics`, git-ignored):
  - synthetic: clips with seeds 101 and 202 (60 s). With the truth notes: Spearman correlation of the measured level
    with `rms_db`, and the error after removing the median offset (mean, 90th percentile), per clip and mean; the same
    two error numbers for `40 * log10(velocity / 127)` of the mapped velocities. Expected (operator): mean correlation
    0.957, mean error 1.17 dB, 90th percentile 2.11 dB. Report any difference as it is.
  - piano: every recording of `data/asap_dev`, and of `data/asap_dev2` in a second table marked "not used to choose
    the variant" (reference notes from `<slug>.gt.json` sorted by (onset, pitch), audio `<slug>.wav`): Spearman
    correlation of the measured level with the reference velocity; and, from `out/detect/<dataset>/transkun/
    <slug>.json`, Transkun's velocity against the reference for the matched notes (same pitch, onset within 0.05 s,
    each detected note used once, nearest onset first): correlation, mean absolute error, matched / reference notes.
    Expected on `asap_dev`: 0.621 measured; Transkun 0.985, 2.0 steps, 40,235 of 42,035.
  - Never run anything on `data/asap5` or `data/asap_test2`.
- `results/dynamics_synth.md` contains the variant table of this brief under the heading "choice of the variant
  (operator's measurement, before the implementation)", then your numbers. `results/dynamics_dev.md` states: the piano
  audio of these datasets comes from MAESTRO, on which Transkun was trained, so its figure is favourable to it; the
  correlation over all keys mixes loudness with the keys' different spectra; velocity and measured level are not the
  same quantity.
- The operator's recording (statistics only; nothing from `_staging/` is committed; never print note lists):
  `.venv/bin/python -m mt.cli tracks _staging/yt/kidKrks1FmA.wav --notes-json _staging/yt/orch/yourmt3.json
  -o _staging/yt/orch_dyn`. Expected: 4,448 pitched notes measured, velocity percentiles 5 / 25 / 50 / 75 / 95 =
  22 / 42 / 63 / 83 / 112, 9 notes at the floor, 79 at 127. Report the summary line and the track lines.

## 6. README

One bullet for stage 12a (the option, the subcommand, the rule in one sentence, where the results are, the limits:
one value per note, so a crescendo inside a held note is not described; one reference level for the whole recording;
instruments with different spectra are not comparable to the decibel). In the stage 10a bullet, the description of
which partial gives the value predates stage 10b: add the stage 10b rule (the fundamental's value is kept unless
another usable partial differs by more than 15 cents; without the fundamental two agreeing partials are needed).

## Final report

The pytest summary line; new tests pass / fail; the synthetic numbers and the two piano tables (means) next to the
expected values; the recording's summary and track lines; commit hash (Conventional Commits message ending with the
line `Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>`); every deviation from this brief; anything failed
or unverified.

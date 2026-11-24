# Stage 10a: measure each note's pitch in cents; tuning report, quarter-tone accidentals, MIDI pitch bend

Read `.rdsh/tasks/stage4_common.md` (rules, score JSON), then `mt/cli.py`, `mt/backends.py`, `mt/score/model.py`, `pipeline.py`,
`write.py`, `check.py`, `from_musicxml.py`, `pedal.py` and their tests.
Test command: `.venv/bin/python -m pytest -q --ignore=tests/test_compose.py --ignore=tests/test_smd.py`
(now `955 passed, 2 xfailed`).

## Why (operator's measurements)

- The note detectors report one of 88 keys; nothing finer reaches the score or the MIDI.
- Reading the spectral peaks right after each detected onset gives the pitch in cents. On a real piano recording 906 of
  1,729 notes could be measured; the same key measured repeatedly varies by 1.8 cents (median IQR); the recording sits
  -1.1 cents from A = 440 Hz and no note is more than 25 cents from its key's median (a piano has no microtones; what is
  measured there is the tuning).
- On synthetic audio with known pitches (decaying harmonic tones with chords, and a sustained line with quarter tones) the
  measurement on top of detected notes is right to 0.08 cents and classifies every quarter tone correctly (107 / 107 and
  11 / 11). That is the ceiling on clean, perfectly harmonic tones, not the accuracy on real recordings.
- One number per note cannot describe vibrato or a glide. That is accepted in this stage.

Everything here is an **explicit option, off by default**: with the options off every existing output stays byte-identical.

## You own (may edit / create)

`mt/score/cents.py` (new), `model.py`, `pipeline.py`, `write.py`, `check.py`, `from_musicxml.py`, `mt/cli.py`, their tests,
`tests/test_score_cents.py` (new), `scripts/eval_cents.py` (new), `results/cents_*` (new), `README.md` (Phase 1b section
only), `.rdsh/tasks/stage4_common.md` (score JSON definition only), `_staging/yt/out_cents/`. You may commit (explicit
paths only; nothing under `_staging/`, `data/`, `out/`). Do not touch `compose/`, `config/`, `songs/`,
`tests/test_compose.py`, `ledger.jsonl`, `data/stems`, `mt/synth.py`, `mt/schema.py`. Nothing is run on `data/asap5` or
`data/asap_test2`.

## 1. `mt/score/cents.py`

`measure_cents(samples, sr, notes, pedal=None) -> list[Optional[float]]` (same order as `notes`; mono float samples).
Per note (pitch `p`, onset `t`), all numbers fixed:

- Window: starts 0.04 s after the onset; length 0.30 s, shortened to the time until the note's next same-pitch onset or
  the end of the audio, never below 0.12 s (shorter: not measured). Hann window, zero-padded FFT (at least 2^18 points at
  44.1 kHz, scaled with the sample rate).
- Partials `h` = 1, 2, 3 of `f = 440 * 2^((p - 69) / 12)`. For a partial: the highest peak within +-70 cents of `h * f`,
  refined by parabolic interpolation on the log magnitude. The peak is *clear* when it is not at the edge of the band
  and its magnitude is at least 4 times the median magnitude of the band.
- A partial is *blocked* when another note sounding during the window (its onset before the window's end and its end
  after the window's start; ends are the sounding offsets of `mt.score.pedal.sounding_offsets` when `pedal` is given,
  the key-up times otherwise) has a partial `k` in 1..6 within 100 cents of `h * f`.
- Result: the cents value (`1200 * log2(measured / (h * f))`) of the lowest partial that is clear and not blocked;
  `None` when there is none.

`tuning_summary(notes, cents) -> dict`: `offset_cents` = median of the measured values (0.0 with fewer than 20 measured
notes), `a4_hz`, `measured`, `notes`, spread (half of the notes within, 90 % within, relative to the offset), and per key
with at least 5 measured notes: median, IQR, count.

## 2. Score document, pipeline, CLI

- Score JSON: optional per-note `"cents"` (float, raw value relative to A = 440 equal temperament, -70..70) and optional
  top-level `"tuning"` (the summary without the per-key table). `validate_score` checks them; update `stage4_common.md`.
- `make_score(..., cents=None)`: a list aligned with the input notes; values follow `src`.
- CLI `--cents {off,measure}` (default `off`): reads the input wav, measures on the backend's notes (with its pedal
  spans when present), stores the values, writes `tuning.json` and `tuning.md` (summary and per-key table) next to the
  other outputs, and prints the offset, the A4 frequency and the measured share.

## 3. Outputs that use the cents (both off by default; both need `--cents measure`)

Deviation of a note = its cents minus the document's `offset_cents`.

- `--microtones {off,quarter}`: a note whose deviation is at least 25 cents in absolute value is written a quarter tone
  above / below its detected pitch in the MusicXML (`alter` +-0.5 with the quarter-tone accidental; music21 pitches
  support this). Notes without a measured value are written as today. `check_musicxml` and `from_musicxml` must accept
  such notes (pitch comparison by detected semitone plus the quarter-tone alteration).
- `--midi-cents {off,bend}`: a note whose deviation is at least 10 cents in absolute value is played with a pitch bend
  equal to its deviation (bend range +-2 semitones). Notes with different bends cannot share a channel, so such notes go
  to extra piano channels: a pool of up to 12 channels (never channel 10), a channel being busy from the note's start
  until 0.05 s after its end; when none is free the note is written without bend on its normal channel and counted. The
  bend event precedes the note-on and the channel's bend is reset to 0 after the note. Notes below the threshold stay
  where they are today. Works with both tempo modes and with the pedal (controller 64 is copied to every channel in use).

## 4. Tests (`tests/test_score_cents.py`; audio is synthesised inside the tests with numpy, a few seconds each)

- Clean decaying harmonic tones, singles and chords, offsets in -50..+50 cents: every note measured, error below 1 cent.
- A semitone neighbour sounding at the same time: the blocked partials are skipped; a note whose three partials are all
  blocked gives `None`.
- A note shorter than 0.16 s gives `None`; the window never crosses the next same-pitch onset.
- Silence and pure noise at a note's pitch give `None`.
- `tuning_summary` on a set shifted by a known amount (+12 cents) returns that offset.
- `--microtones quarter`: a synthetic line with quarter tones comes out with `alter` +-0.5 on exactly those notes;
  `check_musicxml(..., musescore=True)` is clean; the file round-trips through `from_musicxml`.
- `--midi-cents bend`: bend values and channel allocation on a hand-made example (two simultaneous notes with different
  bends, a third when the pool is exhausted with a pool of 2); `mido` reads back the expected pitch-bend values.
- Options off: every existing output byte-identical.

## 5. Measurements (`scripts/eval_cents.py`, results in `results/cents_synth.md` and `results/cents_dev.md` + JSON)

- Synthetic, known truth, measured on the true notes: (a) clean; (b) white noise at 20 dB and at 10 dB signal-to-noise;
  (c) stiff-string partials (`h * f * sqrt(1 + B h^2)` with B = 0.0005); (d) reverberant tails (each tone decays over
  2 s so that it overlaps the following events). Per condition: share measured, error percentiles (50 / 90 / max),
  share within 5 cents, quarter-tone classification rate. These are reported, not tuned against.
- Real recordings, no truth: the ten recordings of `data/asap_dev` (wav + `gt.json` notes and pedal). Per piece: notes,
  share measured, offset, A4, repeatability (median over keys of the IQR), key-to-key spread, notes more than 25 cents
  from their key's median. State that this shows repeatability, not accuracy.
- The operator's recording: `.venv/bin/python -m mt.cli transcribe _staging/yt/vajo0DgyZWU.wav --backend transkun --beats
  beat_this_dbn --downbeats-from beat_this --beat-fix regrid --pulse-group 3 --midi-tempo performed --cents measure
  --microtones quarter --midi-cents bend -o _staging/yt/out_cents`. Report the printed tuning line, the share measured,
  how many notes got a quarter-tone accidental and how many a bend (the operator measured: offset -1.1 cents, 906 of
  1,729 with a slightly different blocking rule, no note beyond 25 cents). Statistics only.

## Final report

The pytest summary line; test groups pass / fail (no silent loosening; `xfail` with the measured value and reason if a
specified expectation cannot be met); the synthetic table; the development table; the recording's numbers; commit hash;
every deviation; anything failed or unverified.

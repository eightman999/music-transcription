# Stage 4b: ASAP evaluation subset (beats, downbeats, meter, key, hands, score positions)

Read `.rdsh/tasks/stage4_common.md` first: its rules are part of this brief (you do not need the score JSON here).
Then read `mt/gt.py`, `scripts/fetch_smd_subset.py` (same style of script) and `scripts/fetch_maestro_subset.py`.

## You own (may edit / create)

Only `scripts/fetch_asap_subset.py`, `tests/test_asap.py`, the directory `_staging/asap5/`, and `pyproject.toml` if a dependency
is missing. **Do not run any git command that writes.** Two other agents work at the same time on `mt/score/`, `mt/cli.py`
and `beat_backends/`: do not touch those.

## Source data

- ASAP dataset, `https://github.com/fosfrancesco/asap-dataset` (CC BY-NC-SA 4.0), raw files under
  `https://raw.githubusercontent.com/fosfrancesco/asap-dataset/master/<path>`.
- The operator has put into the read-only cache `data/_downloads/asap/`: `metadata.csv`, `asap_annotations.json` (45 MB),
  `maestro-v3.0.0.csv`, and for the five selected performances the files named in the metadata columns `xml_score`,
  `midi_score`, `midi_performance`, `performance_annotations`, `midi_score_annotations` (same relative paths as in the repo).
- Audio is not in ASAP. It comes from the MAESTRO v3 zip through `remotezip` exactly as in `scripts/fetch_maestro_subset.py`
  (member name `maestro-v3.0.0/<audio_filename>`), about 30-60 MB per piece.

CLI: `fetch_asap_subset.py --out <dir> [--cache data/_downloads/asap] [--n 5]`. A file found in the cache is used; a missing
small file is downloaded from the raw URL into `<out>/_cache/` (not into `--cache`); wavs are extracted into `--out` and
skipped when already there with the right size. Exit non-zero on any failure, no `try/except` that hides errors.

## Selection rule (coded, deterministic)

Rows of `metadata.csv` sorted by `midi_performance`. A row qualifies when all hold:

- `maestro_midi_performance` without the `{maestro}/` prefix equals a `midi_filename` of `maestro-v3.0.0.csv` whose
  `split == "test"` (assert this in code for every selected row);
- `start` and `end` are both empty (the performance is the whole MAESTRO recording);
- in `asap_annotations.json[midi_performance]`: `score_and_performance_aligned` is true, `perf_time_signatures` has exactly
  one entry and `perf_key_signatures` has exactly one entry;
- MAESTRO `duration` between 90 and 420 seconds;
- its `composer` has not been picked yet. Stop at `--n`.

The operator has checked that this yields, in this order: `Beethoven/Piano_Sonatas/10-1/Hou02M.mid`,
`Chopin/Etudes_op_10/12/Bult-ItoS04M.mid`, `Liszt/Transcendental_Etudes/10/CaoJ03M.mid`,
`Rachmaninoff/Preludes_op_23/6/Nikiforov14M.mid`, `Schubert/Piano_Sonatas/664-1/BuiJL06M.mid`.
If you get anything else, stop and report.

## Output per piece (`slug` = `midi_performance` without `.mid`, `/` replaced by `__`)

- `<slug>.wav` (MAESTRO audio, unchanged), `<slug>.mid` (the ASAP `midi_performance`), `<slug>.score.musicxml` and
  `<slug>.score.mid` (ASAP `xml_score` / `midi_score`).
- `<slug>.gt.json`: `mt.gt.midi_to_gt` of the performance MIDI (schema fields `backend: "ground_truth"`, `audio`, `notes`,
  `pedal`), and every note gets two extra fields described below: `hand` and `score_beat`.
- `<slug>.ann.json`:
  `{"beats": performance_beats, "downbeats": performance_downbeats, "time_signature": [num, den] parsed from the single
  "2/4"-style string, "beats_per_bar": the second element of that entry, "key_fifths": the **second** element of the single
  perf_key_signatures entry (the first is a pretty_midi key number, not what we want)}`.

### `hand` and `score_beat` (derived reference)

ASAP has no note-level alignment, but its score MIDI and the performance share the beat annotations
(`midi_score_beats[i]` in score-MIDI time corresponds to `performance_beats[i]`; both lists have the same length, assert it).

1. Read the score MIDI with pretty_midi: it has two tracks; the track with the higher mean pitch is the upper staff (`hand` 1),
   the other the lower staff (`hand` 2). If it does not have exactly two tracks, stop that piece with an error.
2. For each score note with onset `s` (score-MIDI seconds) inside `[midi_score_beats[0], midi_score_beats[-1]]`:
   warped onset `w = numpy.interp(s, midi_score_beats, performance_beats)` and beat position
   `b = numpy.interp(s, midi_score_beats, arange(len(beats)))` (a float: integer part = index of the annotated beat,
   fraction = position inside the beat).
3. Match warped score notes (as reference) to performance notes (as estimate) with
   `mir_eval.transcription.match_notes(..., onset_tolerance=0.1, offset_ratio=None)` (pitch must be equal).
4. A matched performance note gets `"hand": 1 or 2` and `"score_beat": b` rounded to 4 decimals; an unmatched one gets
   `"hand": null, "score_beat": null`.

For orientation: on `Beethoven/Piano_Sonatas/10-1/Hou02M` the operator measured 2536 matched of 2609 performance notes with
this procedure. Your number must be within a few notes of that; report it.

### `manifest.json`

Source URLs, licence, selection rule, and per piece: slug, composer, title, MAESTRO audio / midi filenames, split, duration,
number of notes, matched notes, number of beats and downbeats, time signature, key_fifths, sha256 of the wav,
`wav_duration` (soundfile) and MIDI end time.

## Tests (`tests/test_asap.py`, no network)

- The selection rule as a pure function on hand-made rows (each condition excluded once; composer uniqueness; order; stop at n).
- The warp-and-match step on a tiny hand-made example: a two-track "score" (4 notes per track at 0.5 s steps, score beats every
  0.5 s) and a "performance" that plays it 1.3 times slower with +-20 ms jitter, one extra wrong note and one missing note:
  all played score notes get the right `hand` and a `score_beat` within 0.05 of the truth, the extra note gets `null`.
- A test that is skipped when `data/_downloads/asap/asap_annotations.json` is absent: the real metadata gives exactly the five
  performances listed above.

## Run and report

1. `.venv/bin/python -m pytest -q tests/test_asap.py`
2. `.venv/bin/python scripts/fetch_asap_subset.py --out _staging/asap5` (downloads five wavs, a few minutes)
3. Print `_staging/asap5/manifest.json` and `ls -la _staging/asap5`.

Final report: the pytest summary line, per piece the matched / total note counts and the wav duration vs MIDI end time copied
from the manifest, anything that failed, every deviation from this brief.

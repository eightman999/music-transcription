# Stage 5b: candidates for making the beat tracker's output metrically consistent

Read `.rdsh/tasks/stage4_common.md` first (its rules apply), then `mt/score/beats.py`, `meter.py`, `pipeline.py`,
`beat_backends/beat_this/run.py`, `beat_backends/beat_this/NOTES.md`.

## What the measurements say (operator's diagnosis on `data/asap5`, held-out checkpoints, no DBN)

The tracker is locally right but not consistent over time. Comparing each tracker inter-beat interval (IBI) with the annotated
IBI at the same time:

| piece | beat F1 | P / R | IBI ratio about 1 | about 2 (beat missing) | about 0.5 (extra beat) | below 0.4 (near-duplicate) |
|---|---|---|---|---|---|---|
| Beethoven | 0.791 | 0.80 / 0.78 | 332 | 15 | 15 | 7 |
| Chopin | 0.679 | 0.77 / 0.68 | 142 | 37 | 17 | 64 |
| Liszt | 0.729 | 0.65 / 0.87 | 210 | 8 | 152 | 86 |
| Rachmaninoff | 0.674 | 0.66 / 0.72 | 95 | 7 | 16 | 37 |
| Schubert | 0.809 | 0.98 / 0.69 | 223 | 130 | 1 | 1 |

So: Schubert is tracked at half tempo for long stretches, Liszt at double tempo for long stretches, and three pieces have many
beats that are almost on top of each other. Continuity scores are low everywhere (CMLt 0.38-0.71). When a tracker downbeat
falls on an annotated beat it is usually the right beat of the bar (e.g. 123 of 135 for Beethoven), with half-bar confusions in
4/4 (Schubert 36 of 166, Rachmaninoff 28 of 77).

These numbers are from the test set and are given to explain the problem only. **Do not tune anything on `data/asap5`.**
Another agent is building a development set `data/asap_dev` right now; it is not available to you yet. Your job is to implement
the candidates below exactly as specified, with synthetic tests. A later stage measures them on the development set and
chooses.

## You own (may edit / create)

`mt/score/beat_fix.py` (new), `mt/score/pipeline.py`, `mt/cli.py`, `tests/test_score_beat_fix.py` (new),
`tests/test_score_pipeline.py`, `beat_backends/beat_this/run.py`, `beat_backends/beat_this/setup.sh`,
`beat_backends/beat_this_dbn/` (new, only if needed for candidate C). You may commit (explicit paths only).
Do not touch `scripts/`, `mt/score/metrics.py`, `beat_backends/beat_this/asap_folds.json`, `beat_backends/beat_this/NOTES.md`,
`data/` (the other agent's), nor `write.py`, `check.py`, `model.py`, `quantize.py`.

## Candidate A: `beat_fix.dedupe(beats, downbeats) -> (beats, downbeats)`

Local period `L(t)`: for a time `t`, the weighted median of the IBIs whose midpoint lies within 15 s of `t`, each IBI weighted
by its own length (so the period that covers the most time wins, not the most frequent interval).
Walk through the beats in time order; drop a beat when its distance to the previously kept beat is below `0.4 * L(t)`.
Exception: when the beat to be dropped is a downbeat and the previously kept one is not, drop the previous one instead.
Downbeats that lose their beat are removed from the downbeat list.

## Candidate B: `beat_fix.unify_level(beats, downbeats, onsets=None) -> (beats, downbeats)`

Makes the metrical level locally consistent. Start from `dedupe`. Then repeat up to 3 passes, recomputing `L(t)` each pass,
classifying every IBI by `r = IBI / L(midpoint)`:

- `1.7 <= r <= 2.4`: insert one beat at the midpoint; `2.6 <= r <= 3.4`: insert two at the thirds. When `onsets` (note onset
  times) is given, an inserted beat moves to the nearest onset if one lies within `0.15 * IBI` of the computed position.
- A run of two or more consecutive IBIs with `0.4 <= r < 0.75` (double tempo): keep every other beat of the run. The kept phase
  is the one that contains more tracker downbeats; on a tie keep the phase of the beat that starts the run.
- Everything else (0.75 <= r < 1.7, expressive timing) is left untouched.

Stop early when a pass changes nothing. Downbeats on removed beats are removed; inserted beats are never downbeats.

`L(t)` adapts within 15 s, so a stretch longer than about 30 s that is tracked at the wrong level throughout is not corrected
by this. Do not add a global rule for that; state it in the docstring. (It will be measured.)

## Candidate C: the tracker's own DBN post-processing

`beat_this` has an optional DBN post-processor (`dbn=True`) that needs `madmom`. Read the `beat_this` README for the
installation it recommends for madmom. Try to make `run.py <in.wav> <out.json> [checkpoint] --dbn` work:

- First in a copy of the environment, not in the working one: create `beat_backends/beat_this_dbn/.venv` (Python 3.11 or, if
  madmom needs it, 3.10) with the same pinned packages as `beat_backends/beat_this/requirements.lock` plus madmom, and a
  `beat_backends/beat_this_dbn/run.py` that is a thin wrapper importing the logic of `beat_backends/beat_this/run.py` with
  `dbn=True` (same checkpoints directory, same output format, `meta.dbn = true`). `beat_backends/*/.venv/` is git-ignored.
- At most two install approaches. If madmom cannot be installed, write the real error messages into
  `beat_backends/beat_this_dbn/NOTES.md`, report "not installable", and do not fake it.
- If it installs: run it and the plain backend on `data/sanity/scarlatti_k525.wav` with `final0` and report both beat counts,
  the number of downbeats, the distribution of beats between consecutive downbeats, and wall time. (That clip has no beat
  annotation: this is a smoke test only.)

## Pipeline hook

`make_score(..., beat_fix=None)` with `beat_fix` in `None | "dedupe" | "unify"`: applied to the tracker's beats and downbeats
before the meter step (with the input note onsets passed to `unify_level`). Recorded in `doc["source"]["method"]`.
CLI: `--beat-fix none|dedupe|unify` (default `none`: defaults do not change in this stage).

## Tests (synthetic, no dataset)

- `L(t)`: on a grid whose first half has period 0.5 s and second half 0.75 s, `L` is right in both halves; with one third of
  the beats doubled (period 0.25 s in short runs) `L` still equals the main period (this is what the length weighting is for).
- `dedupe`: near-duplicates 60 ms after 10 % of the beats of a 100 BPM grid are all removed and nothing else changes;
  a downbeat duplicate keeps the downbeat; a clean grid is unchanged; an accelerando from 80 to 140 BPM over 60 s is unchanged.
- `unify_level`: (a) a 100 BPM grid with a 12-second stretch at 50 BPM (every other beat missing) is restored to the full grid
  (F-measure 1.0 against the truth with `mir_eval.beat.f_measure`, 70 ms); (b) a stretch at 200 BPM is reduced to the 100 BPM
  grid and the surviving phase is the one carrying the downbeats; (c) inserted beats snap to onsets when onsets are given
  (truth grid with +-30 ms expressive deviations, onsets at the true beats); (d) rubato with IBIs varying smoothly between
  0.8 and 1.4 of the mean is left unchanged; (e) a piece that is at 50 BPM for its first 60 s and 100 BPM afterwards is left
  unchanged apart from the transition (documented limitation).
- Pipeline: `make_score` with each `beat_fix` value validates and passes `check_musicxml` on the synthetic end-to-end piece.

## Run and report

`.venv/bin/python -m pytest -q --ignore=tests/test_compose.py --ignore=tests/test_smd.py`, then commit.
Final report: the pytest summary line; for each test above whether it passes as specified (measured values where a threshold
is involved; no silent loosening: use `xfail` with the measured value if the specified algorithm cannot meet it); the outcome
of candidate C with real output or real error messages; the commit hash; every deviation; anything unverified.

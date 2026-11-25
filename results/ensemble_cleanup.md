# Clean-up of a multi-instrument detection: merging fragments of held notes (stage 12b)

Limits (read first):

- The clips are synthetic (four sine-sum timbres with slow loudness changes); nothing here measures real orchestral recordings.
- The detector finds few of the notes of these clips (71 of 556 true notes are detected at a true onset), so the detector part is a small sample (the number of close pairs is not measured here).
- The instrument restriction (`--instruments`) is a heuristic that has not been validated against a reference; this file does not measure it.

Constants (fixed, not tuned): window 4096, hop 256 (at 44.1 kHz), gap 0.3 s, a pair is merged when the level at the pitch falls by less than 6.0 dB.

## Rule without a detector (pairs taken from the truth; five clips: seeds 11, 22, 33 at 60 s and 44, 55 `fast`)

| kind of pair | pairs | merged | expected (operator) | dip p10 / p50 / p90 (dB) |
|---|---:|---:|---|---|
| artificial split of a held note (should merge) | 347 | 332 | 332 of 347 | -2.0 / 1.1 / 4.7 |
| true repeated note (should not merge) | 338 | 25 | 25 of 338 | 7.7 / 23.4 / 53.8 |
| true repeated note, shorter than 0.2 s (should not merge) | 57 | 5 | 5 of 57 | 6.1 / 15.3 / 61.2 |

## With the detector (`yourmt3`, seeds 11, 22, 33, 60 s)

A detected note is at a true onset when a true note of the same pitch starts within 0.08 s (each true note used once, nearest first).

| clip | true notes | detected before | at true onset before | detected after | at true onset after | merges |
|---|---:|---:|---:|---:|---:|---:|
| seed 11 | 180 | 25 | 18 | 22 | 18 | 3 |
| seed 22 | 179 | 61 | 28 | 51 | 28 | 10 |
| seed 33 | 197 | 44 | 25 | 39 | 25 | 5 |
| **total** | 556 | 130 | 71 | 112 | 71 | 18 |

Expected (operator): before 130 detected / 71 at a true onset, after 112 / 71.
Precision (at a true onset / detected): 0.546 before, 0.634 after.

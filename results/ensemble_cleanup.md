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

## Second detector added (stage 12c): `basic_pitch` notes the YourMT3+ detection lacks (`add_notes`), seeds 11, 22, 33, 60 s

Cells: detected / at a true onset (same definition as above). No expected values were given for this three-clip subset.

| clip | true notes | YourMT3+ alone | Basic Pitch alone | Basic Pitch + merge | fused | fused + merge | added / already present |
|---|---:|---|---|---|---|---|---|
| seed 11 | 180 | 25 / 18 | 245 / 161 | 213 / 158 | 246 / 156 | 213 / 153 | 221 / 24 |
| seed 22 | 179 | 61 / 28 | 242 / 154 | 217 / 152 | 256 / 138 | 223 / 136 | 195 / 47 |
| seed 33 | 197 | 44 / 25 | 226 / 161 | 197 / 158 | 233 / 154 | 199 / 151 | 189 / 37 |
| **total** | 556 | 130 / 71 | 713 / 476 | 627 / 468 | 735 / 448 | 635 / 440 | |

Precision and recall at a true onset (total): yourmt3 0.546 / 0.128; basic_pitch 0.668 / 0.856; basic_pitch+merge 0.746 / 0.842; fused 0.610 / 0.806; fused+merge 0.693 / 0.791.

### Operator's measurement before the implementation (six synthetic clips, 1,340 notes; F1, quoted from the brief, not re-measured here)

| | YourMT3+ alone | Basic Pitch alone | Basic Pitch + merge | fused | fused + merge |
|---|---:|---:|---:|---:|---:|
| F1 | 0.225 | 0.782 | 0.810 | 0.725 | 0.754 |

A further rule (merge two pieces when one Basic Pitch note covers both) lowered the correct notes from 1,060 to 931 in the operator's measurement and was rejected; it is not implemented. A hand-written spectral-peak detector had F1 0.483 (precision 0.414) on eight synthetic clips (1,653 notes) against Basic Pitch 0.755 and was rejected.

YourMT3+ is poor on synthetic timbres, so these clips cannot decide whether fusing helps on real orchestral audio; for real audio there is no reference.

Since stage 12d the default merge gap in `mt/ensemble.py` is 0.05 s, not the 0.3 s used for every measurement in this file (kept as measured; `scripts/eval_ensemble_cleanup.py` sets 0.3 explicitly): on real orchestral recordings the 0.3 s gap merged real repeated notes (see `results/phenicx_dev.md`).

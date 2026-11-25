# Dynamics measured on the audio: synthetic clips

## choice of the variant (operator's measurement, before the implementation)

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

Rule (fixed before the second round): the variant with the highest mean of the two columns, "fundamental, shared, peak, 4096" (0.789). Operator's error on the synthetic clips after removing the median offset: 1.17 dB on average, 90 % of the notes within 2.11 dB.

## the implementation (`mt.score.dynamics`, constants fixed)

Clips `scripts/make_dynamics_clip.py <dir> <seed> 60` (4 voices, 24 dB range), seeds 101 and 202; the true notes are given to the measurement (no detection errors).

| clip | notes | Spearman (level, true rms_db) | error mean (dB) | error p90 (dB) | velocity error mean (dB) | velocity error p90 (dB) |
|---|---:|---:|---:|---:|---:|---:|
| seed 101 | 276 | 0.957 | 1.14 | 2.11 | 1.14 | 2.10 |
| seed 202 | 285 | 0.957 | 1.20 | 2.10 | 1.20 | 2.08 |
| **mean** | | **0.957** | **1.17** | **2.11** | **1.17** | **2.09** |

Error = |measured - true - median offset| in dB per note; the velocity columns use `40 log10(velocity / 127)` of the mapped velocities (clipped to 8..127, so the quiet end is compressed).
Operator's expected values: mean correlation 0.957, mean error 1.17 dB, 90th percentile 2.11 dB.

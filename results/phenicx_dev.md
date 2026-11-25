# PHENICX-Anechoic: beethoven + bruckner

Merge numbers in the "+ merge" rows: gap 0.3 s, dip 6.0 dB (mt/ensemble.py at the time of the run).

## beethoven: 191 s, 2763 reference events (414 below C3)

| configuration | detected | onset P | R | F1 (80 ms) | F1 at 150 ms | frame P | R | F1 | pieces per reference note | recall below C3 | family right |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| transkun | 1242 | 0.876 | 0.394 | 0.543 | 0.550 | 0.954 | 0.114 | 0.203 | 1.40 | 0.570 | - |
| basic_pitch | 2122 | 0.583 | 0.448 | 0.507 | 0.572 | 0.920 | 0.642 | 0.756 | 1.79 | 0.329 | - |
| basic_pitch + merge | 1495 | 0.621 | 0.336 | 0.436 | 0.499 | 0.919 | 0.644 | 0.757 | 1.38 | 0.239 | - |
| yourmt3 | 2216 | 0.691 | 0.554 | 0.615 | 0.627 | 0.884 | 0.378 | 0.530 | 1.87 | 0.415 | 0.886 |
| yourmt3 restricted | 2206 | 0.694 | 0.554 | 0.617 | 0.629 | 0.884 | 0.377 | 0.529 | 1.86 | 0.415 | 0.892 |
| yourmt3 restricted + merge | 1700 | 0.743 | 0.457 | 0.566 | 0.576 | 0.883 | 0.397 | 0.547 | 1.53 | 0.336 | 0.880 |
| fused | 2948 | 0.620 | 0.662 | 0.640 | 0.667 | 0.865 | 0.604 | 0.711 | 1.88 | 0.536 | 0.856 |
| fused + merge | 2270 | 0.665 | 0.547 | 0.600 | 0.627 | 0.865 | 0.627 | 0.727 | 1.53 | 0.425 | 0.839 |

## bruckner: 87 s, 1763 reference events (166 below C3)

| configuration | detected | onset P | R | F1 (80 ms) | F1 at 150 ms | frame P | R | F1 | pieces per reference note | recall below C3 | family right |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| transkun | 475 | 0.754 | 0.203 | 0.320 | 0.332 | 0.960 | 0.061 | 0.114 | 1.48 | 0.343 | - |
| basic_pitch | 1481 | 0.640 | 0.538 | 0.584 | 0.675 | 0.954 | 0.511 | 0.665 | 1.70 | 0.410 | - |
| basic_pitch + merge | 1172 | 0.725 | 0.482 | 0.579 | 0.666 | 0.950 | 0.514 | 0.667 | 1.32 | 0.392 | - |
| yourmt3 | 1854 | 0.580 | 0.610 | 0.595 | 0.606 | 0.852 | 0.388 | 0.534 | 2.02 | 0.548 | 0.843 |
| yourmt3 restricted | 1811 | 0.590 | 0.606 | 0.598 | 0.609 | 0.857 | 0.370 | 0.516 | 1.95 | 0.542 | 0.856 |
| yourmt3 restricted + merge | 1494 | 0.666 | 0.564 | 0.611 | 0.626 | 0.857 | 0.382 | 0.529 | 1.59 | 0.512 | 0.867 |
| fused | 2221 | 0.572 | 0.720 | 0.638 | 0.661 | 0.866 | 0.503 | 0.636 | 1.98 | 0.663 | 0.832 |
| fused + merge | 1810 | 0.644 | 0.661 | 0.652 | 0.680 | 0.864 | 0.520 | 0.650 | 1.59 | 0.620 | 0.845 |

## Mean over beethoven and bruckner

| configuration | onset F1 | P | R | F1 at 150 ms | frame F1 | pieces | recall below C3 | family right |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| transkun | 0.432 | 0.815 | 0.298 | 0.441 | 0.159 | 1.44 | 0.457 | - |
| basic_pitch | 0.546 | 0.612 | 0.493 | 0.623 | 0.711 | 1.75 | 0.369 | - |
| basic_pitch + merge | 0.508 | 0.673 | 0.409 | 0.583 | 0.712 | 1.35 | 0.315 | - |
| yourmt3 | 0.605 | 0.636 | 0.582 | 0.617 | 0.532 | 1.94 | 0.482 | 0.864 |
| yourmt3 restricted | 0.607 | 0.642 | 0.580 | 0.619 | 0.523 | 1.91 | 0.479 | 0.874 |
| yourmt3 restricted + merge | 0.588 | 0.704 | 0.511 | 0.601 | 0.538 | 1.56 | 0.424 | 0.874 |
| fused | 0.639 | 0.596 | 0.691 | 0.664 | 0.674 | 1.93 | 0.599 | 0.844 |
| fused + merge | 0.626 | 0.654 | 0.604 | 0.653 | 0.688 | 1.56 | 0.523 | 0.842 |

## Pairs of consecutive fused notes of one instrument and pitch with a gap of at most 0.3 s

2764 pairs; the second note has a reference onset (80 ms, same pitch) in 1778 (64 %). Negative gap = overlap.

| gap (s) | pairs | share with a reference onset at the second note |
|---|---:|---:|
| -9.00 .. +0.00 | 1109 | 0.54 |
| +0.00 .. +0.05 | 284 | 0.45 |
| +0.05 .. +0.10 | 493 | 0.80 |
| +0.10 .. +0.30 | 878 | 0.74 |

## Merge grid on the fused notes

The grid sets mt.ensemble.MERGE_GAP / MERGE_DIP_DB temporarily (module constants) and restores them afterwards.

| gap (s) | dip (dB) | onset F1 | per piece | frame F1 | pieces |
|---|---|---:|---|---:|---:|
| no merge | | 0.639 | 0.640 / 0.638 | 0.674 | 1.93 |
| 0.05 | 1.5 | 0.643 | 0.647 / 0.640 | 0.674 | 1.87 |
| 0.05 | 3.0 | 0.648 | 0.650 / 0.647 | 0.674 | 1.80 |
| 0.05 | 4.5 | 0.654 | 0.653 / 0.655 | 0.675 | 1.73 |
| 0.05 | 6.0 | 0.655 | 0.652 / 0.658 | 0.675 | 1.66 |
| 0.10 | 1.5 | 0.643 | 0.647 / 0.640 | 0.674 | 1.86 |
| 0.10 | 3.0 | 0.647 | 0.646 / 0.647 | 0.676 | 1.78 |
| 0.10 | 4.5 | 0.647 | 0.640 / 0.654 | 0.678 | 1.69 |
| 0.10 | 6.0 | 0.642 | 0.626 / 0.657 | 0.680 | 1.61 |
| 0.30 | 1.5 | 0.642 | 0.646 / 0.638 | 0.675 | 1.86 |
| 0.30 | 3.0 | 0.642 | 0.640 / 0.644 | 0.680 | 1.75 |
| 0.30 | 4.5 | 0.637 | 0.623 / 0.651 | 0.684 | 1.65 |
| 0.30 | 6.0 | 0.626 | 0.600 / 0.652 | 0.688 | 1.56 |

## Rules (written before the measurement) and the choice

1. The multi-instrument configuration is the better of "YourMT3+ restricted + merge" and "fused + merge" by the mean onset F1 of the two development pieces (difference below 0.01: by frame F1).
2. The merge stays the default only if it does not lower the development mean onset F1 by more than 0.01 and lowers the pieces per reference note.

- Rule 1 (with the numbers in force, gap 0.3 s / dip 6.0 dB): onset F1 yourmt3 restricted + merge 0.588, fused + merge 0.626 -> **fused + merge**.
- Rule 2 with the stage 12b numbers (gap 0.30 dip 6.0): onset F1 changes by -0.013 (0.639 -> 0.626), pieces 1.93 -> 1.56: **fails**.
- Choice (highest development mean onset F1 in the grid): **gap 0.05 dip 6.0** (onset F1 0.655, +0.016 against no merge; pieces 1.93 -> 1.66); rule 2: passes.

## Notes

- The recordings are anechoic, separately recorded tracks mixed by plain summation (mono, peak 0.9; no hall, no reverberation), four excerpts: these numbers are not concert recordings.
- The reference has one note per instrument section (e.g. one "violin" line), not one per player; reference notes of one pitch with onsets within 0.05 s are one event.
- Whether the two detectors (YourMT3+, Basic Pitch) saw this dataset in training was not checked.
- Dataset PHENICX-Anechoic (Zenodo 840025), CC BY-NC-SA 3.0, non-commercial; this file contains statistics only.

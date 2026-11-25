# PHENICX-Anechoic: mahler + mozart

Merge numbers in the "+ merge" rows: gap 0.05 s, dip 6.0 dB (mt/ensemble.py at the time of the run).

## mahler: 132 s, 1899 reference events (150 below C3)

| configuration | detected | onset P | R | F1 (80 ms) | F1 at 150 ms | frame P | R | F1 | pieces per reference note | recall below C3 | family right |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| transkun | 337 | 0.890 | 0.158 | 0.268 | 0.275 | 0.872 | 0.100 | 0.180 | 1.12 | 0.373 | - |
| basic_pitch | 1168 | 0.635 | 0.391 | 0.484 | 0.550 | 0.937 | 0.547 | 0.691 | 1.47 | 0.253 | - |
| basic_pitch + merge | 969 | 0.712 | 0.363 | 0.481 | 0.543 | 0.937 | 0.547 | 0.691 | 1.22 | 0.253 | - |
| yourmt3 | 1495 | 0.728 | 0.573 | 0.642 | 0.654 | 0.872 | 0.360 | 0.510 | 1.56 | 0.187 | 0.793 |
| yourmt3 restricted | 1489 | 0.730 | 0.572 | 0.642 | 0.655 | 0.872 | 0.360 | 0.509 | 1.55 | 0.187 | 0.801 |
| yourmt3 restricted + merge | 1369 | 0.768 | 0.554 | 0.644 | 0.660 | 0.872 | 0.360 | 0.510 | 1.42 | 0.180 | 0.807 |
| fused | 1846 | 0.672 | 0.654 | 0.663 | 0.685 | 0.873 | 0.553 | 0.677 | 1.60 | 0.373 | 0.766 |
| fused + merge | 1670 | 0.717 | 0.631 | 0.671 | 0.697 | 0.873 | 0.554 | 0.678 | 1.43 | 0.367 | 0.768 |

## mozart: 227 s, 2516 reference events (351 below C3)

| configuration | detected | onset P | R | F1 (80 ms) | F1 at 150 ms | frame P | R | F1 | pieces per reference note | recall below C3 | family right |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| transkun | 630 | 0.881 | 0.221 | 0.353 | 0.364 | 0.908 | 0.132 | 0.231 | 1.07 | 0.670 | - |
| basic_pitch | 2645 | 0.636 | 0.669 | 0.652 | 0.734 | 0.882 | 0.694 | 0.777 | 1.40 | 0.672 | - |
| basic_pitch + merge | 2122 | 0.730 | 0.616 | 0.668 | 0.753 | 0.882 | 0.695 | 0.777 | 1.14 | 0.621 | - |
| yourmt3 | 2181 | 0.770 | 0.668 | 0.715 | 0.749 | 0.856 | 0.519 | 0.646 | 1.36 | 0.587 | 0.933 |
| yourmt3 restricted | 2175 | 0.772 | 0.668 | 0.716 | 0.750 | 0.857 | 0.519 | 0.646 | 1.36 | 0.587 | 0.936 |
| yourmt3 restricted + merge | 2003 | 0.811 | 0.646 | 0.719 | 0.751 | 0.856 | 0.519 | 0.646 | 1.28 | 0.578 | 0.942 |
| fused | 2905 | 0.689 | 0.796 | 0.739 | 0.788 | 0.838 | 0.699 | 0.762 | 1.39 | 0.772 | 0.909 |
| fused + merge | 2637 | 0.735 | 0.770 | 0.752 | 0.801 | 0.838 | 0.700 | 0.763 | 1.28 | 0.764 | 0.916 |

## Mean over mahler and mozart

| configuration | onset F1 | P | R | F1 at 150 ms | frame F1 | pieces | recall below C3 | family right |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| transkun | 0.311 | 0.886 | 0.189 | 0.319 | 0.205 | 1.10 | 0.521 | - |
| basic_pitch | 0.568 | 0.636 | 0.530 | 0.642 | 0.734 | 1.44 | 0.463 | - |
| basic_pitch + merge | 0.575 | 0.721 | 0.490 | 0.648 | 0.734 | 1.18 | 0.437 | - |
| yourmt3 | 0.679 | 0.749 | 0.621 | 0.702 | 0.578 | 1.46 | 0.387 | 0.863 |
| yourmt3 restricted | 0.679 | 0.751 | 0.620 | 0.702 | 0.578 | 1.45 | 0.387 | 0.869 |
| yourmt3 restricted + merge | 0.682 | 0.790 | 0.600 | 0.705 | 0.578 | 1.35 | 0.379 | 0.875 |
| fused | 0.701 | 0.681 | 0.725 | 0.737 | 0.720 | 1.49 | 0.573 | 0.837 |
| fused + merge | 0.712 | 0.726 | 0.700 | 0.749 | 0.720 | 1.36 | 0.565 | 0.842 |

## Chosen configuration

Fixed before the test pieces were evaluated, in commit `4f770eb`: fused + merge, gap 0.05 s, dip 6.0 dB (see results/phenicx_choice.json).

| configuration (mean of the pieces) | onset F1 | P | R | frame F1 | pieces | recall below C3 | family right |
|---|---:|---:|---:|---:|---:|---:|---:|
| fused + merge (chosen) | 0.712 | 0.726 | 0.700 | 0.720 | 1.36 | 0.565 | 0.842 |
| fused, no merge | 0.701 | 0.681 | 0.725 | 0.720 | 1.49 | 0.573 | 0.837 |
| yourmt3 restricted + merge | 0.682 | 0.790 | 0.600 | 0.578 | 1.35 | 0.379 | 0.875 |

Chosen minus fused without merge: onset F1 +0.011, pieces per reference note 1.49 -> 1.36. Chosen minus yourmt3 restricted + merge: onset F1 +0.030.

## Notes

- The recordings are anechoic, separately recorded tracks mixed by plain summation (mono, peak 0.9; no hall, no reverberation), four excerpts: these numbers are not concert recordings.
- The reference has one note per instrument section (e.g. one "violin" line), not one per player; reference notes of one pitch with onsets within 0.05 s are one event.
- Whether the two detectors (YourMT3+, Basic Pitch) saw this dataset in training was not checked.
- Dataset PHENICX-Anechoic (Zenodo 840025), CC BY-NC-SA 3.0, non-commercial; this file contains statistics only.

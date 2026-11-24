# Readability on asap_dev (tier: gt)

Pieces with time-signature denominator 4 only; means are macro means over those pieces. Out of scope: Beethoven__Piano_Sonatas__12-1__Kleisen05M, Liszt__Transcendental_Etudes__3__Huang14M.

## Per piece

| Piece | Method | triplet_precision | triplet_recall | triplet_f1 | notevalue_acc | notevalue_short | notevalue_long | notevalue_acc_long | voice_link_p | voice_link_r | voice_link_f1 | triplet est (ok/n) | triplet ref (found/n) | dur n (excl, dropped) | voice links est/ref/ok |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | oracle | 0.000 | - | - | 0.656 | 0.314 | 0.030 | 0.077 | 0.658 | 0.697 | 0.677 | 0/11 | 0/0 | 3183 (0, 0) | 4964/4690/3268 |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | ours_default | 0.000 | - | - | 0.647 | 0.314 | 0.039 | 0.050 | 0.654 | 0.711 | 0.681 | 0/11 | 0/0 | 3183 (0, 0) | 5102/4690/3336 |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | oracle | 0.615 | 0.667 | 0.640 | 0.714 | 0.253 | 0.032 | 0.319 | 0.719 | 0.809 | 0.762 | 8/13 | 8/12 | 2932 (15, 1) | 4665/4146/3355 |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | ours_default | 0.316 | 0.500 | 0.387 | 0.686 | 0.268 | 0.046 | 0.288 | 0.715 | 0.781 | 0.746 | 6/19 | 6/12 | 2932 (15, 0) | 4532/4146/3239 |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | oracle | 0.170 | 0.471 | 0.250 | 0.608 | 0.351 | 0.042 | 0.422 | 0.797 | 0.864 | 0.829 | 8/47 | 8/17 | 2000 (0, 0) | 2794/2578/2228 |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | ours_default | 0.000 | 0.000 | 0.000 | 0.034 | 0.953 | 0.011 | 0.001 | 0.606 | 0.773 | 0.679 | 0/99 | 0/17 | 2000 (0, 5) | 3288/2578/1992 |
| Chopin__Polonaises__53__Chon08M | oracle | 0.000 | - | - | 0.767 | 0.172 | 0.043 | 0.170 | 0.697 | 0.696 | 0.696 | 0/2 | 0/0 | 4666 (297, 86) | 9756/9765/6796 |
| Chopin__Polonaises__53__Chon08M | ours_default | 0.000 | - | - | 0.707 | 0.188 | 0.082 | 0.109 | 0.684 | 0.675 | 0.680 | 0/16 | 0/0 | 4666 (297, 107) | 9642/9765/6596 |
| Liszt__Concert_Etude_S145__1__Kleisen06M | oracle | 1.000 | 0.364 | 0.533 | 0.283 | 0.127 | 0.587 | 0.218 | 0.533 | 0.602 | 0.565 | 10/10 | 4/11 | 2832 (19, 9) | 4202/3721/2239 |
| Liszt__Concert_Etude_S145__1__Kleisen06M | ours_default | 0.167 | 0.000 | 0.000 | 0.215 | 0.198 | 0.568 | 0.227 | 0.473 | 0.591 | 0.525 | 1/6 | 0/11 | 2832 (19, 52) | 4650/3721/2199 |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | oracle | 0.568 | 0.438 | 0.494 | 0.702 | 0.277 | 0.020 | 0.209 | 0.789 | 0.753 | 0.771 | 21/37 | 21/48 | 4039 (0, 4) | 6122/6413/4832 |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | ours_default | 0.676 | 0.521 | 0.588 | 0.416 | 0.543 | 0.022 | 0.142 | 0.702 | 0.722 | 0.712 | 25/37 | 25/48 | 4039 (0, 79) | 6594/6413/4629 |
| Schumann__Toccata__DupreeF13M | oracle | 0.000 | - | - | 0.801 | 0.170 | 0.029 | 0.037 | 0.553 | 0.717 | 0.624 | 0/3 | 0/0 | 5778 (6, 0) | 9827/7572/5432 |
| Schumann__Toccata__DupreeF13M | ours_default | 0.000 | - | - | 0.777 | 0.173 | 0.049 | 0.069 | 0.536 | 0.694 | 0.605 | 0/20 | 0/0 | 5778 (6, 6) | 9806/7572/5255 |
| Schumann__Toccata_repeat__WangY07M | oracle | 0.000 | - | - | 0.814 | 0.151 | 0.035 | 0.056 | 0.517 | 0.698 | 0.594 | 0/7 | 0/0 | 2260 (0, 1) | 3351/2480/1731 |
| Schumann__Toccata_repeat__WangY07M | ours_default | 0.000 | - | - | 0.780 | 0.152 | 0.065 | 0.048 | 0.474 | 0.673 | 0.556 | 0/23 | 0/0 | 2260 (0, 6) | 3521/2480/1668 |

## Mean over pieces

| Method | pieces | triplet_precision | triplet_recall | triplet_f1 | notevalue_acc | notevalue_short | notevalue_long | notevalue_acc_long | voice_link_p | voice_link_r | voice_link_f1 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| oracle | 8 | 0.294 | 0.485 | 0.479 | 0.668 | 0.227 | 0.102 | 0.188 | 0.658 | 0.730 | 0.690 |
| ours_default | 8 | 0.145 | 0.255 | 0.244 | 0.533 | 0.348 | 0.110 | 0.117 | 0.605 | 0.703 | 0.648 |

## Pooled counts

| Method | triplet est ok/n | pooled P | triplet ref found/n | pooled R | dur n (excluded, dropped) | acc_long n | link est/ref/ok |
|---|---|---|---|---|---|---|---|
| oracle | 47/130 | 0.362 | 41/88 | 0.466 | 27690 (337, 101) | 4490 | 45681/41365/29881 |
| ours_default | 32/231 | 0.139 | 31/88 | 0.352 | 27690 (337, 255) | 4490 | 47135/41365/28914 |

## MusicXML statistics per 100 notes (pooled over in-scope pieces)

| Source | notes (total) | rests | rests_measure | tie_starts | tuplet_starts | measures | measures_multi_voice |
|---|---|---|---|---|---|---|---|
| reference | 35046 | 7.84 | 0.00 | 3.38 | 1.54 | 5.67 | 3.08 |
| oracle | 36744 | 8.46 | 0.39 | 2.96 | 0.51 | 5.67 | 0.00 |
| ours_default | 36550 | 7.16 | 0.44 | 3.06 | 0.92 | 5.47 | 0.00 |

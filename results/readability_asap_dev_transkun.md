# Readability on asap_dev (tier: transkun)

Pieces with time-signature denominator 4 only; means are macro means over those pieces. Out of scope: Beethoven__Piano_Sonatas__12-1__Kleisen05M, Liszt__Transcendental_Etudes__3__Huang14M.

## Per piece

| Piece | Method | triplet_precision | triplet_recall | triplet_f1 | notevalue_acc | notevalue_short | notevalue_long | notevalue_acc_long | voice_link_p | voice_link_r | voice_link_f1 | triplet est (ok/n) | triplet ref (found/n) | dur n (excl, dropped) | voice links est/ref/ok |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | oracle | 0.000 | - | - | 0.660 | 0.308 | 0.032 | 0.109 | 0.659 | 0.711 | 0.684 | 0/11 | 0/0 | 3117 (0, 0) | 4858/4503/3200 |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | ours_default | 0.000 | - | - | 0.649 | 0.309 | 0.042 | 0.066 | 0.654 | 0.728 | 0.689 | 0/11 | 0/0 | 3117 (0, 0) | 5014/4503/3277 |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | oracle | 0.571 | 0.667 | 0.615 | 0.708 | 0.259 | 0.033 | 0.297 | 0.719 | 0.811 | 0.762 | 8/14 | 8/12 | 2924 (15, 1) | 4653/4129/3347 |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | ours_default | 0.300 | 0.500 | 0.375 | 0.689 | 0.266 | 0.045 | 0.283 | 0.719 | 0.786 | 0.751 | 6/20 | 6/12 | 2924 (15, 0) | 4516/4129/3246 |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | oracle | 0.174 | 0.471 | 0.254 | 0.595 | 0.347 | 0.058 | 0.399 | 0.801 | 0.874 | 0.836 | 8/46 | 8/17 | 1989 (0, 0) | 2792/2557/2235 |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | ours_default | 0.000 | 0.000 | 0.000 | 0.035 | 0.944 | 0.018 | 0.005 | 0.609 | 0.782 | 0.685 | 0/102 | 0/17 | 1989 (0, 6) | 3282/2557/1999 |
| Chopin__Polonaises__53__Chon08M | oracle | 0.000 | - | - | 0.768 | 0.166 | 0.047 | 0.163 | 0.688 | 0.698 | 0.693 | 0/3 | 0/0 | 4491 (276, 85) | 9167/9036/6307 |
| Chopin__Polonaises__53__Chon08M | ours_default | 0.000 | - | - | 0.714 | 0.184 | 0.079 | 0.172 | 0.676 | 0.683 | 0.680 | 0/16 | 0/0 | 4491 (276, 103) | 9125/9036/6171 |
| Liszt__Concert_Etude_S145__1__Kleisen06M | oracle | 0.929 | 0.357 | 0.516 | 0.311 | 0.110 | 0.576 | 0.246 | 0.536 | 0.621 | 0.575 | 13/14 | 5/14 | 2752 (18, 8) | 4146/3578/2221 |
| Liszt__Concert_Etude_S145__1__Kleisen06M | ours_default | 0.300 | 0.071 | 0.115 | 0.225 | 0.191 | 0.568 | 0.202 | 0.485 | 0.627 | 0.547 | 3/10 | 1/14 | 2752 (18, 45) | 4620/3578/2243 |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | oracle | 0.545 | 0.375 | 0.444 | 0.693 | 0.274 | 0.032 | 0.227 | 0.785 | 0.766 | 0.776 | 18/33 | 18/48 | 3938 (0, 0) | 5883/6030/4621 |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | ours_default | 0.650 | 0.542 | 0.591 | 0.427 | 0.526 | 0.028 | 0.152 | 0.695 | 0.721 | 0.708 | 26/40 | 26/48 | 3938 (0, 71) | 6256/6030/4350 |
| Schumann__Toccata__DupreeF13M | oracle | 0.000 | - | - | 0.799 | 0.167 | 0.033 | 0.044 | 0.559 | 0.721 | 0.630 | 0/3 | 0/0 | 5604 (6, 0) | 9299/7210/5200 |
| Schumann__Toccata__DupreeF13M | ours_default | 0.000 | - | - | 0.776 | 0.168 | 0.056 | 0.053 | 0.549 | 0.711 | 0.619 | 0/20 | 0/0 | 5604 (6, 5) | 9340/7210/5123 |
| Schumann__Toccata_repeat__WangY07M | oracle | 0.000 | - | - | 0.808 | 0.154 | 0.038 | 0.057 | 0.522 | 0.679 | 0.590 | 0/9 | 0/0 | 2176 (0, 0) | 3049/2347/1593 |
| Schumann__Toccata_repeat__WangY07M | ours_default | 0.000 | - | - | 0.774 | 0.156 | 0.067 | 0.049 | 0.479 | 0.651 | 0.552 | 0/27 | 0/0 | 2176 (0, 5) | 3187/2347/1527 |

## Mean over pieces

| Method | pieces | triplet_precision | triplet_recall | triplet_f1 | notevalue_acc | notevalue_short | notevalue_long | notevalue_acc_long | voice_link_p | voice_link_r | voice_link_f1 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| oracle | 8 | 0.277 | 0.467 | 0.457 | 0.668 | 0.223 | 0.106 | 0.193 | 0.659 | 0.735 | 0.693 |
| ours_default | 8 | 0.156 | 0.278 | 0.270 | 0.536 | 0.343 | 0.113 | 0.123 | 0.608 | 0.711 | 0.654 |

## Pooled counts

| Method | triplet est ok/n | pooled P | triplet ref found/n | pooled R | dur n (excluded, dropped) | acc_long n | link est/ref/ok |
|---|---|---|---|---|---|---|---|
| oracle | 47/133 | 0.353 | 39/91 | 0.429 | 26991 (315, 94) | 4437 | 43847/39390/28724 |
| ours_default | 35/246 | 0.142 | 33/91 | 0.363 | 26991 (315, 235) | 4437 | 45340/39390/27936 |

## MusicXML statistics per 100 notes (pooled over in-scope pieces)

| Source | notes (total) | rests | rests_measure | tie_starts | tuplet_starts | measures | measures_multi_voice |
|---|---|---|---|---|---|---|---|
| reference | 35046 | 7.84 | 0.00 | 3.38 | 1.54 | 5.67 | 3.08 |
| oracle | 35169 | 8.93 | 0.41 | 3.25 | 0.53 | 5.92 | 0.00 |
| ours_default | 35015 | 7.59 | 0.48 | 3.25 | 1.00 | 5.71 | 0.00 |

# Score writing on asap_dev (tier: transkun)
Input notes: transkun detections with labels transferred by match_notes. Label coverage (labelled / input): Beethoven 97.2%, Beethoven 98.4%, Beethoven 98.6%, Beethoven 98.3%, Chopin 89.2%, Liszt 90.7%, Liszt 84.3%, Schubert 94.6%, Schumann 95.0%, Schumann 95.6%.
Mean rows are macro means over pieces. 'ours_audio_final0' is trained on the pieces that have a fold (optimistic reference, not for decisions). Time sig / key: method value, ✓ = equals annotation, key as fifths (difference to annotation).

## ベースライン

| Piece | Method | beat F1 | downbeat F1 | time sig | key | hand acc (n, coverage) | sub-beat acc | bar-pos acc (n) | checks | MuseScore loads |
|---|---|---|---|---|---|---|---|---|---|---|
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | fixed | 0.267 | 0.067 | 4/4 ✗ | +0 (+4) ✗ | 0.891 (3012, 1.000) | 0.259 | 0.055 (2990) | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | fixed | 0.306 | 0.073 | 4/4 ✗ | +0 (-1) ✗ | 0.780 (3112, 0.995) | 0.241 | 0.050 (3114) | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | fixed | 0.282 | 0.084 | 4/4 ✗ | +0 (+3) ✗ | 0.806 (3191, 0.998) | 0.242 | 0.061 (3047) | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | fixed | 0.344 | 0.100 | 4/4 ✗ | +0 (+3) ✗ | 0.829 (2046, 1.000) | 0.233 | 0.052 (2022) | OK | yes |
| Chopin__Polonaises__53__Chon08M | fixed | 0.246 | 0.076 | 4/4 ✗ | +0 (+4) ✗ | 0.827 (5170, 0.995) | 0.246 | 0.060 (4712) | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | fixed | 0.305 | 0.059 | 4/4 ✓ | +0 (+5) ✗ | 0.794 (2822, 0.999) | 0.202 | 0.037 (2286) | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | fixed | 0.127 | 0.046 | 4/4 ✗ | +0 (+1) ✗ | 0.836 (1571, 1.000) | 0.098 | 0.040 (1566) | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | fixed | 0.303 | 0.105 | 4/4 ✗ | +0 (+4) ✗ | 0.895 (3921, 0.996) | 0.265 | 0.073 (3938) | OK | yes |
| Schumann__Toccata__DupreeF13M | fixed | 0.282 | 0.098 | 4/4 ✗ | +0 (+0) ✓ | 0.819 (5607, 0.998) | 0.257 | 0.057 (5609) | OK | yes |
| Schumann__Toccata_repeat__WangY07M | fixed | 0.277 | 0.097 | 4/4 ✗ | +0 (+0) ✓ | 0.817 (7463, 0.999) | 0.256 | 0.077 (7459) | OK | yes |
| **mean** | **fixed** | 0.274 | 0.081 | 1/10 | 2/10 | 0.829 (37915, 0.998) | 0.230 | 0.056 (36743) | 0 problems / 0 pieces | 10/10 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | musescore | 0.543 | 0.229 | 3/4 ✗ | -4 (+0) ✓ | 0.677 (3012, 1.000) | 0.340 | 0.137 (2990) | OK (parses, bar-sum 0) | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | musescore | 0.532 | 0.162 | 4/4 ✗ | +2 (+1) ✗ | 0.779 (3127, 1.000) | 0.461 | 0.122 (3114) | OK (parses, bar-sum 0) | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | musescore | 0.799 | 0.333 | 3/4 ✓ | -3 (+0) ✓ | 0.850 (3197, 1.000) | 0.755 | 0.271 (3047) | OK (parses, bar-sum 0) | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | musescore | 0.543 | 0.217 | 4/4 ✗ | -3 (+0) ✓ | 0.828 (2046, 1.000) | 0.389 | 0.100 (2022) | OK (parses, bar-sum 0) | yes |
| Chopin__Polonaises__53__Chon08M | musescore | 0.477 | 0.163 | 4/4 ✗ | -4 (+0) ✓ | 0.850 (5198, 1.000) | 0.445 | 0.116 (4712) | OK (parses, bar-sum 0) | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | musescore | 0.392 | 0.103 | 3/4 ✗ | +3 (+8) ✗ | 0.761 (2824, 1.000) | 0.255 | 0.059 (2286) | OK (parses, bar-sum 0) | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | musescore | 0.399 | 0.150 | 3/4 ✗ | -1 (+0) ✓ | 0.691 (1571, 1.000) | 0.335 | 0.131 (1566) | OK (parses, bar-sum 0) | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | musescore | 0.681 | 0.248 | 3/4 ✓ | +5 (+9) ✗ | 0.862 (3938, 1.000) | 0.547 | 0.163 (3938) | OK (parses, bar-sum 0) | yes |
| Schumann__Toccata__DupreeF13M | musescore | 0.315 | 0.074 | 4/4 ✗ | +0 (+0) ✓ | 0.864 (5619, 1.000) | 0.261 | 0.043 (5609) | OK (parses, bar-sum 0) | yes |
| Schumann__Toccata_repeat__WangY07M | musescore | 0.478 | 0.191 | 3/4 ✗ | +0 (+0) ✓ | 0.863 (7472, 1.000) | 0.435 | 0.144 (7459) | OK (parses, bar-sum 0) | yes |
| **mean** | **musescore** | 0.516 | 0.187 | 2/10 | 7/10 | 0.803 (38004, 1.000) | 0.422 | 0.129 (36743) | bar-sum problems 0 | 10/10 |

## 提案手法

| Piece | Method | beat F1 | downbeat F1 | time sig | key | hand acc (n, coverage) | sub-beat acc | bar-pos acc (n) | checks | MuseScore loads |
|---|---|---|---|---|---|---|---|---|---|---|
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | ours_midi | 0.305 | 0.076 | 3/4 ✗ | -4 (+0) ✓ | 0.912 (3010, 0.999) | 0.273 | 0.080 (2990) | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | ours_midi | 0.412 | 0.155 | 4/4 ✗ | +2 (+1) ✗ | 0.789 (3125, 0.999) | 0.346 | 0.098 (3114) | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | ours_midi | 0.488 | 0.140 | 4/4 ✗ | -3 (+0) ✓ | 0.872 (3196, 1.000) | 0.454 | 0.123 (3047) | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | ours_midi | 0.401 | 0.114 | 4/4 ✗ | -3 (+0) ✓ | 0.904 (2046, 1.000) | 0.305 | 0.077 (2022) | OK | yes |
| Chopin__Polonaises__53__Chon08M | ours_midi | 0.233 | 0.079 | 3/4 ✓ | -4 (+0) ✓ | 0.885 (5054, 0.972) | 0.230 | 0.060 (4712) | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | ours_midi | 0.273 | 0.118 | 4/4 ✓ | -5 (+0) ✓ | 0.913 (2819, 0.998) | 0.236 | 0.094 (2286) | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | ours_midi | 0.200 | 0.084 | 4/4 ✗ | -1 (+0) ✓ | 0.882 (1571, 1.000) | 0.165 | 0.044 (1566) | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | ours_midi | 0.404 | 0.108 | 4/4 ✗ | -4 (+0) ✓ | 0.907 (3933, 0.999) | 0.350 | 0.083 (3938) | OK | yes |
| Schumann__Toccata__DupreeF13M | ours_midi | 0.225 | 0.088 | 4/4 ✗ | +0 (+0) ✓ | 0.895 (5616, 0.999) | 0.183 | 0.051 (5609) | OK | yes |
| Schumann__Toccata_repeat__WangY07M | ours_midi | 0.307 | 0.119 | 4/4 ✗ | +1 (+1) ✗ | 0.892 (7470, 1.000) | 0.298 | 0.092 (7459) | OK | yes |
| **mean** | **ours_midi** | 0.325 | 0.108 | 2/10 | 8/10 | 0.885 (37840, 0.997) | 0.284 | 0.080 (36743) | 0 problems / 0 pieces | 10/10 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | ours_audio (fold5) | 0.901 | 0.394 | 2/4 ✗ | -4 (+0) ✓ | 0.912 (3007, 0.998) | 0.852 | 0.285 (2990) | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | ours_audio (fold6) | 0.931 | 0.580 | 2/4 ✓ | +2 (+1) ✗ | 0.790 (3123, 0.999) | 0.879 | 0.533 (3114) | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | ours_audio (fold3) | 0.891 | 0.477 | 3/4 ✓ | -3 (+0) ✓ | 0.872 (3178, 0.994) | 0.854 | 0.457 (3047) | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | ours_audio (fold6) | 0.630 | 0.517 | 2/4 ✗ | -3 (+0) ✓ | 0.905 (2042, 0.998) | 0.487 | 0.210 (2022) | OK | yes |
| Chopin__Polonaises__53__Chon08M | ours_audio (final0) [分割表に無し (final0 使用)] | 0.816 | 0.419 | 3/4 ✓ | -4 (+0) ✓ | 0.885 (5052, 0.972) | 0.837 | 0.449 (4712) | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | ours_audio (fold4) | 0.692 | 0.266 | 2/4 ✗ | -5 (+0) ✓ | 0.918 (2790, 0.988) | 0.485 | 0.119 (2286) | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | ours_audio (fold7) | 0.657 | 0.299 | 2/4 ✗ | -1 (+0) ✓ | 0.881 (1568, 0.998) | 0.451 | 0.214 (1566) | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | ours_audio (fold1) | 0.841 | 0.406 | 3/4 ✓ | -4 (+0) ✓ | 0.908 (3795, 0.964) | 0.678 | 0.289 (3938) | OK | yes |
| Schumann__Toccata__DupreeF13M | ours_audio (fold5) | 0.728 | 0.433 | 2/4 ✓ | +0 (+0) ✓ | 0.895 (5614, 0.999) | 0.672 | 0.467 (5609) | OK | yes |
| Schumann__Toccata_repeat__WangY07M | ours_audio (fold5) | 0.701 | 0.391 | 2/4 ✓ | +1 (+1) ✗ | 0.892 (7466, 0.999) | 0.566 | 0.267 (7459) | OK | yes |
| **mean** | **ours_audio** | 0.779 | 0.418 | 6/10 | 8/10 | 0.886 (37635, 0.991) | 0.676 | 0.329 (36743) | 0 problems / 0 pieces | 10/10 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | ours_audio_anchored (fold5) | 0.676 | 0.455 | 2/4 ✗ | -4 (+0) ✓ | 0.912 (3009, 0.999) | 0.631 | 0.251 (2990) | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | ours_audio_anchored (fold6) | 0.930 | 0.929 | 2/4 ✓ | +2 (+1) ✗ | 0.790 (3127, 1.000) | 0.881 | 0.866 (3114) | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | ours_audio_anchored (fold3) | 0.735 | 0.768 | 3/4 ✓ | -3 (+0) ✓ | 0.872 (3191, 0.998) | 0.751 | 0.674 (3047) | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | ours_audio_anchored (fold6) | 0.538 | 0.619 | 2/4 ✗ | -3 (+0) ✓ | 0.905 (2043, 0.999) | 0.418 | 0.257 (2022) | OK | yes |
| Chopin__Polonaises__53__Chon08M | ours_audio_anchored (final0) [分割表に無し (final0 使用)] | 0.625 | 0.640 | 3/4 ✓ | -4 (+0) ✓ | 0.885 (5105, 0.982) | 0.660 | 0.537 (4712) | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | ours_audio_anchored (fold4) | 0.611 | 0.383 | 2/4 ✗ | -5 (+0) ✓ | 0.914 (2815, 0.997) | 0.441 | 0.183 (2286) | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | ours_audio_anchored (fold7) | 0.540 | 0.388 | 2/4 ✗ | -1 (+0) ✓ | 0.882 (1570, 0.999) | 0.400 | 0.215 (1566) | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | ours_audio_anchored (fold1) | 0.716 | 0.741 | 3/4 ✓ | -4 (+0) ✓ | 0.906 (3858, 0.980) | 0.581 | 0.450 (3938) | OK | yes |
| Schumann__Toccata__DupreeF13M | ours_audio_anchored (fold5) | 0.670 | 0.640 | 2/4 ✓ | +0 (+0) ✓ | 0.895 (5617, 1.000) | 0.619 | 0.547 (5609) | OK | yes |
| Schumann__Toccata_repeat__WangY07M | ours_audio_anchored (fold5) | 0.640 | 0.572 | 2/4 ✓ | +1 (+1) ✗ | 0.892 (7470, 1.000) | 0.473 | 0.344 (7459) | OK | yes |
| **mean** | **ours_audio_anchored** | 0.668 | 0.614 | 6/10 | 8/10 | 0.885 (37805, 0.995) | 0.586 | 0.432 (36743) | 0 problems / 0 pieces | 10/10 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | ours_default (fold5) | 0.863 | 0.346 | 2/4 ✗ | -4 (+0) ✓ | 0.912 (3009, 0.999) | 0.859 | 0.295 (2990) | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | ours_default (fold6) | 0.943 | 0.944 | 2/4 ✓ | +1 (+0) ✓ | 0.790 (3127, 1.000) | 0.905 | 0.900 (3114) | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | ours_default (fold3) | 0.906 | 0.898 | 3/4 ✓ | -3 (+0) ✓ | 0.872 (3197, 1.000) | 0.884 | 0.865 (3047) | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | ours_default (fold6) | 0.463 | 0.488 | 2/4 ✗ | -3 (+0) ✓ | 0.905 (2036, 0.995) | 0.371 | 0.198 (2022) | OK | yes |
| Chopin__Polonaises__53__Chon08M | ours_default (final0) [分割表に無し (final0 使用)] | 0.831 | 0.786 | 3/4 ✓ | -4 (+0) ✓ | 0.885 (5061, 0.974) | 0.837 | 0.799 (4712) | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | ours_default (fold4) | 0.643 | 0.373 | 2/4 ✗ | -5 (+0) ✓ | 0.915 (2779, 0.984) | 0.481 | 0.214 (2286) | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | ours_default (fold7) | 0.443 | 0.335 | 2/4 ✗ | -1 (+0) ✓ | 0.882 (1571, 1.000) | 0.353 | 0.218 (1566) | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | ours_default (fold1) | 0.774 | 0.669 | 3/4 ✓ | -4 (+0) ✓ | 0.905 (3867, 0.982) | 0.546 | 0.379 (3938) | OK | yes |
| Schumann__Toccata__DupreeF13M | ours_default (fold5) | 0.782 | 0.740 | 2/4 ✓ | +0 (+0) ✓ | 0.895 (5614, 0.999) | 0.772 | 0.750 (5609) | OK | yes |
| Schumann__Toccata_repeat__WangY07M | ours_default (fold5) | 0.776 | 0.693 | 2/4 ✓ | +0 (+0) ✓ | 0.892 (7461, 0.999) | 0.767 | 0.665 (7459) | OK | yes |
| **mean** | **ours_default** | 0.742 | 0.627 | 6/10 | 10/10 | 0.885 (37722, 0.993) | 0.678 | 0.528 (36743) | 0 problems / 0 pieces | 10/10 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | ours_audio_final0 (参考: 学習データを含む) | 0.995 | 0.382 | 3/4 ✗ | -4 (+0) ✓ | 0.912 (3007, 0.998) | 0.963 | 0.312 (2990) | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | ours_audio_final0 (参考: 学習データを含む) | 0.988 | 0.575 | 2/4 ✓ | +2 (+1) ✗ | 0.790 (3127, 1.000) | 0.938 | 0.513 (3114) | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | ours_audio_final0 (参考: 学習データを含む) | 0.977 | 0.611 | 3/4 ✓ | -3 (+0) ✓ | 0.872 (3197, 1.000) | 0.943 | 0.530 (3047) | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | ours_audio_final0 (参考: 学習データを含む) | 0.941 | 0.438 | 3/4 ✓ | -3 (+0) ✓ | 0.904 (2046, 1.000) | 0.863 | 0.447 (2022) | OK | yes |
| Chopin__Polonaises__53__Chon08M | ours_audio_final0 (参考: 学習データを含む) [分割表に無し (final0 使用)] | 0.816 | 0.419 | 3/4 ✓ | -4 (+0) ✓ | 0.885 (5052, 0.972) | 0.837 | 0.449 (4712) | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | ours_audio_final0 (参考: 学習データを含む) | 0.761 | 0.431 | 2/4 ✗ | -5 (+0) ✓ | 0.914 (2816, 0.997) | 0.551 | 0.243 (2286) | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | ours_audio_final0 (参考: 学習データを含む) | 0.780 | 0.469 | 2/4 ✗ | -1 (+0) ✓ | 0.882 (1564, 0.996) | 0.572 | 0.300 (1566) | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | ours_audio_final0 (参考: 学習データを含む) | 0.946 | 0.446 | 3/4 ✓ | -4 (+0) ✓ | 0.907 (3931, 0.998) | 0.912 | 0.419 (3938) | OK | yes |
| Schumann__Toccata__DupreeF13M | ours_audio_final0 (参考: 学習データを含む) | 0.853 | 0.510 | 2/4 ✓ | +0 (+0) ✓ | 0.895 (5611, 0.999) | 0.815 | 0.500 (5609) | OK | yes |
| Schumann__Toccata_repeat__WangY07M | ours_audio_final0 (参考: 学習データを含む) | 0.886 | 0.527 | 2/4 ✓ | +1 (+1) ✗ | 0.892 (7465, 0.999) | 0.899 | 0.538 (7459) | OK | yes |
| **mean** | **ours_audio_final0 (参考: 学習データを含む)** | 0.894 | 0.481 | 7/10 | 8/10 | 0.885 (37816, 0.996) | 0.829 | 0.425 (36743) | 0 problems / 0 pieces | 10/10 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | ours_audio_final0_anchored (参考: 学習データを含む) | 0.759 | 0.825 | 3/4 ✗ | -4 (+0) ✓ | 0.912 (3009, 0.999) | 0.836 | 0.749 (2990) | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | ours_audio_final0_anchored (参考: 学習データを含む) | 0.983 | 0.988 | 2/4 ✓ | +2 (+1) ✗ | 0.790 (3127, 1.000) | 0.930 | 0.927 (3114) | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | ours_audio_final0_anchored (参考: 学習データを含む) | 0.947 | 0.964 | 3/4 ✓ | -3 (+0) ✓ | 0.872 (3197, 1.000) | 0.919 | 0.906 (3047) | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | ours_audio_final0_anchored (参考: 学習データを含む) | 0.902 | 0.896 | 3/4 ✓ | -3 (+0) ✓ | 0.904 (2046, 1.000) | 0.844 | 0.818 (2022) | OK | yes |
| Chopin__Polonaises__53__Chon08M | ours_audio_final0_anchored (参考: 学習データを含む) [分割表に無し (final0 使用)] | 0.625 | 0.640 | 3/4 ✓ | -4 (+0) ✓ | 0.885 (5105, 0.982) | 0.660 | 0.537 (4712) | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | ours_audio_final0_anchored (参考: 学習データを含む) | 0.698 | 0.450 | 2/4 ✗ | -5 (+0) ✓ | 0.914 (2819, 0.998) | 0.525 | 0.239 (2286) | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | ours_audio_final0_anchored (参考: 学習データを含む) | 0.593 | 0.605 | 2/4 ✗ | -1 (+0) ✓ | 0.882 (1571, 1.000) | 0.451 | 0.321 (1566) | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | ours_audio_final0_anchored (参考: 学習データを含む) | 0.899 | 0.950 | 3/4 ✓ | -4 (+0) ✓ | 0.907 (3932, 0.998) | 0.867 | 0.860 (3938) | OK | yes |
| Schumann__Toccata__DupreeF13M | ours_audio_final0_anchored (参考: 学習データを含む) | 0.798 | 0.809 | 2/4 ✓ | +0 (+0) ✓ | 0.895 (5614, 0.999) | 0.799 | 0.780 (5609) | OK | yes |
| Schumann__Toccata_repeat__WangY07M | ours_audio_final0_anchored (参考: 学習データを含む) | 0.854 | 0.853 | 2/4 ✓ | +1 (+1) ✗ | 0.892 (7465, 0.999) | 0.886 | 0.877 (7459) | OK | yes |
| **mean** | **ours_audio_final0_anchored (参考: 学習データを含む)** | 0.806 | 0.798 | 7/10 | 8/10 | 0.885 (37885, 0.998) | 0.772 | 0.702 (36743) | 0 problems / 0 pieces | 10/10 |

## 拍の後処理の変種 (stage 5c / 5d)

| Piece | Method | beat F1 | downbeat F1 | time sig | key | hand acc (n, coverage) | sub-beat acc | bar-pos acc (n) | checks | MuseScore loads |
|---|---|---|---|---|---|---|---|---|---|---|
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | bt_none_global | 0.901 | 0.394 | 2/4 ✗ | -4 (+0) ✓ | 0.912 (3007, 0.998) | 0.852 | 0.285 (2990) | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | bt_none_global | 0.931 | 0.580 | 2/4 ✓ | +1 (+0) ✓ | 0.790 (3123, 0.999) | 0.879 | 0.533 (3114) | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | bt_none_global | 0.891 | 0.477 | 3/4 ✓ | -3 (+0) ✓ | 0.872 (3178, 0.994) | 0.854 | 0.457 (3047) | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | bt_none_global | 0.630 | 0.517 | 2/4 ✗ | -3 (+0) ✓ | 0.905 (2042, 0.998) | 0.487 | 0.210 (2022) | OK | yes |
| Chopin__Polonaises__53__Chon08M | bt_none_global | 0.816 | 0.419 | 3/4 ✓ | -4 (+0) ✓ | 0.885 (5052, 0.972) | 0.837 | 0.449 (4712) | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | bt_none_global | 0.692 | 0.266 | 2/4 ✗ | -5 (+0) ✓ | 0.918 (2790, 0.988) | 0.485 | 0.119 (2286) | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | bt_none_global | 0.657 | 0.299 | 2/4 ✗ | -1 (+0) ✓ | 0.881 (1568, 0.998) | 0.451 | 0.214 (1566) | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | bt_none_global | 0.841 | 0.406 | 3/4 ✓ | -4 (+0) ✓ | 0.908 (3795, 0.964) | 0.678 | 0.289 (3938) | OK | yes |
| Schumann__Toccata__DupreeF13M | bt_none_global | 0.728 | 0.433 | 2/4 ✓ | +0 (+0) ✓ | 0.895 (5614, 0.999) | 0.672 | 0.467 (5609) | OK | yes |
| Schumann__Toccata_repeat__WangY07M | bt_none_global | 0.701 | 0.391 | 2/4 ✓ | +0 (+0) ✓ | 0.892 (7466, 0.999) | 0.566 | 0.267 (7459) | OK | yes |
| **mean** | **bt_none_global** | 0.779 | 0.418 | 6/10 | 10/10 | 0.886 (37635, 0.991) | 0.676 | 0.329 (36743) | 0 problems / 0 pieces | 10/10 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | bt_none_anchored | 0.676 | 0.455 | 2/4 ✗ | -4 (+0) ✓ | 0.912 (3009, 0.999) | 0.631 | 0.251 (2990) | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | bt_none_anchored | 0.930 | 0.929 | 2/4 ✓ | +1 (+0) ✓ | 0.790 (3127, 1.000) | 0.881 | 0.866 (3114) | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | bt_none_anchored | 0.735 | 0.768 | 3/4 ✓ | -3 (+0) ✓ | 0.872 (3191, 0.998) | 0.751 | 0.674 (3047) | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | bt_none_anchored | 0.538 | 0.619 | 2/4 ✗ | -3 (+0) ✓ | 0.905 (2043, 0.999) | 0.418 | 0.257 (2022) | OK | yes |
| Chopin__Polonaises__53__Chon08M | bt_none_anchored | 0.625 | 0.640 | 3/4 ✓ | -4 (+0) ✓ | 0.885 (5105, 0.982) | 0.660 | 0.537 (4712) | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | bt_none_anchored | 0.611 | 0.383 | 2/4 ✗ | -5 (+0) ✓ | 0.914 (2815, 0.997) | 0.441 | 0.183 (2286) | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | bt_none_anchored | 0.540 | 0.388 | 2/4 ✗ | -1 (+0) ✓ | 0.882 (1570, 0.999) | 0.400 | 0.215 (1566) | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | bt_none_anchored | 0.716 | 0.741 | 3/4 ✓ | -4 (+0) ✓ | 0.906 (3858, 0.980) | 0.581 | 0.450 (3938) | OK | yes |
| Schumann__Toccata__DupreeF13M | bt_none_anchored | 0.670 | 0.640 | 2/4 ✓ | +0 (+0) ✓ | 0.895 (5617, 1.000) | 0.619 | 0.547 (5609) | OK | yes |
| Schumann__Toccata_repeat__WangY07M | bt_none_anchored | 0.640 | 0.572 | 2/4 ✓ | +0 (+0) ✓ | 0.892 (7470, 1.000) | 0.473 | 0.344 (7459) | OK | yes |
| **mean** | **bt_none_anchored** | 0.668 | 0.614 | 6/10 | 10/10 | 0.885 (37805, 0.995) | 0.586 | 0.432 (36743) | 0 problems / 0 pieces | 10/10 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | bt_dedupe_anchored | 0.677 | 0.457 | 2/4 ✗ | -4 (+0) ✓ | 0.912 (3009, 0.999) | 0.629 | 0.251 (2990) | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | bt_dedupe_anchored | 0.934 | 0.937 | 2/4 ✓ | +1 (+0) ✓ | 0.790 (3127, 1.000) | 0.883 | 0.869 (3114) | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | bt_dedupe_anchored | 0.737 | 0.769 | 3/4 ✓ | -3 (+0) ✓ | 0.872 (3191, 0.998) | 0.752 | 0.676 (3047) | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | bt_dedupe_anchored | 0.529 | 0.644 | 2/4 ✗ | -3 (+0) ✓ | 0.905 (2043, 0.999) | 0.397 | 0.255 (2022) | OK | yes |
| Chopin__Polonaises__53__Chon08M | bt_dedupe_anchored | 0.635 | 0.655 | 3/4 ✓ | -4 (+0) ✓ | 0.885 (5105, 0.982) | 0.660 | 0.536 (4712) | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | bt_dedupe_anchored | 0.651 | 0.416 | 2/4 ✗ | -5 (+0) ✓ | 0.914 (2815, 0.997) | 0.452 | 0.190 (2286) | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | bt_dedupe_anchored | 0.549 | 0.376 | 2/4 ✗ | -1 (+0) ✓ | 0.882 (1570, 0.999) | 0.386 | 0.204 (1566) | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | bt_dedupe_anchored | 0.721 | 0.745 | 3/4 ✓ | -4 (+0) ✓ | 0.906 (3852, 0.978) | 0.584 | 0.453 (3938) | OK | yes |
| Schumann__Toccata__DupreeF13M | bt_dedupe_anchored | 0.685 | 0.658 | 2/4 ✓ | +0 (+0) ✓ | 0.895 (5612, 0.999) | 0.629 | 0.566 (5609) | OK | yes |
| Schumann__Toccata_repeat__WangY07M | bt_dedupe_anchored | 0.649 | 0.581 | 2/4 ✓ | +0 (+0) ✓ | 0.892 (7470, 1.000) | 0.473 | 0.344 (7459) | OK | yes |
| **mean** | **bt_dedupe_anchored** | 0.677 | 0.624 | 6/10 | 10/10 | 0.885 (37794, 0.995) | 0.585 | 0.434 (36743) | 0 problems / 0 pieces | 10/10 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | bt_unify_global | 0.916 | 0.363 | 2/4 ✗ | -4 (+0) ✓ | 0.912 (3007, 0.998) | 0.901 | 0.295 (2990) | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | bt_unify_global | 0.951 | 0.821 | 2/4 ✓ | +1 (+0) ✓ | 0.790 (3118, 0.997) | 0.861 | 0.716 (3114) | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | bt_unify_global | 0.901 | 0.365 | 3/4 ✓ | -3 (+0) ✓ | 0.872 (3192, 0.998) | 0.878 | 0.341 (3047) | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | bt_unify_global | 0.568 | 0.497 | 2/4 ✗ | -3 (+0) ✓ | 0.905 (2039, 0.997) | 0.450 | 0.194 (2022) | OK | yes |
| Chopin__Polonaises__53__Chon08M | bt_unify_global | 0.842 | 0.561 | 3/4 ✓ | -4 (+0) ✓ | 0.885 (5059, 0.973) | 0.845 | 0.554 (4712) | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | bt_unify_global | 0.716 | 0.346 | 2/4 ✗ | -5 (+0) ✓ | 0.916 (2801, 0.992) | 0.502 | 0.171 (2286) | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | bt_unify_global | 0.662 | 0.124 | 2/4 ✗ | -1 (+0) ✓ | 0.881 (1564, 0.996) | 0.464 | 0.079 (1566) | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | bt_unify_global | 0.814 | 0.310 | 3/4 ✓ | -4 (+0) ✓ | 0.908 (3816, 0.969) | 0.626 | 0.217 (3938) | OK | yes |
| Schumann__Toccata__DupreeF13M | bt_unify_global | 0.734 | 0.430 | 2/4 ✓ | +0 (+0) ✓ | 0.895 (5612, 0.999) | 0.688 | 0.330 (5609) | OK | yes |
| Schumann__Toccata_repeat__WangY07M | bt_unify_global | 0.717 | 0.338 | 2/4 ✓ | +0 (+0) ✓ | 0.892 (7470, 1.000) | 0.576 | 0.253 (7459) | OK | yes |
| **mean** | **bt_unify_global** | 0.782 | 0.416 | 6/10 | 10/10 | 0.886 (37678, 0.992) | 0.679 | 0.315 (36743) | 0 problems / 0 pieces | 10/10 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | bt_unify_anchored | 0.693 | 0.461 | 2/4 ✗ | -4 (+0) ✓ | 0.912 (3009, 0.999) | 0.646 | 0.259 (2990) | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | bt_unify_anchored | 0.962 | 0.967 | 2/4 ✓ | +1 (+0) ✓ | 0.790 (3127, 1.000) | 0.908 | 0.902 (3114) | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | bt_unify_anchored | 0.735 | 0.770 | 3/4 ✓ | -3 (+0) ✓ | 0.872 (3197, 1.000) | 0.746 | 0.670 (3047) | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | bt_unify_anchored | 0.494 | 0.600 | 2/4 ✗ | -3 (+0) ✓ | 0.904 (2041, 0.998) | 0.384 | 0.235 (2022) | OK | yes |
| Chopin__Polonaises__53__Chon08M | bt_unify_anchored | 0.625 | 0.646 | 3/4 ✓ | -4 (+0) ✓ | 0.885 (5101, 0.981) | 0.640 | 0.513 (4712) | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | bt_unify_anchored | 0.673 | 0.433 | 2/4 ✗ | -5 (+0) ✓ | 0.913 (2819, 0.998) | 0.479 | 0.210 (2286) | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | bt_unify_anchored | 0.525 | 0.374 | 2/4 ✗ | -1 (+0) ✓ | 0.882 (1571, 1.000) | 0.378 | 0.203 (1566) | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | bt_unify_anchored | 0.714 | 0.731 | 3/4 ✓ | -4 (+0) ✓ | 0.907 (3886, 0.987) | 0.556 | 0.419 (3938) | OK | yes |
| Schumann__Toccata__DupreeF13M | bt_unify_anchored | 0.685 | 0.661 | 2/4 ✓ | +0 (+0) ✓ | 0.895 (5612, 0.999) | 0.637 | 0.574 (5609) | OK | yes |
| Schumann__Toccata_repeat__WangY07M | bt_unify_anchored | 0.665 | 0.598 | 2/4 ✓ | +0 (+0) ✓ | 0.892 (7470, 1.000) | 0.492 | 0.367 (7459) | OK | yes |
| **mean** | **bt_unify_anchored** | 0.677 | 0.624 | 6/10 | 10/10 | 0.885 (37833, 0.996) | 0.587 | 0.435 (36743) | 0 problems / 0 pieces | 10/10 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | dbn_none_global | 0.863 | 0.718 | 3/4 ✗ | -4 (+0) ✓ | 0.912 (3009, 0.999) | 0.859 | 0.759 (2990) | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | dbn_none_global | 0.943 | 0.628 | 4/4 ✗ | +1 (+0) ✓ | 0.790 (3127, 1.000) | 0.905 | 0.423 (3114) | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | dbn_none_global | 0.906 | 0.898 | 3/4 ✓ | -3 (+0) ✓ | 0.872 (3197, 1.000) | 0.884 | 0.865 (3047) | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | dbn_none_global | 0.463 | 0.325 | 4/4 ✗ | -3 (+0) ✓ | 0.905 (2036, 0.995) | 0.371 | 0.107 (2022) | OK | yes |
| Chopin__Polonaises__53__Chon08M | dbn_none_global | 0.831 | 0.786 | 3/4 ✓ | -4 (+0) ✓ | 0.885 (5061, 0.974) | 0.837 | 0.799 (4712) | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | dbn_none_global | 0.643 | 0.505 | 4/4 ✓ | -5 (+0) ✓ | 0.915 (2779, 0.984) | 0.481 | 0.347 (2286) | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | dbn_none_global | 0.443 | 0.094 | 4/4 ✗ | -1 (+0) ✓ | 0.882 (1571, 1.000) | 0.353 | 0.093 (1566) | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | dbn_none_global | 0.774 | 0.669 | 3/4 ✓ | -4 (+0) ✓ | 0.905 (3867, 0.982) | 0.546 | 0.379 (3938) | OK | yes |
| Schumann__Toccata__DupreeF13M | dbn_none_global | 0.782 | 0.507 | 4/4 ✗ | +0 (+0) ✓ | 0.895 (5614, 0.999) | 0.772 | 0.379 (5609) | OK | yes |
| Schumann__Toccata_repeat__WangY07M | dbn_none_global | 0.776 | 0.468 | 4/4 ✗ | +0 (+0) ✓ | 0.892 (7461, 0.999) | 0.767 | 0.325 (7459) | OK | yes |
| **mean** | **dbn_none_global** | 0.742 | 0.560 | 4/10 | 10/10 | 0.885 (37722, 0.993) | 0.678 | 0.448 (36743) | 0 problems / 0 pieces | 10/10 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | dbn_none_anchored | 0.863 | 0.718 | 3/4 ✗ | -4 (+0) ✓ | 0.912 (3009, 0.999) | 0.859 | 0.759 (2990) | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | dbn_none_anchored | 0.943 | 0.628 | 4/4 ✗ | +1 (+0) ✓ | 0.790 (3127, 1.000) | 0.905 | 0.423 (3114) | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | dbn_none_anchored | 0.906 | 0.898 | 3/4 ✓ | -3 (+0) ✓ | 0.872 (3197, 1.000) | 0.884 | 0.865 (3047) | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | dbn_none_anchored | 0.463 | 0.325 | 4/4 ✗ | -3 (+0) ✓ | 0.905 (2036, 0.995) | 0.371 | 0.107 (2022) | OK | yes |
| Chopin__Polonaises__53__Chon08M | dbn_none_anchored | 0.831 | 0.786 | 3/4 ✓ | -4 (+0) ✓ | 0.885 (5061, 0.974) | 0.837 | 0.799 (4712) | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | dbn_none_anchored | 0.643 | 0.505 | 4/4 ✓ | -5 (+0) ✓ | 0.915 (2779, 0.984) | 0.481 | 0.347 (2286) | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | dbn_none_anchored | 0.443 | 0.094 | 4/4 ✗ | -1 (+0) ✓ | 0.882 (1571, 1.000) | 0.353 | 0.093 (1566) | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | dbn_none_anchored | 0.774 | 0.669 | 3/4 ✓ | -4 (+0) ✓ | 0.905 (3867, 0.982) | 0.546 | 0.379 (3938) | OK | yes |
| Schumann__Toccata__DupreeF13M | dbn_none_anchored | 0.782 | 0.507 | 4/4 ✗ | +0 (+0) ✓ | 0.895 (5614, 0.999) | 0.772 | 0.379 (5609) | OK | yes |
| Schumann__Toccata_repeat__WangY07M | dbn_none_anchored | 0.776 | 0.468 | 4/4 ✗ | +0 (+0) ✓ | 0.892 (7461, 0.999) | 0.767 | 0.325 (7459) | OK | yes |
| **mean** | **dbn_none_anchored** | 0.742 | 0.560 | 4/10 | 10/10 | 0.885 (37722, 0.993) | 0.678 | 0.448 (36743) | 0 problems / 0 pieces | 10/10 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | dbn_dedupe_anchored | 0.863 | 0.718 | 3/4 ✗ | -4 (+0) ✓ | 0.912 (3009, 0.999) | 0.859 | 0.759 (2990) | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | dbn_dedupe_anchored | 0.943 | 0.628 | 4/4 ✗ | +1 (+0) ✓ | 0.790 (3127, 1.000) | 0.905 | 0.423 (3114) | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | dbn_dedupe_anchored | 0.906 | 0.898 | 3/4 ✓ | -3 (+0) ✓ | 0.872 (3197, 1.000) | 0.884 | 0.865 (3047) | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | dbn_dedupe_anchored | 0.463 | 0.325 | 4/4 ✗ | -3 (+0) ✓ | 0.905 (2036, 0.995) | 0.371 | 0.107 (2022) | OK | yes |
| Chopin__Polonaises__53__Chon08M | dbn_dedupe_anchored | 0.831 | 0.786 | 3/4 ✓ | -4 (+0) ✓ | 0.885 (5061, 0.974) | 0.837 | 0.799 (4712) | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | dbn_dedupe_anchored | 0.643 | 0.505 | 4/4 ✓ | -5 (+0) ✓ | 0.915 (2779, 0.984) | 0.481 | 0.347 (2286) | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | dbn_dedupe_anchored | 0.443 | 0.094 | 4/4 ✗ | -1 (+0) ✓ | 0.882 (1571, 1.000) | 0.353 | 0.093 (1566) | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | dbn_dedupe_anchored | 0.774 | 0.669 | 3/4 ✓ | -4 (+0) ✓ | 0.905 (3867, 0.982) | 0.546 | 0.379 (3938) | OK | yes |
| Schumann__Toccata__DupreeF13M | dbn_dedupe_anchored | 0.782 | 0.507 | 4/4 ✗ | +0 (+0) ✓ | 0.895 (5614, 0.999) | 0.772 | 0.379 (5609) | OK | yes |
| Schumann__Toccata_repeat__WangY07M | dbn_dedupe_anchored | 0.776 | 0.468 | 4/4 ✗ | +0 (+0) ✓ | 0.892 (7461, 0.999) | 0.767 | 0.325 (7459) | OK | yes |
| **mean** | **dbn_dedupe_anchored** | 0.742 | 0.560 | 4/10 | 10/10 | 0.885 (37722, 0.993) | 0.678 | 0.448 (36743) | 0 problems / 0 pieces | 10/10 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | hyb_anchored | 0.655 | 0.433 | 2/4 ✗ | -4 (+0) ✓ | 0.912 (3010, 0.999) | 0.609 | 0.239 (2990) | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | hyb_anchored | 0.942 | 0.942 | 2/4 ✓ | +1 (+0) ✓ | 0.790 (3127, 1.000) | 0.906 | 0.900 (3114) | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | hyb_anchored | 0.736 | 0.772 | 3/4 ✓ | -3 (+0) ✓ | 0.872 (3196, 1.000) | 0.745 | 0.686 (3047) | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | hyb_anchored | 0.439 | 0.541 | 2/4 ✗ | -3 (+0) ✓ | 0.904 (2040, 0.997) | 0.368 | 0.214 (2022) | OK | yes |
| Chopin__Polonaises__53__Chon08M | hyb_anchored | 0.640 | 0.651 | 3/4 ✓ | -4 (+0) ✓ | 0.885 (5088, 0.979) | 0.640 | 0.525 (4712) | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | hyb_anchored | 0.605 | 0.367 | 2/4 ✗ | -5 (+0) ✓ | 0.913 (2790, 0.988) | 0.444 | 0.202 (2286) | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | hyb_anchored | 0.404 | 0.362 | 2/4 ✗ | -1 (+0) ✓ | 0.882 (1571, 1.000) | 0.333 | 0.211 (1566) | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | hyb_anchored | 0.739 | 0.704 | 3/4 ✓ | -4 (+0) ✓ | 0.905 (3870, 0.983) | 0.519 | 0.389 (3938) | OK | yes |
| Schumann__Toccata__DupreeF13M | hyb_anchored | 0.731 | 0.697 | 2/4 ✓ | +0 (+0) ✓ | 0.895 (5614, 0.999) | 0.728 | 0.679 (5609) | OK | yes |
| Schumann__Toccata_repeat__WangY07M | hyb_anchored | 0.720 | 0.645 | 2/4 ✓ | +0 (+0) ✓ | 0.892 (7461, 0.999) | 0.682 | 0.575 (7459) | OK | yes |
| **mean** | **hyb_anchored** | 0.661 | 0.612 | 6/10 | 10/10 | 0.885 (37767, 0.994) | 0.597 | 0.462 (36743) | 0 problems / 0 pieces | 10/10 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | hyb_global | 0.863 | 0.346 | 2/4 ✗ | -4 (+0) ✓ | 0.912 (3009, 0.999) | 0.859 | 0.295 (2990) | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | hyb_global | 0.943 | 0.944 | 2/4 ✓ | +1 (+0) ✓ | 0.790 (3127, 1.000) | 0.905 | 0.900 (3114) | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | hyb_global | 0.906 | 0.898 | 3/4 ✓ | -3 (+0) ✓ | 0.872 (3197, 1.000) | 0.884 | 0.865 (3047) | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | hyb_global | 0.463 | 0.488 | 2/4 ✗ | -3 (+0) ✓ | 0.905 (2036, 0.995) | 0.371 | 0.198 (2022) | OK | yes |
| Chopin__Polonaises__53__Chon08M | hyb_global | 0.831 | 0.786 | 3/4 ✓ | -4 (+0) ✓ | 0.885 (5061, 0.974) | 0.837 | 0.799 (4712) | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | hyb_global | 0.643 | 0.373 | 2/4 ✗ | -5 (+0) ✓ | 0.915 (2779, 0.984) | 0.481 | 0.214 (2286) | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | hyb_global | 0.443 | 0.335 | 2/4 ✗ | -1 (+0) ✓ | 0.882 (1571, 1.000) | 0.353 | 0.218 (1566) | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | hyb_global | 0.774 | 0.669 | 3/4 ✓ | -4 (+0) ✓ | 0.905 (3867, 0.982) | 0.546 | 0.379 (3938) | OK | yes |
| Schumann__Toccata__DupreeF13M | hyb_global | 0.782 | 0.740 | 2/4 ✓ | +0 (+0) ✓ | 0.895 (5614, 0.999) | 0.772 | 0.750 (5609) | OK | yes |
| Schumann__Toccata_repeat__WangY07M | hyb_global | 0.776 | 0.693 | 2/4 ✓ | +0 (+0) ✓ | 0.892 (7461, 0.999) | 0.767 | 0.665 (7459) | OK | yes |
| **mean** | **hyb_global** | 0.742 | 0.627 | 6/10 | 10/10 | 0.885 (37722, 0.993) | 0.678 | 0.528 (36743) | 0 problems / 0 pieces | 10/10 |

## 上限 (正解拍注釈)

| Piece | Method | beat F1 | downbeat F1 | time sig | key | hand acc (n, coverage) | sub-beat acc | bar-pos acc (n) | checks | MuseScore loads |
|---|---|---|---|---|---|---|---|---|---|---|
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | oracle | 1.000 | 1.000 | 3/4 ✗ | -4 (+0) ✓ | 0.912 (3008, 0.999) | 0.975 | 0.975 (2990) | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | oracle | 1.000 | 1.000 | 2/4 ✓ | +1 (+0) ✓ | 0.790 (3127, 1.000) | 0.978 | 0.978 (3114) | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | oracle | 1.000 | 1.000 | 3/4 ✓ | -3 (+0) ✓ | 0.872 (3196, 1.000) | 0.969 | 0.969 (3047) | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | oracle | 1.000 | 1.000 | 3/4 ✓ | -3 (+0) ✓ | 0.904 (2046, 1.000) | 0.956 | 0.956 (2022) | OK | yes |
| Chopin__Polonaises__53__Chon08M | oracle | 1.000 | 1.000 | 3/4 ✓ | -4 (+0) ✓ | 0.884 (5080, 0.977) | 0.961 | 0.961 (4712) | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | oracle | 1.000 | 1.000 | 4/4 ✓ | -5 (+0) ✓ | 0.914 (2815, 0.997) | 0.748 | 0.748 (2286) | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | oracle | 1.000 | 1.000 | 2/4 ✗ | -1 (+0) ✓ | 0.882 (1571, 1.000) | 0.846 | 0.846 (1566) | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | oracle | 1.000 | 1.000 | 3/4 ✓ | -4 (+0) ✓ | 0.907 (3938, 1.000) | 0.971 | 0.971 (3938) | OK | yes |
| Schumann__Toccata__DupreeF13M | oracle | 1.000 | 1.000 | 2/4 ✓ | +0 (+0) ✓ | 0.895 (5619, 1.000) | 0.991 | 0.991 (5609) | OK | yes |
| Schumann__Toccata_repeat__WangY07M | oracle | 1.000 | 1.000 | 2/4 ✓ | +0 (+0) ✓ | 0.892 (7472, 1.000) | 0.987 | 0.987 (7459) | OK | yes |
| **mean** | **oracle** | 1.000 | 1.000 | 8/10 | 10/10 | 0.885 (37872, 0.997) | 0.938 | 0.938 (36743) | 0 problems / 0 pieces | 10/10 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | oracle_fixedhands | 1.000 | 1.000 | 3/4 ✗ | -4 (+0) ✓ | 0.891 (3008, 0.999) | 0.975 | 0.975 (2990) | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | oracle_fixedhands | 1.000 | 1.000 | 2/4 ✓ | +1 (+0) ✓ | 0.780 (3127, 1.000) | 0.978 | 0.978 (3114) | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | oracle_fixedhands | 1.000 | 1.000 | 3/4 ✓ | -3 (+0) ✓ | 0.806 (3196, 1.000) | 0.969 | 0.969 (3047) | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | oracle_fixedhands | 1.000 | 1.000 | 3/4 ✓ | -3 (+0) ✓ | 0.829 (2046, 1.000) | 0.956 | 0.956 (2022) | OK | yes |
| Chopin__Polonaises__53__Chon08M | oracle_fixedhands | 1.000 | 1.000 | 3/4 ✓ | -4 (+0) ✓ | 0.826 (5080, 0.977) | 0.961 | 0.961 (4712) | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | oracle_fixedhands | 1.000 | 1.000 | 4/4 ✓ | -5 (+0) ✓ | 0.794 (2815, 0.997) | 0.748 | 0.748 (2286) | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | oracle_fixedhands | 1.000 | 1.000 | 2/4 ✗ | -1 (+0) ✓ | 0.836 (1571, 1.000) | 0.846 | 0.846 (1566) | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | oracle_fixedhands | 1.000 | 1.000 | 3/4 ✓ | -4 (+0) ✓ | 0.896 (3938, 1.000) | 0.971 | 0.971 (3938) | OK | yes |
| Schumann__Toccata__DupreeF13M | oracle_fixedhands | 1.000 | 1.000 | 2/4 ✓ | +0 (+0) ✓ | 0.819 (5619, 1.000) | 0.991 | 0.991 (5609) | OK | yes |
| Schumann__Toccata_repeat__WangY07M | oracle_fixedhands | 1.000 | 1.000 | 2/4 ✓ | +0 (+0) ✓ | 0.817 (7472, 1.000) | 0.987 | 0.987 (7459) | OK | yes |
| **mean** | **oracle_fixedhands** | 1.000 | 1.000 | 8/10 | 10/10 | 0.829 (37872, 0.997) | 0.938 | 0.938 (36743) | 0 problems / 0 pieces | 10/10 |

## 可読性の変種 (stage 6c)

| Piece | Method | beat F1 | downbeat F1 | time sig | key | hand acc (n, coverage) | sub-beat acc | bar-pos acc (n) | checks | MuseScore loads |
|---|---|---|---|---|---|---|---|---|---|---|
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | rd_t0_single_g3 | 0.863 | 0.346 | 2/4 ✗ | -4 (+0) ✓ | 0.912 (3009, 0.999) | 0.859 | 0.295 (2990) | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | rd_t0_single_g3 | 0.943 | 0.944 | 2/4 ✓ | +1 (+0) ✓ | 0.790 (3127, 1.000) | 0.905 | 0.900 (3114) | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | rd_t0_single_g3 | 0.906 | 0.898 | 3/4 ✓ | -3 (+0) ✓ | 0.872 (3197, 1.000) | 0.884 | 0.865 (3047) | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | rd_t0_single_g3 | 0.463 | 0.488 | 2/4 ✗ | -3 (+0) ✓ | 0.905 (2036, 0.995) | 0.371 | 0.198 (2022) | OK | yes |
| Chopin__Polonaises__53__Chon08M | rd_t0_single_g3 | 0.831 | 0.786 | 3/4 ✓ | -4 (+0) ✓ | 0.885 (5061, 0.974) | 0.837 | 0.799 (4712) | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | rd_t0_single_g3 | 0.643 | 0.373 | 2/4 ✗ | -5 (+0) ✓ | 0.915 (2779, 0.984) | 0.481 | 0.214 (2286) | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | rd_t0_single_g3 | 0.443 | 0.335 | 2/4 ✗ | -1 (+0) ✓ | 0.882 (1571, 1.000) | 0.353 | 0.218 (1566) | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | rd_t0_single_g3 | 0.774 | 0.669 | 3/4 ✓ | -4 (+0) ✓ | 0.905 (3867, 0.982) | 0.546 | 0.379 (3938) | OK | yes |
| Schumann__Toccata__DupreeF13M | rd_t0_single_g3 | 0.782 | 0.740 | 2/4 ✓ | +0 (+0) ✓ | 0.895 (5614, 0.999) | 0.772 | 0.750 (5609) | OK | yes |
| Schumann__Toccata_repeat__WangY07M | rd_t0_single_g3 | 0.776 | 0.693 | 2/4 ✓ | +0 (+0) ✓ | 0.892 (7461, 0.999) | 0.767 | 0.665 (7459) | OK | yes |
| **mean** | **rd_t0_single_g3** | 0.742 | 0.627 | 6/10 | 10/10 | 0.885 (37722, 0.993) | 0.678 | 0.528 (36743) | 0 problems / 0 pieces | 10/10 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | rd_both_single_g3 | 0.863 | 0.346 | 2/4 ✗ | -4 (+0) ✓ | 0.912 (3008, 0.999) | 0.863 | 0.295 (2990) | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | rd_both_single_g3 | 0.943 | 0.944 | 2/4 ✓ | +1 (+0) ✓ | 0.790 (3127, 1.000) | 0.907 | 0.902 (3114) | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | rd_both_single_g3 | 0.906 | 0.898 | 3/4 ✓ | -3 (+0) ✓ | 0.872 (3197, 1.000) | 0.886 | 0.866 (3047) | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | rd_both_single_g3 | 0.463 | 0.488 | 2/4 ✗ | -3 (+0) ✓ | 0.905 (2036, 0.995) | 0.370 | 0.197 (2022) | OK | yes |
| Chopin__Polonaises__53__Chon08M | rd_both_single_g3 | 0.831 | 0.786 | 3/4 ✓ | -4 (+0) ✓ | 0.885 (5061, 0.974) | 0.838 | 0.800 (4712) | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | rd_both_single_g3 | 0.643 | 0.373 | 2/4 ✗ | -5 (+0) ✓ | 0.915 (2779, 0.984) | 0.481 | 0.214 (2286) | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | rd_both_single_g3 | 0.443 | 0.335 | 2/4 ✗ | -1 (+0) ✓ | 0.882 (1571, 1.000) | 0.352 | 0.216 (1566) | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | rd_both_single_g3 | 0.774 | 0.669 | 3/4 ✓ | -4 (+0) ✓ | 0.905 (3867, 0.982) | 0.546 | 0.379 (3938) | OK | yes |
| Schumann__Toccata__DupreeF13M | rd_both_single_g3 | 0.782 | 0.740 | 2/4 ✓ | +0 (+0) ✓ | 0.895 (5614, 0.999) | 0.773 | 0.751 (5609) | OK | yes |
| Schumann__Toccata_repeat__WangY07M | rd_both_single_g3 | 0.776 | 0.693 | 2/4 ✓ | +0 (+0) ✓ | 0.892 (7461, 0.999) | 0.767 | 0.666 (7459) | OK | yes |
| **mean** | **rd_both_single_g3** | 0.742 | 0.627 | 6/10 | 10/10 | 0.885 (37721, 0.993) | 0.678 | 0.529 (36743) | 0 problems / 0 pieces | 10/10 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | rd_none_single_g3 | 0.863 | 0.346 | 2/4 ✗ | -4 (+0) ✓ | 0.912 (3008, 0.999) | 0.851 | 0.286 (2990) | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | rd_none_single_g3 | 0.943 | 0.944 | 2/4 ✓ | +1 (+0) ✓ | 0.790 (3127, 1.000) | 0.909 | 0.905 (3114) | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | rd_none_single_g3 | 0.906 | 0.898 | 3/4 ✓ | -3 (+0) ✓ | 0.872 (3197, 1.000) | 0.883 | 0.863 (3047) | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | rd_none_single_g3 | 0.463 | 0.488 | 2/4 ✗ | -3 (+0) ✓ | 0.905 (2036, 0.995) | 0.371 | 0.198 (2022) | OK | yes |
| Chopin__Polonaises__53__Chon08M | rd_none_single_g3 | 0.831 | 0.786 | 3/4 ✓ | -4 (+0) ✓ | 0.885 (5061, 0.974) | 0.842 | 0.804 (4712) | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | rd_none_single_g3 | 0.643 | 0.373 | 2/4 ✗ | -5 (+0) ✓ | 0.915 (2779, 0.984) | 0.477 | 0.213 (2286) | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | rd_none_single_g3 | 0.443 | 0.335 | 2/4 ✗ | -1 (+0) ✓ | 0.882 (1571, 1.000) | 0.262 | 0.151 (1566) | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | rd_none_single_g3 | 0.774 | 0.669 | 3/4 ✓ | -4 (+0) ✓ | 0.905 (3867, 0.982) | 0.534 | 0.366 (3938) | OK | yes |
| Schumann__Toccata__DupreeF13M | rd_none_single_g3 | 0.782 | 0.740 | 2/4 ✓ | +0 (+0) ✓ | 0.895 (5613, 0.999) | 0.777 | 0.754 (5609) | OK | yes |
| Schumann__Toccata_repeat__WangY07M | rd_none_single_g3 | 0.776 | 0.693 | 2/4 ✓ | +0 (+0) ✓ | 0.892 (7461, 0.999) | 0.773 | 0.670 (7459) | OK | yes |
| **mean** | **rd_none_single_g3** | 0.742 | 0.627 | 6/10 | 10/10 | 0.885 (37720, 0.993) | 0.668 | 0.521 (36743) | 0 problems / 0 pieces | 10/10 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | rd_both_single_g6 | 0.863 | 0.346 | 2/4 ✗ | -4 (+0) ✓ | 0.912 (3008, 0.999) | 0.863 | 0.295 (2990) | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | rd_both_single_g6 | 0.943 | 0.944 | 2/4 ✓ | +1 (+0) ✓ | 0.790 (3127, 1.000) | 0.907 | 0.902 (3114) | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | rd_both_single_g6 | 0.906 | 0.898 | 3/4 ✓ | -3 (+0) ✓ | 0.872 (3197, 1.000) | 0.886 | 0.866 (3047) | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | rd_both_single_g6 | 0.463 | 0.488 | 2/4 ✗ | -3 (+0) ✓ | 0.905 (2036, 0.995) | 0.370 | 0.197 (2022) | OK | yes |
| Chopin__Polonaises__53__Chon08M | rd_both_single_g6 | 0.831 | 0.786 | 3/4 ✓ | -4 (+0) ✓ | 0.885 (5061, 0.974) | 0.838 | 0.800 (4712) | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | rd_both_single_g6 | 0.643 | 0.373 | 2/4 ✗ | -5 (+0) ✓ | 0.915 (2779, 0.984) | 0.481 | 0.214 (2286) | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | rd_both_single_g6 | 0.443 | 0.335 | 2/4 ✗ | -1 (+0) ✓ | 0.882 (1571, 1.000) | 0.352 | 0.216 (1566) | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | rd_both_single_g6 | 0.774 | 0.669 | 3/4 ✓ | -4 (+0) ✓ | 0.905 (3867, 0.982) | 0.546 | 0.379 (3938) | OK | yes |
| Schumann__Toccata__DupreeF13M | rd_both_single_g6 | 0.782 | 0.740 | 2/4 ✓ | +0 (+0) ✓ | 0.895 (5614, 0.999) | 0.773 | 0.751 (5609) | OK | yes |
| Schumann__Toccata_repeat__WangY07M | rd_both_single_g6 | 0.776 | 0.693 | 2/4 ✓ | +0 (+0) ✓ | 0.892 (7461, 0.999) | 0.767 | 0.666 (7459) | OK | yes |
| **mean** | **rd_both_single_g6** | 0.742 | 0.627 | 6/10 | 10/10 | 0.885 (37721, 0.993) | 0.678 | 0.529 (36743) | 0 problems / 0 pieces | 10/10 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | rd_both_single_g12 | 0.863 | 0.346 | 2/4 ✗ | -4 (+0) ✓ | 0.912 (3008, 0.999) | 0.863 | 0.295 (2990) | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | rd_both_single_g12 | 0.943 | 0.944 | 2/4 ✓ | +1 (+0) ✓ | 0.790 (3127, 1.000) | 0.907 | 0.902 (3114) | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | rd_both_single_g12 | 0.906 | 0.898 | 3/4 ✓ | -3 (+0) ✓ | 0.872 (3197, 1.000) | 0.886 | 0.866 (3047) | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | rd_both_single_g12 | 0.463 | 0.488 | 2/4 ✗ | -3 (+0) ✓ | 0.905 (2036, 0.995) | 0.370 | 0.197 (2022) | OK | yes |
| Chopin__Polonaises__53__Chon08M | rd_both_single_g12 | 0.831 | 0.786 | 3/4 ✓ | -4 (+0) ✓ | 0.885 (5061, 0.974) | 0.838 | 0.800 (4712) | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | rd_both_single_g12 | 0.643 | 0.373 | 2/4 ✗ | -5 (+0) ✓ | 0.915 (2779, 0.984) | 0.481 | 0.214 (2286) | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | rd_both_single_g12 | 0.443 | 0.335 | 2/4 ✗ | -1 (+0) ✓ | 0.882 (1571, 1.000) | 0.352 | 0.216 (1566) | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | rd_both_single_g12 | 0.774 | 0.669 | 3/4 ✓ | -4 (+0) ✓ | 0.905 (3867, 0.982) | 0.546 | 0.379 (3938) | OK | yes |
| Schumann__Toccata__DupreeF13M | rd_both_single_g12 | 0.782 | 0.740 | 2/4 ✓ | +0 (+0) ✓ | 0.895 (5614, 0.999) | 0.773 | 0.751 (5609) | OK | yes |
| Schumann__Toccata_repeat__WangY07M | rd_both_single_g12 | 0.776 | 0.693 | 2/4 ✓ | +0 (+0) ✓ | 0.892 (7461, 0.999) | 0.767 | 0.666 (7459) | OK | yes |
| **mean** | **rd_both_single_g12** | 0.742 | 0.627 | 6/10 | 10/10 | 0.885 (37721, 0.993) | 0.678 | 0.529 (36743) | 0 problems / 0 pieces | 10/10 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | rd_both_sustain3_g3 | 0.863 | 0.346 | 2/4 ✗ | -4 (+0) ✓ | 0.912 (3008, 0.999) | 0.863 | 0.295 (2990) | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | rd_both_sustain3_g3 | 0.943 | 0.944 | 2/4 ✓ | +1 (+0) ✓ | 0.790 (3127, 1.000) | 0.907 | 0.902 (3114) | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | rd_both_sustain3_g3 | 0.906 | 0.898 | 3/4 ✓ | -3 (+0) ✓ | 0.872 (3197, 1.000) | 0.886 | 0.866 (3047) | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | rd_both_sustain3_g3 | 0.463 | 0.488 | 2/4 ✗ | -3 (+0) ✓ | 0.905 (2036, 0.995) | 0.370 | 0.197 (2022) | OK | yes |
| Chopin__Polonaises__53__Chon08M | rd_both_sustain3_g3 | 0.831 | 0.786 | 3/4 ✓ | -4 (+0) ✓ | 0.885 (5061, 0.974) | 0.838 | 0.800 (4712) | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | rd_both_sustain3_g3 | 0.643 | 0.373 | 2/4 ✗ | -5 (+0) ✓ | 0.915 (2779, 0.984) | 0.481 | 0.214 (2286) | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | rd_both_sustain3_g3 | 0.443 | 0.335 | 2/4 ✗ | -1 (+0) ✓ | 0.882 (1571, 1.000) | 0.352 | 0.216 (1566) | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | rd_both_sustain3_g3 | 0.774 | 0.669 | 3/4 ✓ | -4 (+0) ✓ | 0.905 (3867, 0.982) | 0.546 | 0.379 (3938) | OK | yes |
| Schumann__Toccata__DupreeF13M | rd_both_sustain3_g3 | 0.782 | 0.740 | 2/4 ✓ | +0 (+0) ✓ | 0.895 (5614, 0.999) | 0.773 | 0.751 (5609) | OK | yes |
| Schumann__Toccata_repeat__WangY07M | rd_both_sustain3_g3 | 0.776 | 0.693 | 2/4 ✓ | +0 (+0) ✓ | 0.892 (7461, 0.999) | 0.767 | 0.666 (7459) | OK | yes |
| **mean** | **rd_both_sustain3_g3** | 0.742 | 0.627 | 6/10 | 10/10 | 0.885 (37721, 0.993) | 0.678 | 0.529 (36743) | 0 problems / 0 pieces | 10/10 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | rd_both_sustain3_g6 | 0.863 | 0.346 | 2/4 ✗ | -4 (+0) ✓ | 0.912 (3008, 0.999) | 0.863 | 0.295 (2990) | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | rd_both_sustain3_g6 | 0.943 | 0.944 | 2/4 ✓ | +1 (+0) ✓ | 0.790 (3127, 1.000) | 0.907 | 0.902 (3114) | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | rd_both_sustain3_g6 | 0.906 | 0.898 | 3/4 ✓ | -3 (+0) ✓ | 0.872 (3197, 1.000) | 0.886 | 0.866 (3047) | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | rd_both_sustain3_g6 | 0.463 | 0.488 | 2/4 ✗ | -3 (+0) ✓ | 0.905 (2036, 0.995) | 0.370 | 0.197 (2022) | OK | yes |
| Chopin__Polonaises__53__Chon08M | rd_both_sustain3_g6 | 0.831 | 0.786 | 3/4 ✓ | -4 (+0) ✓ | 0.885 (5061, 0.974) | 0.838 | 0.800 (4712) | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | rd_both_sustain3_g6 | 0.643 | 0.373 | 2/4 ✗ | -5 (+0) ✓ | 0.915 (2779, 0.984) | 0.481 | 0.214 (2286) | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | rd_both_sustain3_g6 | 0.443 | 0.335 | 2/4 ✗ | -1 (+0) ✓ | 0.882 (1571, 1.000) | 0.352 | 0.216 (1566) | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | rd_both_sustain3_g6 | 0.774 | 0.669 | 3/4 ✓ | -4 (+0) ✓ | 0.905 (3867, 0.982) | 0.546 | 0.379 (3938) | OK | yes |
| Schumann__Toccata__DupreeF13M | rd_both_sustain3_g6 | 0.782 | 0.740 | 2/4 ✓ | +0 (+0) ✓ | 0.895 (5614, 0.999) | 0.773 | 0.751 (5609) | OK | yes |
| Schumann__Toccata_repeat__WangY07M | rd_both_sustain3_g6 | 0.776 | 0.693 | 2/4 ✓ | +0 (+0) ✓ | 0.892 (7461, 0.999) | 0.767 | 0.666 (7459) | OK | yes |
| **mean** | **rd_both_sustain3_g6** | 0.742 | 0.627 | 6/10 | 10/10 | 0.885 (37721, 0.993) | 0.678 | 0.529 (36743) | 0 problems / 0 pieces | 10/10 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | rd_both_sustain3_g12 | 0.863 | 0.346 | 2/4 ✗ | -4 (+0) ✓ | 0.912 (3008, 0.999) | 0.863 | 0.295 (2990) | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | rd_both_sustain3_g12 | 0.943 | 0.944 | 2/4 ✓ | +1 (+0) ✓ | 0.790 (3127, 1.000) | 0.907 | 0.902 (3114) | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | rd_both_sustain3_g12 | 0.906 | 0.898 | 3/4 ✓ | -3 (+0) ✓ | 0.872 (3197, 1.000) | 0.886 | 0.866 (3047) | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | rd_both_sustain3_g12 | 0.463 | 0.488 | 2/4 ✗ | -3 (+0) ✓ | 0.905 (2036, 0.995) | 0.370 | 0.197 (2022) | OK | yes |
| Chopin__Polonaises__53__Chon08M | rd_both_sustain3_g12 | 0.831 | 0.786 | 3/4 ✓ | -4 (+0) ✓ | 0.885 (5061, 0.974) | 0.838 | 0.800 (4712) | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | rd_both_sustain3_g12 | 0.643 | 0.373 | 2/4 ✗ | -5 (+0) ✓ | 0.915 (2779, 0.984) | 0.481 | 0.214 (2286) | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | rd_both_sustain3_g12 | 0.443 | 0.335 | 2/4 ✗ | -1 (+0) ✓ | 0.882 (1571, 1.000) | 0.352 | 0.216 (1566) | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | rd_both_sustain3_g12 | 0.774 | 0.669 | 3/4 ✓ | -4 (+0) ✓ | 0.905 (3867, 0.982) | 0.546 | 0.379 (3938) | OK | yes |
| Schumann__Toccata__DupreeF13M | rd_both_sustain3_g12 | 0.782 | 0.740 | 2/4 ✓ | +0 (+0) ✓ | 0.895 (5614, 0.999) | 0.773 | 0.751 (5609) | OK | yes |
| Schumann__Toccata_repeat__WangY07M | rd_both_sustain3_g12 | 0.776 | 0.693 | 2/4 ✓ | +0 (+0) ✓ | 0.892 (7461, 0.999) | 0.767 | 0.666 (7459) | OK | yes |
| **mean** | **rd_both_sustain3_g12** | 0.742 | 0.627 | 6/10 | 10/10 | 0.885 (37721, 0.993) | 0.678 | 0.529 (36743) | 0 problems / 0 pieces | 10/10 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | rd_both_sustain6_g3 | 0.863 | 0.346 | 2/4 ✗ | -4 (+0) ✓ | 0.912 (3008, 0.999) | 0.863 | 0.295 (2990) | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | rd_both_sustain6_g3 | 0.943 | 0.944 | 2/4 ✓ | +1 (+0) ✓ | 0.790 (3127, 1.000) | 0.907 | 0.902 (3114) | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | rd_both_sustain6_g3 | 0.906 | 0.898 | 3/4 ✓ | -3 (+0) ✓ | 0.872 (3197, 1.000) | 0.886 | 0.866 (3047) | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | rd_both_sustain6_g3 | 0.463 | 0.488 | 2/4 ✗ | -3 (+0) ✓ | 0.905 (2036, 0.995) | 0.370 | 0.197 (2022) | OK | yes |
| Chopin__Polonaises__53__Chon08M | rd_both_sustain6_g3 | 0.831 | 0.786 | 3/4 ✓ | -4 (+0) ✓ | 0.885 (5061, 0.974) | 0.838 | 0.800 (4712) | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | rd_both_sustain6_g3 | 0.643 | 0.373 | 2/4 ✗ | -5 (+0) ✓ | 0.915 (2779, 0.984) | 0.481 | 0.214 (2286) | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | rd_both_sustain6_g3 | 0.443 | 0.335 | 2/4 ✗ | -1 (+0) ✓ | 0.882 (1571, 1.000) | 0.352 | 0.216 (1566) | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | rd_both_sustain6_g3 | 0.774 | 0.669 | 3/4 ✓ | -4 (+0) ✓ | 0.905 (3867, 0.982) | 0.546 | 0.379 (3938) | OK | yes |
| Schumann__Toccata__DupreeF13M | rd_both_sustain6_g3 | 0.782 | 0.740 | 2/4 ✓ | +0 (+0) ✓ | 0.895 (5614, 0.999) | 0.773 | 0.751 (5609) | OK | yes |
| Schumann__Toccata_repeat__WangY07M | rd_both_sustain6_g3 | 0.776 | 0.693 | 2/4 ✓ | +0 (+0) ✓ | 0.892 (7461, 0.999) | 0.767 | 0.666 (7459) | OK | yes |
| **mean** | **rd_both_sustain6_g3** | 0.742 | 0.627 | 6/10 | 10/10 | 0.885 (37721, 0.993) | 0.678 | 0.529 (36743) | 0 problems / 0 pieces | 10/10 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | rd_both_sustain6_g6 | 0.863 | 0.346 | 2/4 ✗ | -4 (+0) ✓ | 0.912 (3008, 0.999) | 0.863 | 0.295 (2990) | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | rd_both_sustain6_g6 | 0.943 | 0.944 | 2/4 ✓ | +1 (+0) ✓ | 0.790 (3127, 1.000) | 0.907 | 0.902 (3114) | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | rd_both_sustain6_g6 | 0.906 | 0.898 | 3/4 ✓ | -3 (+0) ✓ | 0.872 (3197, 1.000) | 0.886 | 0.866 (3047) | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | rd_both_sustain6_g6 | 0.463 | 0.488 | 2/4 ✗ | -3 (+0) ✓ | 0.905 (2036, 0.995) | 0.370 | 0.197 (2022) | OK | yes |
| Chopin__Polonaises__53__Chon08M | rd_both_sustain6_g6 | 0.831 | 0.786 | 3/4 ✓ | -4 (+0) ✓ | 0.885 (5061, 0.974) | 0.838 | 0.800 (4712) | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | rd_both_sustain6_g6 | 0.643 | 0.373 | 2/4 ✗ | -5 (+0) ✓ | 0.915 (2779, 0.984) | 0.481 | 0.214 (2286) | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | rd_both_sustain6_g6 | 0.443 | 0.335 | 2/4 ✗ | -1 (+0) ✓ | 0.882 (1571, 1.000) | 0.352 | 0.216 (1566) | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | rd_both_sustain6_g6 | 0.774 | 0.669 | 3/4 ✓ | -4 (+0) ✓ | 0.905 (3867, 0.982) | 0.546 | 0.379 (3938) | OK | yes |
| Schumann__Toccata__DupreeF13M | rd_both_sustain6_g6 | 0.782 | 0.740 | 2/4 ✓ | +0 (+0) ✓ | 0.895 (5614, 0.999) | 0.773 | 0.751 (5609) | OK | yes |
| Schumann__Toccata_repeat__WangY07M | rd_both_sustain6_g6 | 0.776 | 0.693 | 2/4 ✓ | +0 (+0) ✓ | 0.892 (7461, 0.999) | 0.767 | 0.666 (7459) | OK | yes |
| **mean** | **rd_both_sustain6_g6** | 0.742 | 0.627 | 6/10 | 10/10 | 0.885 (37721, 0.993) | 0.678 | 0.529 (36743) | 0 problems / 0 pieces | 10/10 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | rd_both_sustain6_g12 | 0.863 | 0.346 | 2/4 ✗ | -4 (+0) ✓ | 0.912 (3008, 0.999) | 0.863 | 0.295 (2990) | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | rd_both_sustain6_g12 | 0.943 | 0.944 | 2/4 ✓ | +1 (+0) ✓ | 0.790 (3127, 1.000) | 0.907 | 0.902 (3114) | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | rd_both_sustain6_g12 | 0.906 | 0.898 | 3/4 ✓ | -3 (+0) ✓ | 0.872 (3197, 1.000) | 0.886 | 0.866 (3047) | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | rd_both_sustain6_g12 | 0.463 | 0.488 | 2/4 ✗ | -3 (+0) ✓ | 0.905 (2036, 0.995) | 0.370 | 0.197 (2022) | OK | yes |
| Chopin__Polonaises__53__Chon08M | rd_both_sustain6_g12 | 0.831 | 0.786 | 3/4 ✓ | -4 (+0) ✓ | 0.885 (5061, 0.974) | 0.838 | 0.800 (4712) | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | rd_both_sustain6_g12 | 0.643 | 0.373 | 2/4 ✗ | -5 (+0) ✓ | 0.915 (2779, 0.984) | 0.481 | 0.214 (2286) | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | rd_both_sustain6_g12 | 0.443 | 0.335 | 2/4 ✗ | -1 (+0) ✓ | 0.882 (1571, 1.000) | 0.352 | 0.216 (1566) | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | rd_both_sustain6_g12 | 0.774 | 0.669 | 3/4 ✓ | -4 (+0) ✓ | 0.905 (3867, 0.982) | 0.546 | 0.379 (3938) | OK | yes |
| Schumann__Toccata__DupreeF13M | rd_both_sustain6_g12 | 0.782 | 0.740 | 2/4 ✓ | +0 (+0) ✓ | 0.895 (5614, 0.999) | 0.773 | 0.751 (5609) | OK | yes |
| Schumann__Toccata_repeat__WangY07M | rd_both_sustain6_g12 | 0.776 | 0.693 | 2/4 ✓ | +0 (+0) ✓ | 0.892 (7461, 0.999) | 0.767 | 0.666 (7459) | OK | yes |
| **mean** | **rd_both_sustain6_g12** | 0.742 | 0.627 | 6/10 | 10/10 | 0.885 (37721, 0.993) | 0.678 | 0.529 (36743) | 0 problems / 0 pieces | 10/10 |

## Key profiles (estimated fifths from this tier's input notes, independent of beats)

| Piece | annotated | krumhansl | temperley | aarden | bellman |
|---|---|---|---|---|---|
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | -4 | -4 ✓ | -4 ✓ | -4 ✓ | -4 ✓ |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | +1 | +2 ✗ | +1 ✓ | +1 ✓ | +1 ✓ |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | -3 | -3 ✓ | -3 ✓ | -4 ✗ | -4 ✗ |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | -3 | -3 ✓ | -3 ✓ | -3 ✓ | -3 ✓ |
| Chopin__Polonaises__53__Chon08M | -4 | -4 ✓ | -4 ✓ | -4 ✓ | -4 ✓ |
| Liszt__Concert_Etude_S145__1__Kleisen06M | -5 | -5 ✓ | -5 ✓ | -5 ✓ | -5 ✓ |
| Liszt__Transcendental_Etudes__3__Huang14M | -1 | -1 ✓ | -1 ✓ | -1 ✓ | -1 ✓ |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | -4 | -4 ✓ | -4 ✓ | -4 ✓ | -4 ✓ |
| Schumann__Toccata__DupreeF13M | +0 | +0 ✓ | +0 ✓ | +0 ✓ | +0 ✓ |
| Schumann__Toccata_repeat__WangY07M | +0 | +1 ✗ | +0 ✓ | +0 ✓ | +0 ✓ |
| **exact matches** | | **8/10** | **10/10** | **9/10** | **9/10** |

Off-grid reference notes (excluded from sub-beat / bar-pos accuracy): Beethoven 22, Beethoven 13, Beethoven 150, Beethoven 24, Chopin 486, Liszt 538, Liszt 5, Schubert 0, Schumann 10, Schumann 13.

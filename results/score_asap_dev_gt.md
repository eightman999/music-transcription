# Score writing on asap_dev (tier: gt)
Input notes: ground-truth performance. Label coverage (labelled / input): Beethoven 96.6%, Beethoven 97.8%, Beethoven 98.3%, Beethoven 97.4%, Chopin 86.1%, Liszt 88.2%, Liszt 83.6%, Schubert 94.3%, Schumann 93.8%, Schumann 94.2%.
Mean rows are macro means over pieces. 'ours_audio_final0' is trained on the pieces that have a fold (optimistic reference, not for decisions). Time sig / key: method value, ✓ = equals annotation, key as fifths (difference to annotation).

## ベースライン

| Piece | Method | beat F1 | downbeat F1 | time sig | key | hand acc (n, coverage) | sub-beat acc | bar-pos acc (n) | checks | MuseScore loads |
|---|---|---|---|---|---|---|---|---|---|---|
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | fixed | 0.267 | 0.067 | 4/4 ✗ | +0 (+4) ✗ | 0.891 (3087, 1.000) | 0.257 | 0.056 (3065) | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | fixed | 0.306 | 0.073 | 4/4 ✗ | +0 (-1) ✗ | 0.782 (3179, 0.996) | 0.241 | 0.049 (3180) | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | fixed | 0.282 | 0.084 | 4/4 ✗ | +0 (+3) ✗ | 0.807 (3202, 0.999) | 0.241 | 0.062 (3055) | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | fixed | 0.344 | 0.100 | 4/4 ✗ | +0 (+3) ✗ | 0.827 (2057, 1.000) | 0.242 | 0.055 (2033) | OK | yes |
| Chopin__Polonaises__53__Chon08M | fixed | 0.246 | 0.076 | 4/4 ✗ | +0 (+4) ✗ | 0.825 (5370, 0.994) | 0.247 | 0.060 (4894) | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | fixed | 0.305 | 0.059 | 4/4 ✓ | +0 (+5) ✗ | 0.795 (2903, 0.998) | 0.202 | 0.036 (2349) | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | fixed | 0.127 | 0.046 | 4/4 ✗ | +0 (+1) ✗ | 0.838 (1598, 1.000) | 0.099 | 0.041 (1593) | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | fixed | 0.303 | 0.105 | 4/4 ✗ | +0 (+4) ✗ | 0.895 (4022, 0.996) | 0.270 | 0.074 (4039) | OK | yes |
| Schumann__Toccata__DupreeF13M | fixed | 0.282 | 0.098 | 4/4 ✗ | +0 (+0) ✓ | 0.818 (5776, 0.997) | 0.253 | 0.057 (5783) | OK | yes |
| Schumann__Toccata_repeat__WangY07M | fixed | 0.277 | 0.097 | 4/4 ✗ | +0 (+0) ✓ | 0.816 (7770, 0.998) | 0.252 | 0.075 (7775) | OK | yes |
| **mean** | **fixed** | 0.274 | 0.081 | 1/10 | 2/10 | 0.829 (38964, 0.998) | 0.231 | 0.057 (37766) | 0 problems / 0 pieces | 10/10 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | musescore | 0.543 | 0.298 | 3/4 ✗ | -4 (+0) ✓ | 0.659 (3087, 1.000) | 0.332 | 0.177 (3065) | OK (parses, bar-sum 0) | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | musescore | 0.476 | 0.182 | 3/4 ✗ | +2 (+1) ✗ | 0.766 (3193, 1.000) | 0.392 | 0.133 (3180) | OK (parses, bar-sum 0) | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | musescore | 0.597 | 0.264 | 3/4 ✓ | -3 (+0) ✓ | 0.844 (3206, 1.000) | 0.541 | 0.200 (3055) | OK (parses, bar-sum 0) | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | musescore | 0.468 | 0.292 | 3/4 ✓ | -3 (+0) ✓ | 0.800 (2057, 1.000) | 0.331 | 0.102 (2033) | OK (parses, bar-sum 0) | yes |
| Chopin__Polonaises__53__Chon08M | musescore | 0.429 | 0.138 | 3/4 ✓ | -4 (+0) ✓ | 0.850 (5404, 1.000) | 0.286 | 0.095 (4894) | OK (parses, bar-sum 0) | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | musescore | 0.392 | 0.075 | 4/4 ✓ | +3 (+8) ✗ | 0.747 (2908, 1.000) | 0.217 | 0.053 (2349) | OK (parses, bar-sum 0) | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | musescore | 0.398 | 0.176 | 4/4 ✗ | -1 (+0) ✓ | 0.702 (1598, 1.000) | 0.328 | 0.072 (1593) | OK (parses, bar-sum 0) | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | musescore | 0.825 | 0.401 | 3/4 ✓ | +5 (+9) ✗ | 0.844 (4038, 1.000) | 0.687 | 0.325 (4039) | OK (parses, bar-sum 0) | yes |
| Schumann__Toccata__DupreeF13M | musescore | 0.314 | 0.132 | 3/4 ✗ | +0 (+0) ✓ | 0.859 (5793, 1.000) | 0.138 | 0.054 (5783) | OK (parses, bar-sum 0) | yes |
| Schumann__Toccata_repeat__WangY07M | musescore | 0.310 | 0.121 | 3/4 ✗ | +0 (+0) ✓ | 0.852 (7788, 1.000) | 0.140 | 0.049 (7775) | OK (parses, bar-sum 0) | yes |
| **mean** | **musescore** | 0.475 | 0.208 | 5/10 | 7/10 | 0.792 (39072, 1.000) | 0.339 | 0.126 (37766) | bar-sum problems 0 | 10/10 |

## 提案手法

| Piece | Method | beat F1 | downbeat F1 | time sig | key | hand acc (n, coverage) | sub-beat acc | bar-pos acc (n) | checks | MuseScore loads |
|---|---|---|---|---|---|---|---|---|---|---|
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | ours_midi | 0.301 | 0.106 | 3/4 ✗ | -4 (+0) ✓ | 0.914 (3079, 0.997) | 0.277 | 0.086 (3065) | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | ours_midi | 0.426 | 0.159 | 4/4 ✗ | +2 (+1) ✗ | 0.795 (3192, 1.000) | 0.357 | 0.105 (3180) | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | ours_midi | 0.518 | 0.156 | 3/4 ✓ | -3 (+0) ✓ | 0.868 (3205, 1.000) | 0.487 | 0.149 (3055) | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | ours_midi | 0.413 | 0.114 | 4/4 ✗ | -3 (+0) ✓ | 0.903 (2057, 1.000) | 0.300 | 0.078 (2033) | OK | yes |
| Chopin__Polonaises__53__Chon08M | ours_midi | 0.233 | 0.073 | 3/4 ✓ | -4 (+0) ✓ | 0.888 (5245, 0.971) | 0.233 | 0.062 (4894) | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | ours_midi | 0.206 | 0.041 | 4/4 ✓ | -5 (+0) ✓ | 0.907 (2904, 0.999) | 0.159 | 0.039 (2349) | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | ours_midi | 0.218 | 0.042 | 4/4 ✗ | -1 (+0) ✓ | 0.877 (1594, 0.997) | 0.173 | 0.036 (1593) | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | ours_midi | 0.408 | 0.107 | 4/4 ✗ | -4 (+0) ✓ | 0.908 (4032, 0.998) | 0.348 | 0.093 (4039) | OK | yes |
| Schumann__Toccata__DupreeF13M | ours_midi | 0.362 | 0.171 | 4/4 ✗ | +0 (+0) ✓ | 0.893 (5790, 0.999) | 0.383 | 0.144 (5783) | OK | yes |
| Schumann__Toccata_repeat__WangY07M | ours_midi | 0.268 | 0.101 | 4/4 ✗ | +1 (+1) ✗ | 0.891 (7784, 0.999) | 0.236 | 0.068 (7775) | OK | yes |
| **mean** | **ours_midi** | 0.335 | 0.107 | 3/10 | 8/10 | 0.884 (38882, 0.996) | 0.295 | 0.086 (37766) | 0 problems / 0 pieces | 10/10 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | ours_audio (fold5) | 0.901 | 0.394 | 2/4 ✗ | -4 (+0) ✓ | 0.914 (3080, 0.998) | 0.850 | 0.286 (3065) | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | ours_audio (fold6) | 0.931 | 0.580 | 2/4 ✓ | +2 (+1) ✗ | 0.795 (3189, 0.999) | 0.876 | 0.533 (3180) | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | ours_audio (fold3) | 0.891 | 0.477 | 3/4 ✓ | -3 (+0) ✓ | 0.868 (3188, 0.994) | 0.857 | 0.458 (3055) | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | ours_audio (fold6) | 0.630 | 0.517 | 2/4 ✗ | -3 (+0) ✓ | 0.904 (2052, 0.998) | 0.487 | 0.210 (2033) | OK | yes |
| Chopin__Polonaises__53__Chon08M | ours_audio (final0) [分割表に無し (final0 使用)] | 0.816 | 0.419 | 3/4 ✓ | -4 (+0) ✓ | 0.888 (5250, 0.972) | 0.836 | 0.456 (4894) | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | ours_audio (fold4) | 0.692 | 0.266 | 2/4 ✗ | -5 (+0) ✓ | 0.911 (2873, 0.988) | 0.476 | 0.117 (2349) | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | ours_audio (fold7) | 0.657 | 0.299 | 2/4 ✗ | -1 (+0) ✓ | 0.877 (1592, 0.996) | 0.446 | 0.210 (1593) | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | ours_audio (fold1) | 0.841 | 0.406 | 3/4 ✓ | -4 (+0) ✓ | 0.910 (3881, 0.961) | 0.673 | 0.286 (4039) | OK | yes |
| Schumann__Toccata__DupreeF13M | ours_audio (fold5) | 0.728 | 0.433 | 2/4 ✓ | +0 (+0) ✓ | 0.893 (5787, 0.999) | 0.675 | 0.473 (5783) | OK | yes |
| Schumann__Toccata_repeat__WangY07M | ours_audio (fold5) | 0.701 | 0.391 | 2/4 ✓ | +1 (+1) ✗ | 0.891 (7783, 0.999) | 0.562 | 0.263 (7775) | OK | yes |
| **mean** | **ours_audio** | 0.779 | 0.418 | 6/10 | 8/10 | 0.885 (38675, 0.990) | 0.674 | 0.329 (37766) | 0 problems / 0 pieces | 10/10 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | ours_audio_anchored (fold5) | 0.676 | 0.455 | 2/4 ✗ | -4 (+0) ✓ | 0.913 (3080, 0.998) | 0.629 | 0.250 (3065) | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | ours_audio_anchored (fold6) | 0.930 | 0.929 | 2/4 ✓ | +2 (+1) ✗ | 0.795 (3193, 1.000) | 0.878 | 0.863 (3180) | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | ours_audio_anchored (fold3) | 0.735 | 0.768 | 3/4 ✓ | -3 (+0) ✓ | 0.868 (3200, 0.998) | 0.754 | 0.677 (3055) | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | ours_audio_anchored (fold6) | 0.538 | 0.619 | 2/4 ✗ | -3 (+0) ✓ | 0.904 (2052, 0.998) | 0.418 | 0.258 (2033) | OK | yes |
| Chopin__Polonaises__53__Chon08M | ours_audio_anchored (final0) [分割表に無し (final0 使用)] | 0.625 | 0.640 | 3/4 ✓ | -4 (+0) ✓ | 0.888 (5310, 0.983) | 0.657 | 0.533 (4894) | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | ours_audio_anchored (fold4) | 0.611 | 0.383 | 2/4 ✗ | -5 (+0) ✓ | 0.907 (2897, 0.996) | 0.440 | 0.182 (2349) | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | ours_audio_anchored (fold7) | 0.540 | 0.388 | 2/4 ✗ | -1 (+0) ✓ | 0.877 (1596, 0.999) | 0.394 | 0.211 (1593) | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | ours_audio_anchored (fold1) | 0.716 | 0.741 | 3/4 ✓ | -4 (+0) ✓ | 0.908 (3948, 0.977) | 0.574 | 0.444 (4039) | OK | yes |
| Schumann__Toccata__DupreeF13M | ours_audio_anchored (fold5) | 0.670 | 0.640 | 2/4 ✓ | +0 (+0) ✓ | 0.893 (5790, 0.999) | 0.622 | 0.551 (5783) | OK | yes |
| Schumann__Toccata_repeat__WangY07M | ours_audio_anchored (fold5) | 0.640 | 0.572 | 2/4 ✓ | +1 (+1) ✗ | 0.891 (7786, 1.000) | 0.471 | 0.343 (7775) | OK | yes |
| **mean** | **ours_audio_anchored** | 0.668 | 0.614 | 6/10 | 8/10 | 0.884 (38852, 0.995) | 0.584 | 0.431 (37766) | 0 problems / 0 pieces | 10/10 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | ours_default (fold5) | 0.863 | 0.346 | 2/4 ✗ | -4 (+0) ✓ | 0.913 (3081, 0.998) | 0.856 | 0.291 (3065) | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | ours_default (fold6) | 0.943 | 0.944 | 2/4 ✓ | +1 (+0) ✓ | 0.795 (3193, 1.000) | 0.898 | 0.893 (3180) | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | ours_default (fold3) | 0.906 | 0.898 | 3/4 ✓ | -3 (+0) ✓ | 0.868 (3206, 1.000) | 0.884 | 0.865 (3055) | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | ours_default (fold6) | 0.463 | 0.488 | 2/4 ✗ | -3 (+0) ✓ | 0.904 (2047, 0.995) | 0.371 | 0.199 (2033) | OK | yes |
| Chopin__Polonaises__53__Chon08M | ours_default (final0) [分割表に無し (final0 使用)] | 0.831 | 0.786 | 3/4 ✓ | -4 (+0) ✓ | 0.888 (5261, 0.974) | 0.837 | 0.801 (4894) | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | ours_default (fold4) | 0.643 | 0.373 | 2/4 ✗ | -5 (+0) ✓ | 0.910 (2856, 0.982) | 0.472 | 0.209 (2349) | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | ours_default (fold7) | 0.443 | 0.335 | 2/4 ✗ | -1 (+0) ✓ | 0.877 (1595, 0.998) | 0.348 | 0.214 (1593) | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | ours_default (fold1) | 0.774 | 0.669 | 3/4 ✓ | -4 (+0) ✓ | 0.907 (3960, 0.980) | 0.540 | 0.371 (4039) | OK | yes |
| Schumann__Toccata__DupreeF13M | ours_default (fold5) | 0.782 | 0.740 | 2/4 ✓ | +0 (+0) ✓ | 0.893 (5787, 0.999) | 0.775 | 0.754 (5783) | OK | yes |
| Schumann__Toccata_repeat__WangY07M | ours_default (fold5) | 0.776 | 0.693 | 2/4 ✓ | +0 (+0) ✓ | 0.891 (7774, 0.998) | 0.768 | 0.667 (7775) | OK | yes |
| **mean** | **ours_default** | 0.742 | 0.627 | 6/10 | 10/10 | 0.884 (38760, 0.992) | 0.675 | 0.526 (37766) | 0 problems / 0 pieces | 10/10 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | ours_audio_final0 (参考: 学習データを含む) | 0.995 | 0.382 | 3/4 ✗ | -4 (+0) ✓ | 0.913 (3081, 0.998) | 0.963 | 0.309 (3065) | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | ours_audio_final0 (参考: 学習データを含む) | 0.988 | 0.575 | 2/4 ✓ | +2 (+1) ✗ | 0.795 (3193, 1.000) | 0.934 | 0.510 (3180) | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | ours_audio_final0 (参考: 学習データを含む) | 0.977 | 0.611 | 3/4 ✓ | -3 (+0) ✓ | 0.868 (3206, 1.000) | 0.945 | 0.531 (3055) | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | ours_audio_final0 (参考: 学習データを含む) | 0.941 | 0.438 | 3/4 ✓ | -3 (+0) ✓ | 0.903 (2057, 1.000) | 0.859 | 0.447 (2033) | OK | yes |
| Chopin__Polonaises__53__Chon08M | ours_audio_final0 (参考: 学習データを含む) [分割表に無し (final0 使用)] | 0.816 | 0.419 | 3/4 ✓ | -4 (+0) ✓ | 0.888 (5250, 0.972) | 0.836 | 0.456 (4894) | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | ours_audio_final0 (参考: 学習データを含む) | 0.761 | 0.431 | 2/4 ✗ | -5 (+0) ✓ | 0.907 (2897, 0.996) | 0.544 | 0.239 (2349) | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | ours_audio_final0 (参考: 学習データを含む) | 0.780 | 0.469 | 2/4 ✗ | -1 (+0) ✓ | 0.877 (1587, 0.993) | 0.568 | 0.303 (1593) | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | ours_audio_final0 (参考: 学習データを含む) | 0.946 | 0.446 | 3/4 ✓ | -4 (+0) ✓ | 0.909 (4025, 0.997) | 0.912 | 0.418 (4039) | OK | yes |
| Schumann__Toccata__DupreeF13M | ours_audio_final0 (参考: 学習データを含む) | 0.853 | 0.510 | 2/4 ✓ | +0 (+0) ✓ | 0.893 (5784, 0.998) | 0.818 | 0.503 (5783) | OK | yes |
| Schumann__Toccata_repeat__WangY07M | ours_audio_final0 (参考: 学習データを含む) | 0.886 | 0.527 | 2/4 ✓ | +1 (+1) ✗ | 0.891 (7782, 0.999) | 0.896 | 0.534 (7775) | OK | yes |
| **mean** | **ours_audio_final0 (参考: 学習データを含む)** | 0.894 | 0.481 | 7/10 | 8/10 | 0.884 (38862, 0.995) | 0.828 | 0.425 (37766) | 0 problems / 0 pieces | 10/10 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | ours_audio_final0_anchored (参考: 学習データを含む) | 0.759 | 0.825 | 3/4 ✗ | -4 (+0) ✓ | 0.913 (3082, 0.998) | 0.833 | 0.749 (3065) | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | ours_audio_final0_anchored (参考: 学習データを含む) | 0.983 | 0.988 | 2/4 ✓ | +2 (+1) ✗ | 0.795 (3193, 1.000) | 0.926 | 0.924 (3180) | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | ours_audio_final0_anchored (参考: 学習データを含む) | 0.947 | 0.964 | 3/4 ✓ | -3 (+0) ✓ | 0.868 (3206, 1.000) | 0.920 | 0.906 (3055) | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | ours_audio_final0_anchored (参考: 学習データを含む) | 0.902 | 0.896 | 3/4 ✓ | -3 (+0) ✓ | 0.903 (2057, 1.000) | 0.835 | 0.809 (2033) | OK | yes |
| Chopin__Polonaises__53__Chon08M | ours_audio_final0_anchored (参考: 学習データを含む) [分割表に無し (final0 使用)] | 0.625 | 0.640 | 3/4 ✓ | -4 (+0) ✓ | 0.888 (5310, 0.983) | 0.657 | 0.533 (4894) | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | ours_audio_final0_anchored (参考: 学習データを含む) | 0.698 | 0.450 | 2/4 ✗ | -5 (+0) ✓ | 0.907 (2900, 0.997) | 0.521 | 0.238 (2349) | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | ours_audio_final0_anchored (参考: 学習データを含む) | 0.593 | 0.605 | 2/4 ✗ | -1 (+0) ✓ | 0.877 (1594, 0.997) | 0.449 | 0.320 (1593) | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | ours_audio_final0_anchored (参考: 学習データを含む) | 0.899 | 0.950 | 3/4 ✓ | -4 (+0) ✓ | 0.908 (4029, 0.998) | 0.868 | 0.860 (4039) | OK | yes |
| Schumann__Toccata__DupreeF13M | ours_audio_final0_anchored (参考: 学習データを含む) | 0.798 | 0.809 | 2/4 ✓ | +0 (+0) ✓ | 0.893 (5787, 0.999) | 0.801 | 0.783 (5783) | OK | yes |
| Schumann__Toccata_repeat__WangY07M | ours_audio_final0_anchored (参考: 学習データを含む) | 0.854 | 0.853 | 2/4 ✓ | +1 (+1) ✗ | 0.891 (7782, 0.999) | 0.884 | 0.875 (7775) | OK | yes |
| **mean** | **ours_audio_final0_anchored (参考: 学習データを含む)** | 0.806 | 0.798 | 7/10 | 8/10 | 0.884 (38940, 0.997) | 0.769 | 0.700 (37766) | 0 problems / 0 pieces | 10/10 |

## 拍の後処理の変種 (stage 5c / 5d)

| Piece | Method | beat F1 | downbeat F1 | time sig | key | hand acc (n, coverage) | sub-beat acc | bar-pos acc (n) | checks | MuseScore loads |
|---|---|---|---|---|---|---|---|---|---|---|
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | bt_none_global | 0.901 | 0.394 | 2/4 ✗ | -4 (+0) ✓ | 0.914 (3080, 0.998) | 0.850 | 0.286 (3065) | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | bt_none_global | 0.931 | 0.580 | 2/4 ✓ | +1 (+0) ✓ | 0.795 (3189, 0.999) | 0.876 | 0.533 (3180) | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | bt_none_global | 0.891 | 0.477 | 3/4 ✓ | -3 (+0) ✓ | 0.868 (3188, 0.994) | 0.857 | 0.458 (3055) | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | bt_none_global | 0.630 | 0.517 | 2/4 ✗ | -3 (+0) ✓ | 0.904 (2052, 0.998) | 0.487 | 0.210 (2033) | OK | yes |
| Chopin__Polonaises__53__Chon08M | bt_none_global | 0.816 | 0.419 | 3/4 ✓ | -4 (+0) ✓ | 0.888 (5250, 0.972) | 0.836 | 0.456 (4894) | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | bt_none_global | 0.692 | 0.266 | 2/4 ✗ | -5 (+0) ✓ | 0.911 (2873, 0.988) | 0.476 | 0.117 (2349) | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | bt_none_global | 0.657 | 0.299 | 2/4 ✗ | -1 (+0) ✓ | 0.877 (1592, 0.996) | 0.446 | 0.210 (1593) | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | bt_none_global | 0.841 | 0.406 | 3/4 ✓ | -4 (+0) ✓ | 0.910 (3881, 0.961) | 0.673 | 0.286 (4039) | OK | yes |
| Schumann__Toccata__DupreeF13M | bt_none_global | 0.728 | 0.433 | 2/4 ✓ | +0 (+0) ✓ | 0.893 (5787, 0.999) | 0.675 | 0.473 (5783) | OK | yes |
| Schumann__Toccata_repeat__WangY07M | bt_none_global | 0.701 | 0.391 | 2/4 ✓ | +0 (+0) ✓ | 0.891 (7783, 0.999) | 0.562 | 0.263 (7775) | OK | yes |
| **mean** | **bt_none_global** | 0.779 | 0.418 | 6/10 | 10/10 | 0.885 (38675, 0.990) | 0.674 | 0.329 (37766) | 0 problems / 0 pieces | 10/10 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | bt_none_anchored | 0.676 | 0.455 | 2/4 ✗ | -4 (+0) ✓ | 0.913 (3080, 0.998) | 0.629 | 0.250 (3065) | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | bt_none_anchored | 0.930 | 0.929 | 2/4 ✓ | +1 (+0) ✓ | 0.795 (3193, 1.000) | 0.878 | 0.863 (3180) | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | bt_none_anchored | 0.735 | 0.768 | 3/4 ✓ | -3 (+0) ✓ | 0.868 (3200, 0.998) | 0.754 | 0.677 (3055) | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | bt_none_anchored | 0.538 | 0.619 | 2/4 ✗ | -3 (+0) ✓ | 0.904 (2052, 0.998) | 0.418 | 0.258 (2033) | OK | yes |
| Chopin__Polonaises__53__Chon08M | bt_none_anchored | 0.625 | 0.640 | 3/4 ✓ | -4 (+0) ✓ | 0.888 (5310, 0.983) | 0.657 | 0.533 (4894) | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | bt_none_anchored | 0.611 | 0.383 | 2/4 ✗ | -5 (+0) ✓ | 0.907 (2897, 0.996) | 0.440 | 0.182 (2349) | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | bt_none_anchored | 0.540 | 0.388 | 2/4 ✗ | -1 (+0) ✓ | 0.877 (1596, 0.999) | 0.394 | 0.211 (1593) | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | bt_none_anchored | 0.716 | 0.741 | 3/4 ✓ | -4 (+0) ✓ | 0.908 (3948, 0.977) | 0.574 | 0.444 (4039) | OK | yes |
| Schumann__Toccata__DupreeF13M | bt_none_anchored | 0.670 | 0.640 | 2/4 ✓ | +0 (+0) ✓ | 0.893 (5790, 0.999) | 0.622 | 0.551 (5783) | OK | yes |
| Schumann__Toccata_repeat__WangY07M | bt_none_anchored | 0.640 | 0.572 | 2/4 ✓ | +0 (+0) ✓ | 0.891 (7786, 1.000) | 0.471 | 0.343 (7775) | OK | yes |
| **mean** | **bt_none_anchored** | 0.668 | 0.614 | 6/10 | 10/10 | 0.884 (38852, 0.995) | 0.584 | 0.431 (37766) | 0 problems / 0 pieces | 10/10 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | bt_dedupe_anchored | 0.677 | 0.457 | 2/4 ✗ | -4 (+0) ✓ | 0.913 (3080, 0.998) | 0.627 | 0.249 (3065) | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | bt_dedupe_anchored | 0.934 | 0.937 | 2/4 ✓ | +1 (+0) ✓ | 0.795 (3193, 1.000) | 0.878 | 0.863 (3180) | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | bt_dedupe_anchored | 0.737 | 0.769 | 3/4 ✓ | -3 (+0) ✓ | 0.868 (3200, 0.998) | 0.755 | 0.679 (3055) | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | bt_dedupe_anchored | 0.529 | 0.644 | 2/4 ✗ | -3 (+0) ✓ | 0.904 (2053, 0.998) | 0.398 | 0.256 (2033) | OK | yes |
| Chopin__Polonaises__53__Chon08M | bt_dedupe_anchored | 0.635 | 0.655 | 3/4 ✓ | -4 (+0) ✓ | 0.888 (5310, 0.983) | 0.657 | 0.532 (4894) | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | bt_dedupe_anchored | 0.651 | 0.416 | 2/4 ✗ | -5 (+0) ✓ | 0.907 (2897, 0.996) | 0.449 | 0.189 (2349) | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | bt_dedupe_anchored | 0.549 | 0.376 | 2/4 ✗ | -1 (+0) ✓ | 0.877 (1596, 0.999) | 0.383 | 0.199 (1593) | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | bt_dedupe_anchored | 0.721 | 0.745 | 3/4 ✓ | -4 (+0) ✓ | 0.907 (3943, 0.976) | 0.577 | 0.446 (4039) | OK | yes |
| Schumann__Toccata__DupreeF13M | bt_dedupe_anchored | 0.685 | 0.658 | 2/4 ✓ | +0 (+0) ✓ | 0.892 (5785, 0.999) | 0.629 | 0.569 (5783) | OK | yes |
| Schumann__Toccata_repeat__WangY07M | bt_dedupe_anchored | 0.649 | 0.581 | 2/4 ✓ | +0 (+0) ✓ | 0.891 (7786, 1.000) | 0.471 | 0.343 (7775) | OK | yes |
| **mean** | **bt_dedupe_anchored** | 0.677 | 0.624 | 6/10 | 10/10 | 0.884 (38843, 0.995) | 0.582 | 0.432 (37766) | 0 problems / 0 pieces | 10/10 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | bt_unify_global | 0.916 | 0.363 | 2/4 ✗ | -4 (+0) ✓ | 0.914 (3079, 0.997) | 0.900 | 0.295 (3065) | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | bt_unify_global | 0.953 | 0.821 | 2/4 ✓ | +1 (+0) ✓ | 0.795 (3184, 0.997) | 0.860 | 0.717 (3180) | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | bt_unify_global | 0.901 | 0.365 | 3/4 ✓ | -3 (+0) ✓ | 0.868 (3201, 0.998) | 0.879 | 0.343 (3055) | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | bt_unify_global | 0.568 | 0.497 | 2/4 ✗ | -3 (+0) ✓ | 0.904 (2049, 0.996) | 0.451 | 0.195 (2033) | OK | yes |
| Chopin__Polonaises__53__Chon08M | bt_unify_global | 0.843 | 0.480 | 3/4 ✓ | -4 (+0) ✓ | 0.888 (5259, 0.973) | 0.848 | 0.500 (4894) | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | bt_unify_global | 0.716 | 0.346 | 2/4 ✗ | -5 (+0) ✓ | 0.910 (2884, 0.992) | 0.497 | 0.169 (2349) | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | bt_unify_global | 0.662 | 0.124 | 2/4 ✗ | -1 (+0) ✓ | 0.877 (1588, 0.994) | 0.457 | 0.082 (1593) | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | bt_unify_global | 0.814 | 0.310 | 3/4 ✓ | -4 (+0) ✓ | 0.910 (3908, 0.968) | 0.622 | 0.213 (4039) | OK | yes |
| Schumann__Toccata__DupreeF13M | bt_unify_global | 0.735 | 0.444 | 2/4 ✓ | +0 (+0) ✓ | 0.892 (5784, 0.998) | 0.690 | 0.398 (5783) | OK | yes |
| Schumann__Toccata_repeat__WangY07M | bt_unify_global | 0.717 | 0.338 | 2/4 ✓ | +0 (+0) ✓ | 0.891 (7786, 1.000) | 0.572 | 0.253 (7775) | OK | yes |
| **mean** | **bt_unify_global** | 0.782 | 0.409 | 6/10 | 10/10 | 0.885 (38722, 0.991) | 0.678 | 0.317 (37766) | 0 problems / 0 pieces | 10/10 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | bt_unify_anchored | 0.693 | 0.461 | 2/4 ✗ | -4 (+0) ✓ | 0.914 (3079, 0.997) | 0.647 | 0.256 (3065) | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | bt_unify_anchored | 0.963 | 0.967 | 2/4 ✓ | +1 (+0) ✓ | 0.795 (3193, 1.000) | 0.904 | 0.898 (3180) | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | bt_unify_anchored | 0.735 | 0.770 | 3/4 ✓ | -3 (+0) ✓ | 0.868 (3206, 1.000) | 0.749 | 0.672 (3055) | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | bt_unify_anchored | 0.494 | 0.600 | 2/4 ✗ | -3 (+0) ✓ | 0.903 (2051, 0.997) | 0.386 | 0.237 (2033) | OK | yes |
| Chopin__Polonaises__53__Chon08M | bt_unify_anchored | 0.625 | 0.646 | 3/4 ✓ | -4 (+0) ✓ | 0.888 (5306, 0.982) | 0.637 | 0.511 (4894) | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | bt_unify_anchored | 0.673 | 0.433 | 2/4 ✗ | -5 (+0) ✓ | 0.907 (2900, 0.997) | 0.473 | 0.207 (2349) | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | bt_unify_anchored | 0.525 | 0.374 | 2/4 ✗ | -1 (+0) ✓ | 0.877 (1597, 0.999) | 0.370 | 0.193 (1593) | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | bt_unify_anchored | 0.714 | 0.731 | 3/4 ✓ | -4 (+0) ✓ | 0.908 (3979, 0.985) | 0.550 | 0.412 (4039) | OK | yes |
| Schumann__Toccata__DupreeF13M | bt_unify_anchored | 0.685 | 0.663 | 2/4 ✓ | +0 (+0) ✓ | 0.892 (5784, 0.998) | 0.640 | 0.579 (5783) | OK | yes |
| Schumann__Toccata_repeat__WangY07M | bt_unify_anchored | 0.665 | 0.598 | 2/4 ✓ | +0 (+0) ✓ | 0.891 (7786, 1.000) | 0.487 | 0.364 (7775) | OK | yes |
| **mean** | **bt_unify_anchored** | 0.677 | 0.624 | 6/10 | 10/10 | 0.884 (38881, 0.996) | 0.584 | 0.433 (37766) | 0 problems / 0 pieces | 10/10 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | dbn_none_global | 0.863 | 0.718 | 3/4 ✗ | -4 (+0) ✓ | 0.913 (3081, 0.998) | 0.856 | 0.758 (3065) | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | dbn_none_global | 0.943 | 0.628 | 4/4 ✗ | +1 (+0) ✓ | 0.795 (3193, 1.000) | 0.898 | 0.417 (3180) | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | dbn_none_global | 0.906 | 0.898 | 3/4 ✓ | -3 (+0) ✓ | 0.868 (3206, 1.000) | 0.884 | 0.865 (3055) | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | dbn_none_global | 0.463 | 0.325 | 4/4 ✗ | -3 (+0) ✓ | 0.904 (2047, 0.995) | 0.371 | 0.107 (2033) | OK | yes |
| Chopin__Polonaises__53__Chon08M | dbn_none_global | 0.831 | 0.786 | 3/4 ✓ | -4 (+0) ✓ | 0.888 (5261, 0.974) | 0.837 | 0.801 (4894) | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | dbn_none_global | 0.643 | 0.505 | 4/4 ✓ | -5 (+0) ✓ | 0.910 (2856, 0.982) | 0.472 | 0.345 (2349) | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | dbn_none_global | 0.443 | 0.094 | 4/4 ✗ | -1 (+0) ✓ | 0.877 (1595, 0.998) | 0.348 | 0.095 (1593) | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | dbn_none_global | 0.774 | 0.669 | 3/4 ✓ | -4 (+0) ✓ | 0.907 (3960, 0.980) | 0.540 | 0.371 (4039) | OK | yes |
| Schumann__Toccata__DupreeF13M | dbn_none_global | 0.782 | 0.507 | 4/4 ✗ | +0 (+0) ✓ | 0.893 (5787, 0.999) | 0.775 | 0.381 (5783) | OK | yes |
| Schumann__Toccata_repeat__WangY07M | dbn_none_global | 0.776 | 0.468 | 4/4 ✗ | +0 (+0) ✓ | 0.891 (7774, 0.998) | 0.768 | 0.325 (7775) | OK | yes |
| **mean** | **dbn_none_global** | 0.742 | 0.560 | 4/10 | 10/10 | 0.884 (38760, 0.992) | 0.675 | 0.446 (37766) | 0 problems / 0 pieces | 10/10 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | dbn_none_anchored | 0.863 | 0.718 | 3/4 ✗ | -4 (+0) ✓ | 0.913 (3081, 0.998) | 0.856 | 0.758 (3065) | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | dbn_none_anchored | 0.943 | 0.628 | 4/4 ✗ | +1 (+0) ✓ | 0.795 (3193, 1.000) | 0.898 | 0.417 (3180) | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | dbn_none_anchored | 0.906 | 0.898 | 3/4 ✓ | -3 (+0) ✓ | 0.868 (3206, 1.000) | 0.884 | 0.865 (3055) | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | dbn_none_anchored | 0.463 | 0.325 | 4/4 ✗ | -3 (+0) ✓ | 0.904 (2047, 0.995) | 0.371 | 0.107 (2033) | OK | yes |
| Chopin__Polonaises__53__Chon08M | dbn_none_anchored | 0.831 | 0.786 | 3/4 ✓ | -4 (+0) ✓ | 0.888 (5261, 0.974) | 0.837 | 0.801 (4894) | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | dbn_none_anchored | 0.643 | 0.505 | 4/4 ✓ | -5 (+0) ✓ | 0.910 (2856, 0.982) | 0.472 | 0.345 (2349) | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | dbn_none_anchored | 0.443 | 0.094 | 4/4 ✗ | -1 (+0) ✓ | 0.877 (1595, 0.998) | 0.348 | 0.095 (1593) | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | dbn_none_anchored | 0.774 | 0.669 | 3/4 ✓ | -4 (+0) ✓ | 0.907 (3960, 0.980) | 0.540 | 0.371 (4039) | OK | yes |
| Schumann__Toccata__DupreeF13M | dbn_none_anchored | 0.782 | 0.507 | 4/4 ✗ | +0 (+0) ✓ | 0.893 (5787, 0.999) | 0.775 | 0.381 (5783) | OK | yes |
| Schumann__Toccata_repeat__WangY07M | dbn_none_anchored | 0.776 | 0.468 | 4/4 ✗ | +0 (+0) ✓ | 0.891 (7774, 0.998) | 0.768 | 0.325 (7775) | OK | yes |
| **mean** | **dbn_none_anchored** | 0.742 | 0.560 | 4/10 | 10/10 | 0.884 (38760, 0.992) | 0.675 | 0.446 (37766) | 0 problems / 0 pieces | 10/10 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | dbn_dedupe_anchored | 0.863 | 0.718 | 3/4 ✗ | -4 (+0) ✓ | 0.913 (3081, 0.998) | 0.856 | 0.758 (3065) | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | dbn_dedupe_anchored | 0.943 | 0.628 | 4/4 ✗ | +1 (+0) ✓ | 0.795 (3193, 1.000) | 0.898 | 0.417 (3180) | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | dbn_dedupe_anchored | 0.906 | 0.898 | 3/4 ✓ | -3 (+0) ✓ | 0.868 (3206, 1.000) | 0.884 | 0.865 (3055) | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | dbn_dedupe_anchored | 0.463 | 0.325 | 4/4 ✗ | -3 (+0) ✓ | 0.904 (2047, 0.995) | 0.371 | 0.107 (2033) | OK | yes |
| Chopin__Polonaises__53__Chon08M | dbn_dedupe_anchored | 0.831 | 0.786 | 3/4 ✓ | -4 (+0) ✓ | 0.888 (5261, 0.974) | 0.837 | 0.801 (4894) | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | dbn_dedupe_anchored | 0.643 | 0.505 | 4/4 ✓ | -5 (+0) ✓ | 0.910 (2856, 0.982) | 0.472 | 0.345 (2349) | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | dbn_dedupe_anchored | 0.443 | 0.094 | 4/4 ✗ | -1 (+0) ✓ | 0.877 (1595, 0.998) | 0.348 | 0.095 (1593) | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | dbn_dedupe_anchored | 0.774 | 0.669 | 3/4 ✓ | -4 (+0) ✓ | 0.907 (3960, 0.980) | 0.540 | 0.371 (4039) | OK | yes |
| Schumann__Toccata__DupreeF13M | dbn_dedupe_anchored | 0.782 | 0.507 | 4/4 ✗ | +0 (+0) ✓ | 0.893 (5787, 0.999) | 0.775 | 0.381 (5783) | OK | yes |
| Schumann__Toccata_repeat__WangY07M | dbn_dedupe_anchored | 0.776 | 0.468 | 4/4 ✗ | +0 (+0) ✓ | 0.891 (7774, 0.998) | 0.768 | 0.325 (7775) | OK | yes |
| **mean** | **dbn_dedupe_anchored** | 0.742 | 0.560 | 4/10 | 10/10 | 0.884 (38760, 0.992) | 0.675 | 0.446 (37766) | 0 problems / 0 pieces | 10/10 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | hyb_anchored | 0.655 | 0.433 | 2/4 ✗ | -4 (+0) ✓ | 0.913 (3080, 0.998) | 0.608 | 0.237 (3065) | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | hyb_anchored | 0.942 | 0.942 | 2/4 ✓ | +1 (+0) ✓ | 0.795 (3193, 1.000) | 0.900 | 0.895 (3180) | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | hyb_anchored | 0.736 | 0.772 | 3/4 ✓ | -3 (+0) ✓ | 0.868 (3205, 1.000) | 0.744 | 0.686 (3055) | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | hyb_anchored | 0.439 | 0.541 | 2/4 ✗ | -3 (+0) ✓ | 0.903 (2050, 0.997) | 0.368 | 0.212 (2033) | OK | yes |
| Chopin__Polonaises__53__Chon08M | hyb_anchored | 0.640 | 0.651 | 3/4 ✓ | -4 (+0) ✓ | 0.888 (5295, 0.980) | 0.635 | 0.522 (4894) | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | hyb_anchored | 0.605 | 0.367 | 2/4 ✗ | -5 (+0) ✓ | 0.908 (2869, 0.987) | 0.435 | 0.196 (2349) | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | hyb_anchored | 0.404 | 0.362 | 2/4 ✗ | -1 (+0) ✓ | 0.877 (1595, 0.998) | 0.324 | 0.208 (1593) | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | hyb_anchored | 0.739 | 0.704 | 3/4 ✓ | -4 (+0) ✓ | 0.907 (3959, 0.980) | 0.513 | 0.380 (4039) | OK | yes |
| Schumann__Toccata__DupreeF13M | hyb_anchored | 0.731 | 0.697 | 2/4 ✓ | +0 (+0) ✓ | 0.893 (5787, 0.999) | 0.729 | 0.685 (5783) | OK | yes |
| Schumann__Toccata_repeat__WangY07M | hyb_anchored | 0.720 | 0.645 | 2/4 ✓ | +0 (+0) ✓ | 0.891 (7776, 0.998) | 0.684 | 0.577 (7775) | OK | yes |
| **mean** | **hyb_anchored** | 0.661 | 0.612 | 6/10 | 10/10 | 0.884 (38809, 0.994) | 0.594 | 0.460 (37766) | 0 problems / 0 pieces | 10/10 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | hyb_global | 0.863 | 0.346 | 2/4 ✗ | -4 (+0) ✓ | 0.913 (3081, 0.998) | 0.856 | 0.291 (3065) | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | hyb_global | 0.943 | 0.944 | 2/4 ✓ | +1 (+0) ✓ | 0.795 (3193, 1.000) | 0.898 | 0.893 (3180) | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | hyb_global | 0.906 | 0.898 | 3/4 ✓ | -3 (+0) ✓ | 0.868 (3206, 1.000) | 0.884 | 0.865 (3055) | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | hyb_global | 0.463 | 0.488 | 2/4 ✗ | -3 (+0) ✓ | 0.904 (2047, 0.995) | 0.371 | 0.199 (2033) | OK | yes |
| Chopin__Polonaises__53__Chon08M | hyb_global | 0.831 | 0.786 | 3/4 ✓ | -4 (+0) ✓ | 0.888 (5261, 0.974) | 0.837 | 0.801 (4894) | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | hyb_global | 0.643 | 0.373 | 2/4 ✗ | -5 (+0) ✓ | 0.910 (2856, 0.982) | 0.472 | 0.209 (2349) | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | hyb_global | 0.443 | 0.335 | 2/4 ✗ | -1 (+0) ✓ | 0.877 (1595, 0.998) | 0.348 | 0.214 (1593) | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | hyb_global | 0.774 | 0.669 | 3/4 ✓ | -4 (+0) ✓ | 0.907 (3960, 0.980) | 0.540 | 0.371 (4039) | OK | yes |
| Schumann__Toccata__DupreeF13M | hyb_global | 0.782 | 0.740 | 2/4 ✓ | +0 (+0) ✓ | 0.893 (5787, 0.999) | 0.775 | 0.754 (5783) | OK | yes |
| Schumann__Toccata_repeat__WangY07M | hyb_global | 0.776 | 0.693 | 2/4 ✓ | +0 (+0) ✓ | 0.891 (7774, 0.998) | 0.768 | 0.667 (7775) | OK | yes |
| **mean** | **hyb_global** | 0.742 | 0.627 | 6/10 | 10/10 | 0.884 (38760, 0.992) | 0.675 | 0.526 (37766) | 0 problems / 0 pieces | 10/10 |

## 上限 (正解拍注釈)

| Piece | Method | beat F1 | downbeat F1 | time sig | key | hand acc (n, coverage) | sub-beat acc | bar-pos acc (n) | checks | MuseScore loads |
|---|---|---|---|---|---|---|---|---|---|---|
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | oracle | 1.000 | 1.000 | 3/4 ✗ | -4 (+0) ✓ | 0.913 (3082, 0.998) | 0.974 | 0.974 (3065) | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | oracle | 1.000 | 1.000 | 2/4 ✓ | +1 (+0) ✓ | 0.795 (3193, 1.000) | 0.975 | 0.975 (3180) | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | oracle | 1.000 | 1.000 | 3/4 ✓ | -3 (+0) ✓ | 0.868 (3205, 1.000) | 0.971 | 0.971 (3055) | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | oracle | 1.000 | 1.000 | 3/4 ✓ | -3 (+0) ✓ | 0.903 (2057, 1.000) | 0.953 | 0.953 (2033) | OK | yes |
| Chopin__Polonaises__53__Chon08M | oracle | 1.000 | 1.000 | 3/4 ✓ | -4 (+0) ✓ | 0.887 (5284, 0.978) | 0.961 | 0.961 (4894) | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | oracle | 1.000 | 1.000 | 4/4 ✓ | -5 (+0) ✓ | 0.908 (2898, 0.997) | 0.739 | 0.739 (2349) | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | oracle | 1.000 | 1.000 | 2/4 ✗ | -1 (+0) ✓ | 0.877 (1594, 0.997) | 0.847 | 0.847 (1593) | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | oracle | 1.000 | 1.000 | 3/4 ✓ | -4 (+0) ✓ | 0.908 (4035, 0.999) | 0.970 | 0.970 (4039) | OK | yes |
| Schumann__Toccata__DupreeF13M | oracle | 1.000 | 1.000 | 2/4 ✓ | +0 (+0) ✓ | 0.893 (5793, 1.000) | 0.988 | 0.988 (5783) | OK | yes |
| Schumann__Toccata_repeat__WangY07M | oracle | 1.000 | 1.000 | 2/4 ✓ | +0 (+0) ✓ | 0.891 (7787, 1.000) | 0.985 | 0.985 (7775) | OK | yes |
| **mean** | **oracle** | 1.000 | 1.000 | 8/10 | 10/10 | 0.884 (38928, 0.997) | 0.936 | 0.936 (37766) | 0 problems / 0 pieces | 10/10 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | oracle_fixedhands | 1.000 | 1.000 | 3/4 ✗ | -4 (+0) ✓ | 0.892 (3082, 0.998) | 0.974 | 0.974 (3065) | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | oracle_fixedhands | 1.000 | 1.000 | 2/4 ✓ | +1 (+0) ✓ | 0.782 (3193, 1.000) | 0.975 | 0.975 (3180) | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | oracle_fixedhands | 1.000 | 1.000 | 3/4 ✓ | -3 (+0) ✓ | 0.807 (3205, 1.000) | 0.971 | 0.971 (3055) | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | oracle_fixedhands | 1.000 | 1.000 | 3/4 ✓ | -3 (+0) ✓ | 0.827 (2057, 1.000) | 0.953 | 0.953 (2033) | OK | yes |
| Chopin__Polonaises__53__Chon08M | oracle_fixedhands | 1.000 | 1.000 | 3/4 ✓ | -4 (+0) ✓ | 0.824 (5284, 0.978) | 0.961 | 0.961 (4894) | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | oracle_fixedhands | 1.000 | 1.000 | 4/4 ✓ | -5 (+0) ✓ | 0.794 (2898, 0.997) | 0.739 | 0.739 (2349) | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | oracle_fixedhands | 1.000 | 1.000 | 2/4 ✗ | -1 (+0) ✓ | 0.838 (1594, 0.997) | 0.847 | 0.847 (1593) | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | oracle_fixedhands | 1.000 | 1.000 | 3/4 ✓ | -4 (+0) ✓ | 0.896 (4035, 0.999) | 0.970 | 0.970 (4039) | OK | yes |
| Schumann__Toccata__DupreeF13M | oracle_fixedhands | 1.000 | 1.000 | 2/4 ✓ | +0 (+0) ✓ | 0.818 (5793, 1.000) | 0.988 | 0.988 (5783) | OK | yes |
| Schumann__Toccata_repeat__WangY07M | oracle_fixedhands | 1.000 | 1.000 | 2/4 ✓ | +0 (+0) ✓ | 0.817 (7787, 1.000) | 0.985 | 0.985 (7775) | OK | yes |
| **mean** | **oracle_fixedhands** | 1.000 | 1.000 | 8/10 | 10/10 | 0.829 (38928, 0.997) | 0.936 | 0.936 (37766) | 0 problems / 0 pieces | 10/10 |

## 可読性の変種 (stage 6c)

| Piece | Method | beat F1 | downbeat F1 | time sig | key | hand acc (n, coverage) | sub-beat acc | bar-pos acc (n) | checks | MuseScore loads |
|---|---|---|---|---|---|---|---|---|---|---|
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | rd_t0_single_g3 | 0.863 | 0.346 | 2/4 ✗ | -4 (+0) ✓ | 0.913 (3081, 0.998) | 0.856 | 0.291 (3065) | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | rd_t0_single_g3 | 0.943 | 0.944 | 2/4 ✓ | +1 (+0) ✓ | 0.795 (3193, 1.000) | 0.898 | 0.893 (3180) | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | rd_t0_single_g3 | 0.906 | 0.898 | 3/4 ✓ | -3 (+0) ✓ | 0.868 (3206, 1.000) | 0.884 | 0.865 (3055) | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | rd_t0_single_g3 | 0.463 | 0.488 | 2/4 ✗ | -3 (+0) ✓ | 0.904 (2047, 0.995) | 0.371 | 0.199 (2033) | OK | yes |
| Chopin__Polonaises__53__Chon08M | rd_t0_single_g3 | 0.831 | 0.786 | 3/4 ✓ | -4 (+0) ✓ | 0.888 (5261, 0.974) | 0.837 | 0.801 (4894) | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | rd_t0_single_g3 | 0.643 | 0.373 | 2/4 ✗ | -5 (+0) ✓ | 0.910 (2856, 0.982) | 0.472 | 0.209 (2349) | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | rd_t0_single_g3 | 0.443 | 0.335 | 2/4 ✗ | -1 (+0) ✓ | 0.877 (1595, 0.998) | 0.348 | 0.214 (1593) | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | rd_t0_single_g3 | 0.774 | 0.669 | 3/4 ✓ | -4 (+0) ✓ | 0.907 (3960, 0.980) | 0.540 | 0.371 (4039) | OK | yes |
| Schumann__Toccata__DupreeF13M | rd_t0_single_g3 | 0.782 | 0.740 | 2/4 ✓ | +0 (+0) ✓ | 0.893 (5787, 0.999) | 0.775 | 0.754 (5783) | OK | yes |
| Schumann__Toccata_repeat__WangY07M | rd_t0_single_g3 | 0.776 | 0.693 | 2/4 ✓ | +0 (+0) ✓ | 0.891 (7774, 0.998) | 0.768 | 0.667 (7775) | OK | yes |
| **mean** | **rd_t0_single_g3** | 0.742 | 0.627 | 6/10 | 10/10 | 0.884 (38760, 0.992) | 0.675 | 0.526 (37766) | 0 problems / 0 pieces | 10/10 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | rd_both_single_g3 | 0.863 | 0.346 | 2/4 ✗ | -4 (+0) ✓ | 0.913 (3080, 0.998) | 0.860 | 0.292 (3065) | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | rd_both_single_g3 | 0.943 | 0.944 | 2/4 ✓ | +1 (+0) ✓ | 0.795 (3193, 1.000) | 0.901 | 0.896 (3180) | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | rd_both_single_g3 | 0.906 | 0.898 | 3/4 ✓ | -3 (+0) ✓ | 0.868 (3206, 1.000) | 0.886 | 0.867 (3055) | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | rd_both_single_g3 | 0.463 | 0.488 | 2/4 ✗ | -3 (+0) ✓ | 0.904 (2047, 0.995) | 0.370 | 0.197 (2033) | OK | yes |
| Chopin__Polonaises__53__Chon08M | rd_both_single_g3 | 0.831 | 0.786 | 3/4 ✓ | -4 (+0) ✓ | 0.888 (5261, 0.974) | 0.837 | 0.801 (4894) | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | rd_both_single_g3 | 0.643 | 0.373 | 2/4 ✗ | -5 (+0) ✓ | 0.910 (2856, 0.982) | 0.472 | 0.209 (2349) | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | rd_both_single_g3 | 0.443 | 0.335 | 2/4 ✗ | -1 (+0) ✓ | 0.877 (1595, 0.998) | 0.347 | 0.213 (1593) | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | rd_both_single_g3 | 0.774 | 0.669 | 3/4 ✓ | -4 (+0) ✓ | 0.907 (3960, 0.980) | 0.540 | 0.371 (4039) | OK | yes |
| Schumann__Toccata__DupreeF13M | rd_both_single_g3 | 0.782 | 0.740 | 2/4 ✓ | +0 (+0) ✓ | 0.893 (5787, 0.999) | 0.776 | 0.755 (5783) | OK | yes |
| Schumann__Toccata_repeat__WangY07M | rd_both_single_g3 | 0.776 | 0.693 | 2/4 ✓ | +0 (+0) ✓ | 0.891 (7774, 0.998) | 0.768 | 0.667 (7775) | OK | yes |
| **mean** | **rd_both_single_g3** | 0.742 | 0.627 | 6/10 | 10/10 | 0.884 (38759, 0.992) | 0.676 | 0.527 (37766) | 0 problems / 0 pieces | 10/10 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | rd_none_single_g3 | 0.863 | 0.346 | 2/4 ✗ | -4 (+0) ✓ | 0.913 (3080, 0.998) | 0.847 | 0.285 (3065) | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | rd_none_single_g3 | 0.943 | 0.944 | 2/4 ✓ | +1 (+0) ✓ | 0.795 (3193, 1.000) | 0.903 | 0.898 (3180) | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | rd_none_single_g3 | 0.906 | 0.898 | 3/4 ✓ | -3 (+0) ✓ | 0.868 (3206, 1.000) | 0.883 | 0.864 (3055) | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | rd_none_single_g3 | 0.463 | 0.488 | 2/4 ✗ | -3 (+0) ✓ | 0.904 (2047, 0.995) | 0.371 | 0.198 (2033) | OK | yes |
| Chopin__Polonaises__53__Chon08M | rd_none_single_g3 | 0.831 | 0.786 | 3/4 ✓ | -4 (+0) ✓ | 0.888 (5261, 0.974) | 0.842 | 0.804 (4894) | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | rd_none_single_g3 | 0.643 | 0.373 | 2/4 ✗ | -5 (+0) ✓ | 0.910 (2856, 0.982) | 0.471 | 0.209 (2349) | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | rd_none_single_g3 | 0.443 | 0.335 | 2/4 ✗ | -1 (+0) ✓ | 0.877 (1595, 0.998) | 0.259 | 0.148 (1593) | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | rd_none_single_g3 | 0.774 | 0.669 | 3/4 ✓ | -4 (+0) ✓ | 0.907 (3960, 0.980) | 0.528 | 0.359 (4039) | OK | yes |
| Schumann__Toccata__DupreeF13M | rd_none_single_g3 | 0.782 | 0.740 | 2/4 ✓ | +0 (+0) ✓ | 0.892 (5786, 0.999) | 0.777 | 0.756 (5783) | OK | yes |
| Schumann__Toccata_repeat__WangY07M | rd_none_single_g3 | 0.776 | 0.693 | 2/4 ✓ | +0 (+0) ✓ | 0.891 (7774, 0.998) | 0.773 | 0.670 (7775) | OK | yes |
| **mean** | **rd_none_single_g3** | 0.742 | 0.627 | 6/10 | 10/10 | 0.884 (38758, 0.992) | 0.665 | 0.519 (37766) | 0 problems / 0 pieces | 10/10 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | rd_both_single_g6 | 0.863 | 0.346 | 2/4 ✗ | -4 (+0) ✓ | 0.913 (3080, 0.998) | 0.860 | 0.292 (3065) | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | rd_both_single_g6 | 0.943 | 0.944 | 2/4 ✓ | +1 (+0) ✓ | 0.795 (3193, 1.000) | 0.901 | 0.896 (3180) | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | rd_both_single_g6 | 0.906 | 0.898 | 3/4 ✓ | -3 (+0) ✓ | 0.868 (3206, 1.000) | 0.886 | 0.867 (3055) | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | rd_both_single_g6 | 0.463 | 0.488 | 2/4 ✗ | -3 (+0) ✓ | 0.904 (2047, 0.995) | 0.370 | 0.197 (2033) | OK | yes |
| Chopin__Polonaises__53__Chon08M | rd_both_single_g6 | 0.831 | 0.786 | 3/4 ✓ | -4 (+0) ✓ | 0.888 (5261, 0.974) | 0.837 | 0.801 (4894) | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | rd_both_single_g6 | 0.643 | 0.373 | 2/4 ✗ | -5 (+0) ✓ | 0.910 (2856, 0.982) | 0.472 | 0.209 (2349) | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | rd_both_single_g6 | 0.443 | 0.335 | 2/4 ✗ | -1 (+0) ✓ | 0.877 (1595, 0.998) | 0.347 | 0.213 (1593) | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | rd_both_single_g6 | 0.774 | 0.669 | 3/4 ✓ | -4 (+0) ✓ | 0.907 (3960, 0.980) | 0.540 | 0.371 (4039) | OK | yes |
| Schumann__Toccata__DupreeF13M | rd_both_single_g6 | 0.782 | 0.740 | 2/4 ✓ | +0 (+0) ✓ | 0.893 (5787, 0.999) | 0.776 | 0.755 (5783) | OK | yes |
| Schumann__Toccata_repeat__WangY07M | rd_both_single_g6 | 0.776 | 0.693 | 2/4 ✓ | +0 (+0) ✓ | 0.891 (7774, 0.998) | 0.768 | 0.667 (7775) | OK | yes |
| **mean** | **rd_both_single_g6** | 0.742 | 0.627 | 6/10 | 10/10 | 0.884 (38759, 0.992) | 0.676 | 0.527 (37766) | 0 problems / 0 pieces | 10/10 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | rd_both_single_g12 | 0.863 | 0.346 | 2/4 ✗ | -4 (+0) ✓ | 0.913 (3080, 0.998) | 0.860 | 0.292 (3065) | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | rd_both_single_g12 | 0.943 | 0.944 | 2/4 ✓ | +1 (+0) ✓ | 0.795 (3193, 1.000) | 0.901 | 0.896 (3180) | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | rd_both_single_g12 | 0.906 | 0.898 | 3/4 ✓ | -3 (+0) ✓ | 0.868 (3206, 1.000) | 0.886 | 0.867 (3055) | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | rd_both_single_g12 | 0.463 | 0.488 | 2/4 ✗ | -3 (+0) ✓ | 0.904 (2047, 0.995) | 0.370 | 0.197 (2033) | OK | yes |
| Chopin__Polonaises__53__Chon08M | rd_both_single_g12 | 0.831 | 0.786 | 3/4 ✓ | -4 (+0) ✓ | 0.888 (5261, 0.974) | 0.837 | 0.801 (4894) | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | rd_both_single_g12 | 0.643 | 0.373 | 2/4 ✗ | -5 (+0) ✓ | 0.910 (2856, 0.982) | 0.472 | 0.209 (2349) | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | rd_both_single_g12 | 0.443 | 0.335 | 2/4 ✗ | -1 (+0) ✓ | 0.877 (1595, 0.998) | 0.347 | 0.213 (1593) | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | rd_both_single_g12 | 0.774 | 0.669 | 3/4 ✓ | -4 (+0) ✓ | 0.907 (3960, 0.980) | 0.540 | 0.371 (4039) | OK | yes |
| Schumann__Toccata__DupreeF13M | rd_both_single_g12 | 0.782 | 0.740 | 2/4 ✓ | +0 (+0) ✓ | 0.893 (5787, 0.999) | 0.776 | 0.755 (5783) | OK | yes |
| Schumann__Toccata_repeat__WangY07M | rd_both_single_g12 | 0.776 | 0.693 | 2/4 ✓ | +0 (+0) ✓ | 0.891 (7774, 0.998) | 0.768 | 0.667 (7775) | OK | yes |
| **mean** | **rd_both_single_g12** | 0.742 | 0.627 | 6/10 | 10/10 | 0.884 (38759, 0.992) | 0.676 | 0.527 (37766) | 0 problems / 0 pieces | 10/10 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | rd_both_sustain3_g3 | 0.863 | 0.346 | 2/4 ✗ | -4 (+0) ✓ | 0.913 (3080, 0.998) | 0.860 | 0.292 (3065) | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | rd_both_sustain3_g3 | 0.943 | 0.944 | 2/4 ✓ | +1 (+0) ✓ | 0.795 (3193, 1.000) | 0.901 | 0.896 (3180) | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | rd_both_sustain3_g3 | 0.906 | 0.898 | 3/4 ✓ | -3 (+0) ✓ | 0.868 (3206, 1.000) | 0.886 | 0.867 (3055) | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | rd_both_sustain3_g3 | 0.463 | 0.488 | 2/4 ✗ | -3 (+0) ✓ | 0.904 (2047, 0.995) | 0.370 | 0.197 (2033) | OK | yes |
| Chopin__Polonaises__53__Chon08M | rd_both_sustain3_g3 | 0.831 | 0.786 | 3/4 ✓ | -4 (+0) ✓ | 0.888 (5261, 0.974) | 0.837 | 0.801 (4894) | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | rd_both_sustain3_g3 | 0.643 | 0.373 | 2/4 ✗ | -5 (+0) ✓ | 0.910 (2856, 0.982) | 0.472 | 0.209 (2349) | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | rd_both_sustain3_g3 | 0.443 | 0.335 | 2/4 ✗ | -1 (+0) ✓ | 0.877 (1595, 0.998) | 0.347 | 0.213 (1593) | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | rd_both_sustain3_g3 | 0.774 | 0.669 | 3/4 ✓ | -4 (+0) ✓ | 0.907 (3960, 0.980) | 0.540 | 0.371 (4039) | OK | yes |
| Schumann__Toccata__DupreeF13M | rd_both_sustain3_g3 | 0.782 | 0.740 | 2/4 ✓ | +0 (+0) ✓ | 0.893 (5787, 0.999) | 0.776 | 0.755 (5783) | OK | yes |
| Schumann__Toccata_repeat__WangY07M | rd_both_sustain3_g3 | 0.776 | 0.693 | 2/4 ✓ | +0 (+0) ✓ | 0.891 (7774, 0.998) | 0.768 | 0.667 (7775) | OK | yes |
| **mean** | **rd_both_sustain3_g3** | 0.742 | 0.627 | 6/10 | 10/10 | 0.884 (38759, 0.992) | 0.676 | 0.527 (37766) | 0 problems / 0 pieces | 10/10 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | rd_both_sustain3_g6 | 0.863 | 0.346 | 2/4 ✗ | -4 (+0) ✓ | 0.913 (3080, 0.998) | 0.860 | 0.292 (3065) | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | rd_both_sustain3_g6 | 0.943 | 0.944 | 2/4 ✓ | +1 (+0) ✓ | 0.795 (3193, 1.000) | 0.901 | 0.896 (3180) | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | rd_both_sustain3_g6 | 0.906 | 0.898 | 3/4 ✓ | -3 (+0) ✓ | 0.868 (3206, 1.000) | 0.886 | 0.867 (3055) | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | rd_both_sustain3_g6 | 0.463 | 0.488 | 2/4 ✗ | -3 (+0) ✓ | 0.904 (2047, 0.995) | 0.370 | 0.197 (2033) | OK | yes |
| Chopin__Polonaises__53__Chon08M | rd_both_sustain3_g6 | 0.831 | 0.786 | 3/4 ✓ | -4 (+0) ✓ | 0.888 (5261, 0.974) | 0.837 | 0.801 (4894) | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | rd_both_sustain3_g6 | 0.643 | 0.373 | 2/4 ✗ | -5 (+0) ✓ | 0.910 (2856, 0.982) | 0.472 | 0.209 (2349) | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | rd_both_sustain3_g6 | 0.443 | 0.335 | 2/4 ✗ | -1 (+0) ✓ | 0.877 (1595, 0.998) | 0.347 | 0.213 (1593) | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | rd_both_sustain3_g6 | 0.774 | 0.669 | 3/4 ✓ | -4 (+0) ✓ | 0.907 (3960, 0.980) | 0.540 | 0.371 (4039) | OK | yes |
| Schumann__Toccata__DupreeF13M | rd_both_sustain3_g6 | 0.782 | 0.740 | 2/4 ✓ | +0 (+0) ✓ | 0.893 (5787, 0.999) | 0.776 | 0.755 (5783) | OK | yes |
| Schumann__Toccata_repeat__WangY07M | rd_both_sustain3_g6 | 0.776 | 0.693 | 2/4 ✓ | +0 (+0) ✓ | 0.891 (7774, 0.998) | 0.768 | 0.667 (7775) | OK | yes |
| **mean** | **rd_both_sustain3_g6** | 0.742 | 0.627 | 6/10 | 10/10 | 0.884 (38759, 0.992) | 0.676 | 0.527 (37766) | 0 problems / 0 pieces | 10/10 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | rd_both_sustain3_g12 | 0.863 | 0.346 | 2/4 ✗ | -4 (+0) ✓ | 0.913 (3080, 0.998) | 0.860 | 0.292 (3065) | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | rd_both_sustain3_g12 | 0.943 | 0.944 | 2/4 ✓ | +1 (+0) ✓ | 0.795 (3193, 1.000) | 0.901 | 0.896 (3180) | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | rd_both_sustain3_g12 | 0.906 | 0.898 | 3/4 ✓ | -3 (+0) ✓ | 0.868 (3206, 1.000) | 0.886 | 0.867 (3055) | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | rd_both_sustain3_g12 | 0.463 | 0.488 | 2/4 ✗ | -3 (+0) ✓ | 0.904 (2047, 0.995) | 0.370 | 0.197 (2033) | OK | yes |
| Chopin__Polonaises__53__Chon08M | rd_both_sustain3_g12 | 0.831 | 0.786 | 3/4 ✓ | -4 (+0) ✓ | 0.888 (5261, 0.974) | 0.837 | 0.801 (4894) | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | rd_both_sustain3_g12 | 0.643 | 0.373 | 2/4 ✗ | -5 (+0) ✓ | 0.910 (2856, 0.982) | 0.472 | 0.209 (2349) | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | rd_both_sustain3_g12 | 0.443 | 0.335 | 2/4 ✗ | -1 (+0) ✓ | 0.877 (1595, 0.998) | 0.347 | 0.213 (1593) | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | rd_both_sustain3_g12 | 0.774 | 0.669 | 3/4 ✓ | -4 (+0) ✓ | 0.907 (3960, 0.980) | 0.540 | 0.371 (4039) | OK | yes |
| Schumann__Toccata__DupreeF13M | rd_both_sustain3_g12 | 0.782 | 0.740 | 2/4 ✓ | +0 (+0) ✓ | 0.893 (5787, 0.999) | 0.776 | 0.755 (5783) | OK | yes |
| Schumann__Toccata_repeat__WangY07M | rd_both_sustain3_g12 | 0.776 | 0.693 | 2/4 ✓ | +0 (+0) ✓ | 0.891 (7774, 0.998) | 0.768 | 0.667 (7775) | OK | yes |
| **mean** | **rd_both_sustain3_g12** | 0.742 | 0.627 | 6/10 | 10/10 | 0.884 (38759, 0.992) | 0.676 | 0.527 (37766) | 0 problems / 0 pieces | 10/10 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | rd_both_sustain6_g3 | 0.863 | 0.346 | 2/4 ✗ | -4 (+0) ✓ | 0.913 (3080, 0.998) | 0.860 | 0.292 (3065) | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | rd_both_sustain6_g3 | 0.943 | 0.944 | 2/4 ✓ | +1 (+0) ✓ | 0.795 (3193, 1.000) | 0.901 | 0.896 (3180) | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | rd_both_sustain6_g3 | 0.906 | 0.898 | 3/4 ✓ | -3 (+0) ✓ | 0.868 (3206, 1.000) | 0.886 | 0.867 (3055) | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | rd_both_sustain6_g3 | 0.463 | 0.488 | 2/4 ✗ | -3 (+0) ✓ | 0.904 (2047, 0.995) | 0.370 | 0.197 (2033) | OK | yes |
| Chopin__Polonaises__53__Chon08M | rd_both_sustain6_g3 | 0.831 | 0.786 | 3/4 ✓ | -4 (+0) ✓ | 0.888 (5261, 0.974) | 0.837 | 0.801 (4894) | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | rd_both_sustain6_g3 | 0.643 | 0.373 | 2/4 ✗ | -5 (+0) ✓ | 0.910 (2856, 0.982) | 0.472 | 0.209 (2349) | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | rd_both_sustain6_g3 | 0.443 | 0.335 | 2/4 ✗ | -1 (+0) ✓ | 0.877 (1595, 0.998) | 0.347 | 0.213 (1593) | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | rd_both_sustain6_g3 | 0.774 | 0.669 | 3/4 ✓ | -4 (+0) ✓ | 0.907 (3960, 0.980) | 0.540 | 0.371 (4039) | OK | yes |
| Schumann__Toccata__DupreeF13M | rd_both_sustain6_g3 | 0.782 | 0.740 | 2/4 ✓ | +0 (+0) ✓ | 0.893 (5787, 0.999) | 0.776 | 0.755 (5783) | OK | yes |
| Schumann__Toccata_repeat__WangY07M | rd_both_sustain6_g3 | 0.776 | 0.693 | 2/4 ✓ | +0 (+0) ✓ | 0.891 (7774, 0.998) | 0.768 | 0.667 (7775) | OK | yes |
| **mean** | **rd_both_sustain6_g3** | 0.742 | 0.627 | 6/10 | 10/10 | 0.884 (38759, 0.992) | 0.676 | 0.527 (37766) | 0 problems / 0 pieces | 10/10 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | rd_both_sustain6_g6 | 0.863 | 0.346 | 2/4 ✗ | -4 (+0) ✓ | 0.913 (3080, 0.998) | 0.860 | 0.292 (3065) | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | rd_both_sustain6_g6 | 0.943 | 0.944 | 2/4 ✓ | +1 (+0) ✓ | 0.795 (3193, 1.000) | 0.901 | 0.896 (3180) | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | rd_both_sustain6_g6 | 0.906 | 0.898 | 3/4 ✓ | -3 (+0) ✓ | 0.868 (3206, 1.000) | 0.886 | 0.867 (3055) | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | rd_both_sustain6_g6 | 0.463 | 0.488 | 2/4 ✗ | -3 (+0) ✓ | 0.904 (2047, 0.995) | 0.370 | 0.197 (2033) | OK | yes |
| Chopin__Polonaises__53__Chon08M | rd_both_sustain6_g6 | 0.831 | 0.786 | 3/4 ✓ | -4 (+0) ✓ | 0.888 (5261, 0.974) | 0.837 | 0.801 (4894) | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | rd_both_sustain6_g6 | 0.643 | 0.373 | 2/4 ✗ | -5 (+0) ✓ | 0.910 (2856, 0.982) | 0.472 | 0.209 (2349) | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | rd_both_sustain6_g6 | 0.443 | 0.335 | 2/4 ✗ | -1 (+0) ✓ | 0.877 (1595, 0.998) | 0.347 | 0.213 (1593) | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | rd_both_sustain6_g6 | 0.774 | 0.669 | 3/4 ✓ | -4 (+0) ✓ | 0.907 (3960, 0.980) | 0.540 | 0.371 (4039) | OK | yes |
| Schumann__Toccata__DupreeF13M | rd_both_sustain6_g6 | 0.782 | 0.740 | 2/4 ✓ | +0 (+0) ✓ | 0.893 (5787, 0.999) | 0.776 | 0.755 (5783) | OK | yes |
| Schumann__Toccata_repeat__WangY07M | rd_both_sustain6_g6 | 0.776 | 0.693 | 2/4 ✓ | +0 (+0) ✓ | 0.891 (7774, 0.998) | 0.768 | 0.667 (7775) | OK | yes |
| **mean** | **rd_both_sustain6_g6** | 0.742 | 0.627 | 6/10 | 10/10 | 0.884 (38759, 0.992) | 0.676 | 0.527 (37766) | 0 problems / 0 pieces | 10/10 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | rd_both_sustain6_g12 | 0.863 | 0.346 | 2/4 ✗ | -4 (+0) ✓ | 0.913 (3080, 0.998) | 0.860 | 0.292 (3065) | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | rd_both_sustain6_g12 | 0.943 | 0.944 | 2/4 ✓ | +1 (+0) ✓ | 0.795 (3193, 1.000) | 0.901 | 0.896 (3180) | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | rd_both_sustain6_g12 | 0.906 | 0.898 | 3/4 ✓ | -3 (+0) ✓ | 0.868 (3206, 1.000) | 0.886 | 0.867 (3055) | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | rd_both_sustain6_g12 | 0.463 | 0.488 | 2/4 ✗ | -3 (+0) ✓ | 0.904 (2047, 0.995) | 0.370 | 0.197 (2033) | OK | yes |
| Chopin__Polonaises__53__Chon08M | rd_both_sustain6_g12 | 0.831 | 0.786 | 3/4 ✓ | -4 (+0) ✓ | 0.888 (5261, 0.974) | 0.837 | 0.801 (4894) | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | rd_both_sustain6_g12 | 0.643 | 0.373 | 2/4 ✗ | -5 (+0) ✓ | 0.910 (2856, 0.982) | 0.472 | 0.209 (2349) | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | rd_both_sustain6_g12 | 0.443 | 0.335 | 2/4 ✗ | -1 (+0) ✓ | 0.877 (1595, 0.998) | 0.347 | 0.213 (1593) | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | rd_both_sustain6_g12 | 0.774 | 0.669 | 3/4 ✓ | -4 (+0) ✓ | 0.907 (3960, 0.980) | 0.540 | 0.371 (4039) | OK | yes |
| Schumann__Toccata__DupreeF13M | rd_both_sustain6_g12 | 0.782 | 0.740 | 2/4 ✓ | +0 (+0) ✓ | 0.893 (5787, 0.999) | 0.776 | 0.755 (5783) | OK | yes |
| Schumann__Toccata_repeat__WangY07M | rd_both_sustain6_g12 | 0.776 | 0.693 | 2/4 ✓ | +0 (+0) ✓ | 0.891 (7774, 0.998) | 0.768 | 0.667 (7775) | OK | yes |
| **mean** | **rd_both_sustain6_g12** | 0.742 | 0.627 | 6/10 | 10/10 | 0.884 (38759, 0.992) | 0.676 | 0.527 (37766) | 0 problems / 0 pieces | 10/10 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | ord_both_single_g3 | 1.000 | 1.000 | 3/4 ✗ | -4 (+0) ✓ | 0.913 (3082, 0.998) | 0.977 | 0.977 (3065) | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | ord_both_single_g3 | 1.000 | 1.000 | 2/4 ✓ | +1 (+0) ✓ | 0.795 (3193, 1.000) | 0.978 | 0.978 (3180) | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | ord_both_single_g3 | 1.000 | 1.000 | 3/4 ✓ | -3 (+0) ✓ | 0.868 (3205, 1.000) | 0.972 | 0.972 (3055) | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | ord_both_single_g3 | 1.000 | 1.000 | 3/4 ✓ | -3 (+0) ✓ | 0.903 (2057, 1.000) | 0.967 | 0.967 (2033) | OK | yes |
| Chopin__Polonaises__53__Chon08M | ord_both_single_g3 | 1.000 | 1.000 | 3/4 ✓ | -4 (+0) ✓ | 0.887 (5284, 0.978) | 0.961 | 0.961 (4894) | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | ord_both_single_g3 | 1.000 | 1.000 | 4/4 ✓ | -5 (+0) ✓ | 0.908 (2899, 0.997) | 0.739 | 0.739 (2349) | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | ord_both_single_g3 | 1.000 | 1.000 | 2/4 ✗ | -1 (+0) ✓ | 0.877 (1594, 0.997) | 0.847 | 0.847 (1593) | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | ord_both_single_g3 | 1.000 | 1.000 | 3/4 ✓ | -4 (+0) ✓ | 0.908 (4035, 0.999) | 0.976 | 0.976 (4039) | OK | yes |
| Schumann__Toccata__DupreeF13M | ord_both_single_g3 | 1.000 | 1.000 | 2/4 ✓ | +0 (+0) ✓ | 0.893 (5793, 1.000) | 0.989 | 0.989 (5783) | OK | yes |
| Schumann__Toccata_repeat__WangY07M | ord_both_single_g3 | 1.000 | 1.000 | 2/4 ✓ | +0 (+0) ✓ | 0.891 (7787, 1.000) | 0.987 | 0.987 (7775) | OK | yes |
| **mean** | **ord_both_single_g3** | 1.000 | 1.000 | 8/10 | 10/10 | 0.884 (38929, 0.997) | 0.939 | 0.939 (37766) | 0 problems / 0 pieces | 10/10 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | ord_both_single_g6 | 1.000 | 1.000 | 3/4 ✗ | -4 (+0) ✓ | 0.913 (3082, 0.998) | 0.977 | 0.977 (3065) | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | ord_both_single_g6 | 1.000 | 1.000 | 2/4 ✓ | +1 (+0) ✓ | 0.795 (3193, 1.000) | 0.978 | 0.978 (3180) | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | ord_both_single_g6 | 1.000 | 1.000 | 3/4 ✓ | -3 (+0) ✓ | 0.868 (3205, 1.000) | 0.972 | 0.972 (3055) | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | ord_both_single_g6 | 1.000 | 1.000 | 3/4 ✓ | -3 (+0) ✓ | 0.903 (2057, 1.000) | 0.967 | 0.967 (2033) | OK | yes |
| Chopin__Polonaises__53__Chon08M | ord_both_single_g6 | 1.000 | 1.000 | 3/4 ✓ | -4 (+0) ✓ | 0.887 (5284, 0.978) | 0.961 | 0.961 (4894) | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | ord_both_single_g6 | 1.000 | 1.000 | 4/4 ✓ | -5 (+0) ✓ | 0.908 (2899, 0.997) | 0.739 | 0.739 (2349) | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | ord_both_single_g6 | 1.000 | 1.000 | 2/4 ✗ | -1 (+0) ✓ | 0.877 (1594, 0.997) | 0.847 | 0.847 (1593) | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | ord_both_single_g6 | 1.000 | 1.000 | 3/4 ✓ | -4 (+0) ✓ | 0.908 (4035, 0.999) | 0.976 | 0.976 (4039) | OK | yes |
| Schumann__Toccata__DupreeF13M | ord_both_single_g6 | 1.000 | 1.000 | 2/4 ✓ | +0 (+0) ✓ | 0.893 (5793, 1.000) | 0.989 | 0.989 (5783) | OK | yes |
| Schumann__Toccata_repeat__WangY07M | ord_both_single_g6 | 1.000 | 1.000 | 2/4 ✓ | +0 (+0) ✓ | 0.891 (7787, 1.000) | 0.987 | 0.987 (7775) | OK | yes |
| **mean** | **ord_both_single_g6** | 1.000 | 1.000 | 8/10 | 10/10 | 0.884 (38929, 0.997) | 0.939 | 0.939 (37766) | 0 problems / 0 pieces | 10/10 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | ord_both_single_g12 | 1.000 | 1.000 | 3/4 ✗ | -4 (+0) ✓ | 0.913 (3082, 0.998) | 0.977 | 0.977 (3065) | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | ord_both_single_g12 | 1.000 | 1.000 | 2/4 ✓ | +1 (+0) ✓ | 0.795 (3193, 1.000) | 0.978 | 0.978 (3180) | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | ord_both_single_g12 | 1.000 | 1.000 | 3/4 ✓ | -3 (+0) ✓ | 0.868 (3205, 1.000) | 0.972 | 0.972 (3055) | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | ord_both_single_g12 | 1.000 | 1.000 | 3/4 ✓ | -3 (+0) ✓ | 0.903 (2057, 1.000) | 0.967 | 0.967 (2033) | OK | yes |
| Chopin__Polonaises__53__Chon08M | ord_both_single_g12 | 1.000 | 1.000 | 3/4 ✓ | -4 (+0) ✓ | 0.887 (5284, 0.978) | 0.961 | 0.961 (4894) | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | ord_both_single_g12 | 1.000 | 1.000 | 4/4 ✓ | -5 (+0) ✓ | 0.908 (2899, 0.997) | 0.739 | 0.739 (2349) | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | ord_both_single_g12 | 1.000 | 1.000 | 2/4 ✗ | -1 (+0) ✓ | 0.877 (1594, 0.997) | 0.847 | 0.847 (1593) | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | ord_both_single_g12 | 1.000 | 1.000 | 3/4 ✓ | -4 (+0) ✓ | 0.908 (4035, 0.999) | 0.976 | 0.976 (4039) | OK | yes |
| Schumann__Toccata__DupreeF13M | ord_both_single_g12 | 1.000 | 1.000 | 2/4 ✓ | +0 (+0) ✓ | 0.893 (5793, 1.000) | 0.989 | 0.989 (5783) | OK | yes |
| Schumann__Toccata_repeat__WangY07M | ord_both_single_g12 | 1.000 | 1.000 | 2/4 ✓ | +0 (+0) ✓ | 0.891 (7787, 1.000) | 0.987 | 0.987 (7775) | OK | yes |
| **mean** | **ord_both_single_g12** | 1.000 | 1.000 | 8/10 | 10/10 | 0.884 (38929, 0.997) | 0.939 | 0.939 (37766) | 0 problems / 0 pieces | 10/10 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | ord_both_sustain3_g3 | 1.000 | 1.000 | 3/4 ✗ | -4 (+0) ✓ | 0.913 (3082, 0.998) | 0.977 | 0.977 (3065) | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | ord_both_sustain3_g3 | 1.000 | 1.000 | 2/4 ✓ | +1 (+0) ✓ | 0.795 (3193, 1.000) | 0.978 | 0.978 (3180) | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | ord_both_sustain3_g3 | 1.000 | 1.000 | 3/4 ✓ | -3 (+0) ✓ | 0.868 (3205, 1.000) | 0.972 | 0.972 (3055) | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | ord_both_sustain3_g3 | 1.000 | 1.000 | 3/4 ✓ | -3 (+0) ✓ | 0.903 (2057, 1.000) | 0.967 | 0.967 (2033) | OK | yes |
| Chopin__Polonaises__53__Chon08M | ord_both_sustain3_g3 | 1.000 | 1.000 | 3/4 ✓ | -4 (+0) ✓ | 0.887 (5284, 0.978) | 0.961 | 0.961 (4894) | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | ord_both_sustain3_g3 | 1.000 | 1.000 | 4/4 ✓ | -5 (+0) ✓ | 0.908 (2899, 0.997) | 0.739 | 0.739 (2349) | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | ord_both_sustain3_g3 | 1.000 | 1.000 | 2/4 ✗ | -1 (+0) ✓ | 0.877 (1594, 0.997) | 0.847 | 0.847 (1593) | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | ord_both_sustain3_g3 | 1.000 | 1.000 | 3/4 ✓ | -4 (+0) ✓ | 0.908 (4035, 0.999) | 0.976 | 0.976 (4039) | OK | yes |
| Schumann__Toccata__DupreeF13M | ord_both_sustain3_g3 | 1.000 | 1.000 | 2/4 ✓ | +0 (+0) ✓ | 0.893 (5793, 1.000) | 0.989 | 0.989 (5783) | OK | yes |
| Schumann__Toccata_repeat__WangY07M | ord_both_sustain3_g3 | 1.000 | 1.000 | 2/4 ✓ | +0 (+0) ✓ | 0.891 (7787, 1.000) | 0.987 | 0.987 (7775) | OK | yes |
| **mean** | **ord_both_sustain3_g3** | 1.000 | 1.000 | 8/10 | 10/10 | 0.884 (38929, 0.997) | 0.939 | 0.939 (37766) | 0 problems / 0 pieces | 10/10 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | ord_both_sustain3_g6 | 1.000 | 1.000 | 3/4 ✗ | -4 (+0) ✓ | 0.913 (3082, 0.998) | 0.977 | 0.977 (3065) | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | ord_both_sustain3_g6 | 1.000 | 1.000 | 2/4 ✓ | +1 (+0) ✓ | 0.795 (3193, 1.000) | 0.978 | 0.978 (3180) | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | ord_both_sustain3_g6 | 1.000 | 1.000 | 3/4 ✓ | -3 (+0) ✓ | 0.868 (3205, 1.000) | 0.972 | 0.972 (3055) | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | ord_both_sustain3_g6 | 1.000 | 1.000 | 3/4 ✓ | -3 (+0) ✓ | 0.903 (2057, 1.000) | 0.967 | 0.967 (2033) | OK | yes |
| Chopin__Polonaises__53__Chon08M | ord_both_sustain3_g6 | 1.000 | 1.000 | 3/4 ✓ | -4 (+0) ✓ | 0.887 (5284, 0.978) | 0.961 | 0.961 (4894) | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | ord_both_sustain3_g6 | 1.000 | 1.000 | 4/4 ✓ | -5 (+0) ✓ | 0.908 (2899, 0.997) | 0.739 | 0.739 (2349) | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | ord_both_sustain3_g6 | 1.000 | 1.000 | 2/4 ✗ | -1 (+0) ✓ | 0.877 (1594, 0.997) | 0.847 | 0.847 (1593) | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | ord_both_sustain3_g6 | 1.000 | 1.000 | 3/4 ✓ | -4 (+0) ✓ | 0.908 (4035, 0.999) | 0.976 | 0.976 (4039) | OK | yes |
| Schumann__Toccata__DupreeF13M | ord_both_sustain3_g6 | 1.000 | 1.000 | 2/4 ✓ | +0 (+0) ✓ | 0.893 (5793, 1.000) | 0.989 | 0.989 (5783) | OK | yes |
| Schumann__Toccata_repeat__WangY07M | ord_both_sustain3_g6 | 1.000 | 1.000 | 2/4 ✓ | +0 (+0) ✓ | 0.891 (7787, 1.000) | 0.987 | 0.987 (7775) | OK | yes |
| **mean** | **ord_both_sustain3_g6** | 1.000 | 1.000 | 8/10 | 10/10 | 0.884 (38929, 0.997) | 0.939 | 0.939 (37766) | 0 problems / 0 pieces | 10/10 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | ord_both_sustain3_g12 | 1.000 | 1.000 | 3/4 ✗ | -4 (+0) ✓ | 0.913 (3082, 0.998) | 0.977 | 0.977 (3065) | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | ord_both_sustain3_g12 | 1.000 | 1.000 | 2/4 ✓ | +1 (+0) ✓ | 0.795 (3193, 1.000) | 0.978 | 0.978 (3180) | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | ord_both_sustain3_g12 | 1.000 | 1.000 | 3/4 ✓ | -3 (+0) ✓ | 0.868 (3205, 1.000) | 0.972 | 0.972 (3055) | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | ord_both_sustain3_g12 | 1.000 | 1.000 | 3/4 ✓ | -3 (+0) ✓ | 0.903 (2057, 1.000) | 0.967 | 0.967 (2033) | OK | yes |
| Chopin__Polonaises__53__Chon08M | ord_both_sustain3_g12 | 1.000 | 1.000 | 3/4 ✓ | -4 (+0) ✓ | 0.887 (5284, 0.978) | 0.961 | 0.961 (4894) | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | ord_both_sustain3_g12 | 1.000 | 1.000 | 4/4 ✓ | -5 (+0) ✓ | 0.908 (2899, 0.997) | 0.739 | 0.739 (2349) | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | ord_both_sustain3_g12 | 1.000 | 1.000 | 2/4 ✗ | -1 (+0) ✓ | 0.877 (1594, 0.997) | 0.847 | 0.847 (1593) | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | ord_both_sustain3_g12 | 1.000 | 1.000 | 3/4 ✓ | -4 (+0) ✓ | 0.908 (4035, 0.999) | 0.976 | 0.976 (4039) | OK | yes |
| Schumann__Toccata__DupreeF13M | ord_both_sustain3_g12 | 1.000 | 1.000 | 2/4 ✓ | +0 (+0) ✓ | 0.893 (5793, 1.000) | 0.989 | 0.989 (5783) | OK | yes |
| Schumann__Toccata_repeat__WangY07M | ord_both_sustain3_g12 | 1.000 | 1.000 | 2/4 ✓ | +0 (+0) ✓ | 0.891 (7787, 1.000) | 0.987 | 0.987 (7775) | OK | yes |
| **mean** | **ord_both_sustain3_g12** | 1.000 | 1.000 | 8/10 | 10/10 | 0.884 (38929, 0.997) | 0.939 | 0.939 (37766) | 0 problems / 0 pieces | 10/10 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | ord_both_sustain6_g3 | 1.000 | 1.000 | 3/4 ✗ | -4 (+0) ✓ | 0.913 (3082, 0.998) | 0.977 | 0.977 (3065) | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | ord_both_sustain6_g3 | 1.000 | 1.000 | 2/4 ✓ | +1 (+0) ✓ | 0.795 (3193, 1.000) | 0.978 | 0.978 (3180) | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | ord_both_sustain6_g3 | 1.000 | 1.000 | 3/4 ✓ | -3 (+0) ✓ | 0.868 (3205, 1.000) | 0.972 | 0.972 (3055) | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | ord_both_sustain6_g3 | 1.000 | 1.000 | 3/4 ✓ | -3 (+0) ✓ | 0.903 (2057, 1.000) | 0.967 | 0.967 (2033) | OK | yes |
| Chopin__Polonaises__53__Chon08M | ord_both_sustain6_g3 | 1.000 | 1.000 | 3/4 ✓ | -4 (+0) ✓ | 0.887 (5284, 0.978) | 0.961 | 0.961 (4894) | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | ord_both_sustain6_g3 | 1.000 | 1.000 | 4/4 ✓ | -5 (+0) ✓ | 0.908 (2899, 0.997) | 0.739 | 0.739 (2349) | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | ord_both_sustain6_g3 | 1.000 | 1.000 | 2/4 ✗ | -1 (+0) ✓ | 0.877 (1594, 0.997) | 0.847 | 0.847 (1593) | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | ord_both_sustain6_g3 | 1.000 | 1.000 | 3/4 ✓ | -4 (+0) ✓ | 0.908 (4035, 0.999) | 0.976 | 0.976 (4039) | OK | yes |
| Schumann__Toccata__DupreeF13M | ord_both_sustain6_g3 | 1.000 | 1.000 | 2/4 ✓ | +0 (+0) ✓ | 0.893 (5793, 1.000) | 0.989 | 0.989 (5783) | OK | yes |
| Schumann__Toccata_repeat__WangY07M | ord_both_sustain6_g3 | 1.000 | 1.000 | 2/4 ✓ | +0 (+0) ✓ | 0.891 (7787, 1.000) | 0.987 | 0.987 (7775) | OK | yes |
| **mean** | **ord_both_sustain6_g3** | 1.000 | 1.000 | 8/10 | 10/10 | 0.884 (38929, 0.997) | 0.939 | 0.939 (37766) | 0 problems / 0 pieces | 10/10 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | ord_both_sustain6_g6 | 1.000 | 1.000 | 3/4 ✗ | -4 (+0) ✓ | 0.913 (3082, 0.998) | 0.977 | 0.977 (3065) | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | ord_both_sustain6_g6 | 1.000 | 1.000 | 2/4 ✓ | +1 (+0) ✓ | 0.795 (3193, 1.000) | 0.978 | 0.978 (3180) | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | ord_both_sustain6_g6 | 1.000 | 1.000 | 3/4 ✓ | -3 (+0) ✓ | 0.868 (3205, 1.000) | 0.972 | 0.972 (3055) | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | ord_both_sustain6_g6 | 1.000 | 1.000 | 3/4 ✓ | -3 (+0) ✓ | 0.903 (2057, 1.000) | 0.967 | 0.967 (2033) | OK | yes |
| Chopin__Polonaises__53__Chon08M | ord_both_sustain6_g6 | 1.000 | 1.000 | 3/4 ✓ | -4 (+0) ✓ | 0.887 (5284, 0.978) | 0.961 | 0.961 (4894) | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | ord_both_sustain6_g6 | 1.000 | 1.000 | 4/4 ✓ | -5 (+0) ✓ | 0.908 (2899, 0.997) | 0.739 | 0.739 (2349) | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | ord_both_sustain6_g6 | 1.000 | 1.000 | 2/4 ✗ | -1 (+0) ✓ | 0.877 (1594, 0.997) | 0.847 | 0.847 (1593) | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | ord_both_sustain6_g6 | 1.000 | 1.000 | 3/4 ✓ | -4 (+0) ✓ | 0.908 (4035, 0.999) | 0.976 | 0.976 (4039) | OK | yes |
| Schumann__Toccata__DupreeF13M | ord_both_sustain6_g6 | 1.000 | 1.000 | 2/4 ✓ | +0 (+0) ✓ | 0.893 (5793, 1.000) | 0.989 | 0.989 (5783) | OK | yes |
| Schumann__Toccata_repeat__WangY07M | ord_both_sustain6_g6 | 1.000 | 1.000 | 2/4 ✓ | +0 (+0) ✓ | 0.891 (7787, 1.000) | 0.987 | 0.987 (7775) | OK | yes |
| **mean** | **ord_both_sustain6_g6** | 1.000 | 1.000 | 8/10 | 10/10 | 0.884 (38929, 0.997) | 0.939 | 0.939 (37766) | 0 problems / 0 pieces | 10/10 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | ord_both_sustain6_g12 | 1.000 | 1.000 | 3/4 ✗ | -4 (+0) ✓ | 0.913 (3082, 0.998) | 0.977 | 0.977 (3065) | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | ord_both_sustain6_g12 | 1.000 | 1.000 | 2/4 ✓ | +1 (+0) ✓ | 0.795 (3193, 1.000) | 0.978 | 0.978 (3180) | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | ord_both_sustain6_g12 | 1.000 | 1.000 | 3/4 ✓ | -3 (+0) ✓ | 0.868 (3205, 1.000) | 0.972 | 0.972 (3055) | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | ord_both_sustain6_g12 | 1.000 | 1.000 | 3/4 ✓ | -3 (+0) ✓ | 0.903 (2057, 1.000) | 0.967 | 0.967 (2033) | OK | yes |
| Chopin__Polonaises__53__Chon08M | ord_both_sustain6_g12 | 1.000 | 1.000 | 3/4 ✓ | -4 (+0) ✓ | 0.887 (5284, 0.978) | 0.961 | 0.961 (4894) | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | ord_both_sustain6_g12 | 1.000 | 1.000 | 4/4 ✓ | -5 (+0) ✓ | 0.908 (2899, 0.997) | 0.739 | 0.739 (2349) | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | ord_both_sustain6_g12 | 1.000 | 1.000 | 2/4 ✗ | -1 (+0) ✓ | 0.877 (1594, 0.997) | 0.847 | 0.847 (1593) | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | ord_both_sustain6_g12 | 1.000 | 1.000 | 3/4 ✓ | -4 (+0) ✓ | 0.908 (4035, 0.999) | 0.976 | 0.976 (4039) | OK | yes |
| Schumann__Toccata__DupreeF13M | ord_both_sustain6_g12 | 1.000 | 1.000 | 2/4 ✓ | +0 (+0) ✓ | 0.893 (5793, 1.000) | 0.989 | 0.989 (5783) | OK | yes |
| Schumann__Toccata_repeat__WangY07M | ord_both_sustain6_g12 | 1.000 | 1.000 | 2/4 ✓ | +0 (+0) ✓ | 0.891 (7787, 1.000) | 0.987 | 0.987 (7775) | OK | yes |
| **mean** | **ord_both_sustain6_g12** | 1.000 | 1.000 | 8/10 | 10/10 | 0.884 (38929, 0.997) | 0.939 | 0.939 (37766) | 0 problems / 0 pieces | 10/10 |

## Key profiles (estimated fifths from this tier's input notes, independent of beats)

| Piece | annotated | krumhansl | temperley | aarden | bellman |
|---|---|---|---|---|---|
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | -4 | -4 ✓ | -4 ✓ | -4 ✓ | -4 ✓ |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | +1 | +2 ✗ | +1 ✓ | +1 ✓ | +1 ✓ |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | -3 | -3 ✓ | -3 ✓ | -4 ✗ | -4 ✗ |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | -3 | -3 ✓ | -3 ✓ | -3 ✓ | -3 ✓ |
| Chopin__Polonaises__53__Chon08M | -4 | -4 ✓ | -4 ✓ | -4 ✓ | -4 ✓ |
| Liszt__Concert_Etude_S145__1__Kleisen06M | -5 | -5 ✓ | -5 ✓ | -5 ✓ | -5 ✓ |
| Liszt__Transcendental_Etudes__3__Huang14M | -1 | -1 ✓ | -1 ✓ | -1 ✓ | -2 ✗ |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | -4 | -4 ✓ | -4 ✓ | -4 ✓ | -4 ✓ |
| Schumann__Toccata__DupreeF13M | +0 | +0 ✓ | +0 ✓ | +0 ✓ | +0 ✓ |
| Schumann__Toccata_repeat__WangY07M | +0 | +1 ✗ | +0 ✓ | +0 ✓ | +0 ✓ |
| **exact matches** | | **8/10** | **10/10** | **9/10** | **8/10** |

Off-grid reference notes (excluded from sub-beat / bar-pos accuracy): Beethoven 22, Beethoven 13, Beethoven 151, Beethoven 24, Chopin 510, Liszt 559, Liszt 5, Schubert 0, Schumann 10, Schumann 13.

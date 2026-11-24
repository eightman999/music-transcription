# Score writing on asap5 (tier: gt)
Input notes: ground-truth performance. Label coverage (labelled / input): Beethoven 97.2%, Chopin 93.7%, Liszt 82.7%, Rachmaninoff 80.9%, Schubert 96.0%.
Mean rows are macro means over pieces. 'ours_audio_final0' is trained on the pieces that have a fold (optimistic reference, not for decisions). Time sig / key: method value, ✓ = equals annotation, key as fifths (difference to annotation).

## ベースライン

| Piece | Method | beat F1 | downbeat F1 | time sig | key | hand acc (n, coverage) | sub-beat acc | bar-pos acc (n) | checks | MuseScore loads |
|---|---|---|---|---|---|---|---|---|---|---|
| Beethoven__Piano_Sonatas__10-1__Hou02M | fixed | 0.246 | 0.106 | 4/4 ✗ | +0 (-1) ✗ | 0.761 (2532, 0.998) | 0.241 | 0.070 (2263) | OK | yes |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | fixed | 0.274 | 0.062 | 4/4 ✓ | +0 (+3) ✗ | 0.864 (1975, 0.998) | 0.223 | 0.035 (1962) | OK | yes |
| Liszt__Transcendental_Etudes__10__CaoJ03M | fixed | 0.226 | 0.109 | 4/4 ✗ | +0 (+4) ✗ | 0.743 (3384, 0.999) | 0.173 | 0.043 (2693) | OK | yes |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | fixed | 0.225 | 0.117 | 4/4 ✓ | +0 (+3) ✗ | 0.731 (1010, 1.000) | 0.263 | 0.066 (1004) | OK | yes |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | fixed | 0.238 | 0.047 | 4/4 ✓ | +0 (-3) ✗ | 0.835 (2269, 1.000) | 0.192 | 0.054 (2269) | OK | yes |
| **mean** | **fixed** | 0.242 | 0.088 | 3/5 | 0/5 | 0.787 (11170, 0.999) | 0.218 | 0.053 (10191) | 0 problems / 0 pieces | 5/5 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | musescore | 0.550 | 0.226 | 3/4 ✗ | +1 (+0) ✓ | 0.705 (2536, 1.000) | 0.304 | 0.101 (2263) | OK (parses, bar-sum 0) | yes |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | musescore | 0.403 | 0.130 | 4/4 ✓ | -3 (+0) ✓ | 0.833 (1978, 1.000) | 0.292 | 0.064 (1962) | OK (parses, bar-sum 0) | yes |
| Liszt__Transcendental_Etudes__10__CaoJ03M | musescore | 0.371 | 0.175 | 4/4 ✗ | -4 (+0) ✓ | 0.690 (3386, 1.000) | 0.214 | 0.054 (2693) | OK (parses, bar-sum 0) | yes |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | musescore | 0.384 | 0.079 | 4/4 ✓ | -3 (+0) ✓ | 0.732 (1010, 1.000) | 0.364 | 0.089 (1004) | OK (parses, bar-sum 0) | yes |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | musescore | 0.768 | 0.067 | 4/4 ✓ | +3 (+0) ✓ | 0.713 (2269, 1.000) | 0.591 | 0.033 (2269) | OK (parses, bar-sum 0) | yes |
| **mean** | **musescore** | 0.495 | 0.136 | 3/5 | 5/5 | 0.735 (11179, 1.000) | 0.353 | 0.068 (10191) | bar-sum problems 0 | 5/5 |

## 提案手法

| Piece | Method | beat F1 | downbeat F1 | time sig | key | hand acc (n, coverage) | sub-beat acc | bar-pos acc (n) | checks | MuseScore loads |
|---|---|---|---|---|---|---|---|---|---|---|
| Beethoven__Piano_Sonatas__10-1__Hou02M | ours_midi | 0.318 | 0.144 | 4/4 ✗ | +2 (+1) ✗ | 0.857 (2528, 0.997) | 0.358 | 0.116 (2263) | OK | yes |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | ours_midi | 0.287 | 0.139 | 3/4 ✗ | -3 (+0) ✓ | 0.874 (1970, 0.996) | 0.292 | 0.064 (1962) | OK | yes |
| Liszt__Transcendental_Etudes__10__CaoJ03M | ours_midi | 0.321 | 0.136 | 4/4 ✗ | -4 (+0) ✓ | 0.803 (3376, 0.997) | 0.277 | 0.072 (2693) | OK | yes |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | ours_midi | 0.238 | 0.100 | 4/4 ✓ | -3 (+0) ✓ | 0.866 (1009, 0.999) | 0.253 | 0.059 (1004) | OK | yes |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | ours_midi | 0.369 | 0.132 | 3/4 ✗ | +3 (+0) ✓ | 0.896 (2267, 0.999) | 0.324 | 0.090 (2269) | OK | yes |
| **mean** | **ours_midi** | 0.306 | 0.130 | 1/5 | 4/5 | 0.859 (11150, 0.998) | 0.301 | 0.080 (10191) | 0 problems / 0 pieces | 5/5 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | ours_audio (fold2) | 0.791 | 0.515 | 2/4 ✓ | +2 (+1) ✗ | 0.857 (2524, 0.995) | 0.745 | 0.483 (2263) | OK | yes |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | ours_audio (fold7) | 0.679 | 0.245 | 3/4 ✗ | -3 (+0) ✓ | 0.873 (1960, 0.991) | 0.485 | 0.147 (1962) | OK | yes |
| Liszt__Transcendental_Etudes__10__CaoJ03M | ours_audio (final0) [分割表に無し (final0 使用)] | 0.729 | 0.450 | 2/4 ✓ | -4 (+0) ✓ | 0.804 (3369, 0.995) | 0.469 | 0.314 (2693) | OK | yes |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | ours_audio (fold0) | 0.674 | 0.281 | 2/4 ✗ | -3 (+0) ✓ | 0.865 (1002, 0.992) | 0.601 | 0.224 (1004) | OK | yes |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | ours_audio (fold4) | 0.809 | 0.533 | 2/4 ✗ | +3 (+0) ✓ | 0.894 (2242, 0.988) | 0.592 | 0.175 (2269) | OK | yes |
| **mean** | **ours_audio** | 0.736 | 0.405 | 2/5 | 4/5 | 0.859 (11097, 0.992) | 0.579 | 0.269 (10191) | 0 problems / 0 pieces | 5/5 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | ours_audio_anchored (fold2) | 0.765 | 0.761 | 2/4 ✓ | +2 (+1) ✗ | 0.857 (2530, 0.998) | 0.751 | 0.723 (2263) | OK | yes |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | ours_audio_anchored (fold7) | 0.543 | 0.673 | 3/4 ✗ | -3 (+0) ✓ | 0.873 (1968, 0.995) | 0.443 | 0.209 (1962) | OK | yes |
| Liszt__Transcendental_Etudes__10__CaoJ03M | ours_audio_anchored (final0) [分割表に無し (final0 使用)] | 0.627 | 0.640 | 2/4 ✓ | -4 (+0) ✓ | 0.804 (3380, 0.998) | 0.423 | 0.349 (2693) | OK | yes |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | ours_audio_anchored (fold0) | 0.611 | 0.371 | 2/4 ✗ | -3 (+0) ✓ | 0.866 (1005, 0.995) | 0.586 | 0.282 (1004) | OK | yes |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | ours_audio_anchored (fold4) | 0.823 | 0.746 | 2/4 ✗ | +3 (+0) ✓ | 0.894 (2244, 0.989) | 0.632 | 0.323 (2269) | OK | yes |
| **mean** | **ours_audio_anchored** | 0.674 | 0.638 | 2/5 | 4/5 | 0.859 (11127, 0.995) | 0.567 | 0.377 (10191) | 0 problems / 0 pieces | 5/5 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | ours_default (fold2) | 0.780 | 0.778 | 2/4 ✓ | +1 (+0) ✓ | 0.857 (2529, 0.997) | 0.775 | 0.767 (2263) | OK | yes |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | ours_default (fold7) | 0.520 | 0.768 | 3/4 ✗ | -3 (+0) ✓ | 0.872 (1927, 0.974) | 0.436 | 0.236 (1962) | OK | yes |
| Liszt__Transcendental_Etudes__10__CaoJ03M | ours_default (final0) [分割表に無し (final0 使用)] | 0.629 | 0.588 | 2/4 ✓ | -4 (+0) ✓ | 0.808 (3348, 0.989) | 0.408 | 0.347 (2693) | OK | yes |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | ours_default (fold0) | 0.556 | 0.374 | 2/4 ✗ | -3 (+0) ✓ | 0.866 (1006, 0.996) | 0.596 | 0.316 (1004) | OK | yes |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | ours_default (fold4) | 0.916 | 0.936 | 4/4 ✓ | +3 (+0) ✓ | 0.895 (2269, 1.000) | 0.811 | 0.803 (2269) | OK | yes |
| **mean** | **ours_default** | 0.680 | 0.689 | 3/5 | 5/5 | 0.860 (11079, 0.991) | 0.605 | 0.494 (10191) | 0 problems / 0 pieces | 5/5 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | ours_audio_final0 (参考: 学習データを含む) | 0.897 | 0.529 | 2/4 ✓ | +2 (+1) ✗ | 0.859 (2519, 0.993) | 0.802 | 0.411 (2263) | OK | yes |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | ours_audio_final0 (参考: 学習データを含む) | 0.830 | 0.260 | 4/4 ✓ | -3 (+0) ✓ | 0.873 (1968, 0.995) | 0.626 | 0.239 (1962) | OK | yes |
| Liszt__Transcendental_Etudes__10__CaoJ03M | ours_audio_final0 (参考: 学習データを含む) [分割表に無し (final0 使用)] | 0.729 | 0.450 | 2/4 ✓ | -4 (+0) ✓ | 0.804 (3369, 0.995) | 0.469 | 0.314 (2693) | OK | yes |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | ours_audio_final0 (参考: 学習データを含む) | 0.798 | 0.446 | 2/4 ✗ | -3 (+0) ✓ | 0.866 (1006, 0.996) | 0.712 | 0.274 (1004) | OK | yes |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | ours_audio_final0 (参考: 学習データを含む) | 0.974 | 0.508 | 4/4 ✓ | +3 (+0) ✓ | 0.896 (2267, 0.999) | 0.883 | 0.451 (2269) | OK | yes |
| **mean** | **ours_audio_final0 (参考: 学習データを含む)** | 0.845 | 0.439 | 4/5 | 4/5 | 0.860 (11129, 0.996) | 0.699 | 0.338 (10191) | 0 problems / 0 pieces | 5/5 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | ours_audio_final0_anchored (参考: 学習データを含む) | 0.890 | 0.904 | 2/4 ✓ | +2 (+1) ✗ | 0.858 (2529, 0.997) | 0.860 | 0.851 (2263) | OK | yes |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | ours_audio_final0_anchored (参考: 学習データを含む) | 0.622 | 0.748 | 4/4 ✓ | -3 (+0) ✓ | 0.874 (1976, 0.999) | 0.505 | 0.462 (1962) | OK | yes |
| Liszt__Transcendental_Etudes__10__CaoJ03M | ours_audio_final0_anchored (参考: 学習データを含む) [分割表に無し (final0 使用)] | 0.627 | 0.640 | 2/4 ✓ | -4 (+0) ✓ | 0.804 (3380, 0.998) | 0.423 | 0.349 (2693) | OK | yes |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | ours_audio_final0_anchored (参考: 学習データを含む) | 0.696 | 0.532 | 2/4 ✗ | -3 (+0) ✓ | 0.866 (1006, 0.996) | 0.704 | 0.372 (1004) | OK | yes |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | ours_audio_final0_anchored (参考: 学習データを含む) | 0.916 | 0.942 | 4/4 ✓ | +3 (+0) ✓ | 0.896 (2267, 0.999) | 0.845 | 0.823 (2269) | OK | yes |
| **mean** | **ours_audio_final0_anchored (参考: 学習データを含む)** | 0.750 | 0.753 | 4/5 | 4/5 | 0.859 (11158, 0.998) | 0.667 | 0.571 (10191) | 0 problems / 0 pieces | 5/5 |

## 拍の後処理の変種 (stage 5c / 5d)

| Piece | Method | beat F1 | downbeat F1 | time sig | key | hand acc (n, coverage) | sub-beat acc | bar-pos acc (n) | checks | MuseScore loads |
|---|---|---|---|---|---|---|---|---|---|---|
| Beethoven__Piano_Sonatas__10-1__Hou02M | bt_none_global | 0.791 | 0.515 | 2/4 ✓ | +1 (+0) ✓ | 0.857 (2524, 0.995) | 0.745 | 0.483 (2263) | OK | yes |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | bt_none_global | 0.679 | 0.245 | 3/4 ✗ | -3 (+0) ✓ | 0.873 (1960, 0.991) | 0.485 | 0.147 (1962) | OK | yes |
| Liszt__Transcendental_Etudes__10__CaoJ03M | bt_none_global | 0.729 | 0.450 | 2/4 ✓ | -4 (+0) ✓ | 0.804 (3369, 0.995) | 0.469 | 0.314 (2693) | OK | yes |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | bt_none_global | 0.674 | 0.281 | 2/4 ✗ | -3 (+0) ✓ | 0.865 (1002, 0.992) | 0.601 | 0.224 (1004) | OK | yes |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | bt_none_global | 0.809 | 0.533 | 2/4 ✗ | +3 (+0) ✓ | 0.894 (2242, 0.988) | 0.592 | 0.175 (2269) | OK | yes |
| **mean** | **bt_none_global** | 0.736 | 0.405 | 2/5 | 5/5 | 0.859 (11097, 0.992) | 0.579 | 0.269 (10191) | 0 problems / 0 pieces | 5/5 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | bt_none_anchored | 0.765 | 0.761 | 2/4 ✓ | +1 (+0) ✓ | 0.857 (2530, 0.998) | 0.751 | 0.723 (2263) | OK | yes |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | bt_none_anchored | 0.543 | 0.673 | 3/4 ✗ | -3 (+0) ✓ | 0.873 (1968, 0.995) | 0.443 | 0.209 (1962) | OK | yes |
| Liszt__Transcendental_Etudes__10__CaoJ03M | bt_none_anchored | 0.627 | 0.640 | 2/4 ✓ | -4 (+0) ✓ | 0.804 (3380, 0.998) | 0.423 | 0.349 (2693) | OK | yes |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | bt_none_anchored | 0.611 | 0.371 | 2/4 ✗ | -3 (+0) ✓ | 0.866 (1005, 0.995) | 0.586 | 0.282 (1004) | OK | yes |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | bt_none_anchored | 0.823 | 0.746 | 2/4 ✗ | +3 (+0) ✓ | 0.894 (2244, 0.989) | 0.632 | 0.323 (2269) | OK | yes |
| **mean** | **bt_none_anchored** | 0.674 | 0.638 | 2/5 | 5/5 | 0.859 (11127, 0.995) | 0.567 | 0.377 (10191) | 0 problems / 0 pieces | 5/5 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | bt_dedupe_anchored | 0.774 | 0.765 | 2/4 ✓ | +1 (+0) ✓ | 0.857 (2530, 0.998) | 0.753 | 0.725 (2263) | OK | yes |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | bt_dedupe_anchored | 0.636 | 0.585 | 2/4 ✗ | -3 (+0) ✓ | 0.874 (1962, 0.992) | 0.464 | 0.240 (1962) | OK | yes |
| Liszt__Transcendental_Etudes__10__CaoJ03M | bt_dedupe_anchored | 0.677 | 0.681 | 2/4 ✓ | -4 (+0) ✓ | 0.804 (3376, 0.997) | 0.436 | 0.367 (2693) | OK | yes |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | bt_dedupe_anchored | 0.633 | 0.417 | 2/4 ✗ | -3 (+0) ✓ | 0.866 (1004, 0.994) | 0.585 | 0.284 (1004) | OK | yes |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | bt_dedupe_anchored | 0.821 | 0.746 | 2/4 ✗ | +3 (+0) ✓ | 0.894 (2244, 0.989) | 0.631 | 0.323 (2269) | OK | yes |
| **mean** | **bt_dedupe_anchored** | 0.708 | 0.639 | 2/5 | 5/5 | 0.859 (11116, 0.994) | 0.574 | 0.388 (10191) | 0 problems / 0 pieces | 5/5 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | bt_unify_global | 0.805 | 0.724 | 2/4 ✓ | +1 (+0) ✓ | 0.857 (2529, 0.997) | 0.779 | 0.688 (2263) | OK | yes |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | bt_unify_global | 0.608 | 0.400 | 2/4 ✗ | -3 (+0) ✓ | 0.874 (1925, 0.973) | 0.432 | 0.118 (1962) | OK | yes |
| Liszt__Transcendental_Etudes__10__CaoJ03M | bt_unify_global | 0.758 | 0.497 | 2/4 ✓ | -4 (+0) ✓ | 0.808 (3328, 0.983) | 0.480 | 0.282 (2693) | OK | yes |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | bt_unify_global | 0.602 | 0.210 | 2/4 ✗ | -3 (+0) ✓ | 0.865 (1001, 0.991) | 0.489 | 0.093 (1004) | OK | yes |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | bt_unify_global | 0.809 | 0.505 | 2/4 ✗ | +3 (+0) ✓ | 0.894 (2245, 0.989) | 0.596 | 0.170 (2269) | OK | yes |
| **mean** | **bt_unify_global** | 0.716 | 0.467 | 2/5 | 5/5 | 0.859 (11028, 0.987) | 0.555 | 0.270 (10191) | 0 problems / 0 pieces | 5/5 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | bt_unify_anchored | 0.774 | 0.763 | 2/4 ✓ | +1 (+0) ✓ | 0.857 (2533, 0.999) | 0.749 | 0.724 (2263) | OK | yes |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | bt_unify_anchored | 0.593 | 0.667 | 2/4 ✗ | -3 (+0) ✓ | 0.876 (1944, 0.983) | 0.403 | 0.206 (1962) | OK | yes |
| Liszt__Transcendental_Etudes__10__CaoJ03M | bt_unify_anchored | 0.704 | 0.696 | 2/4 ✓ | -4 (+0) ✓ | 0.804 (3375, 0.997) | 0.462 | 0.400 (2693) | OK | yes |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | bt_unify_anchored | 0.592 | 0.400 | 2/4 ✗ | -3 (+0) ✓ | 0.866 (1004, 0.994) | 0.561 | 0.255 (1004) | OK | yes |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | bt_unify_anchored | 0.821 | 0.746 | 2/4 ✗ | +3 (+0) ✓ | 0.894 (2244, 0.989) | 0.632 | 0.326 (2269) | OK | yes |
| **mean** | **bt_unify_anchored** | 0.697 | 0.654 | 2/5 | 5/5 | 0.859 (11100, 0.992) | 0.561 | 0.382 (10191) | 0 problems / 0 pieces | 5/5 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | dbn_none_global | 0.780 | 0.528 | 4/4 ✗ | +1 (+0) ✓ | 0.857 (2529, 0.997) | 0.775 | 0.382 (2263) | OK | yes |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | dbn_none_global | 0.520 | 0.768 | 3/4 ✗ | -3 (+0) ✓ | 0.872 (1927, 0.974) | 0.436 | 0.236 (1962) | OK | yes |
| Liszt__Transcendental_Etudes__10__CaoJ03M | dbn_none_global | 0.629 | 0.524 | 4/4 ✗ | -4 (+0) ✓ | 0.808 (3348, 0.989) | 0.408 | 0.218 (2693) | OK | yes |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | dbn_none_global | 0.556 | 0.356 | 4/4 ✓ | -3 (+0) ✓ | 0.866 (1006, 0.996) | 0.596 | 0.246 (1004) | OK | yes |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | dbn_none_global | 0.916 | 0.936 | 4/4 ✓ | +3 (+0) ✓ | 0.895 (2269, 1.000) | 0.797 | 0.789 (2269) | OK | yes |
| **mean** | **dbn_none_global** | 0.680 | 0.623 | 2/5 | 5/5 | 0.860 (11079, 0.991) | 0.602 | 0.374 (10191) | 0 problems / 0 pieces | 5/5 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | dbn_none_anchored | 0.780 | 0.528 | 4/4 ✗ | +1 (+0) ✓ | 0.857 (2529, 0.997) | 0.775 | 0.382 (2263) | OK | yes |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | dbn_none_anchored | 0.520 | 0.768 | 3/4 ✗ | -3 (+0) ✓ | 0.872 (1927, 0.974) | 0.436 | 0.236 (1962) | OK | yes |
| Liszt__Transcendental_Etudes__10__CaoJ03M | dbn_none_anchored | 0.629 | 0.524 | 4/4 ✗ | -4 (+0) ✓ | 0.808 (3348, 0.989) | 0.408 | 0.218 (2693) | OK | yes |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | dbn_none_anchored | 0.556 | 0.356 | 4/4 ✓ | -3 (+0) ✓ | 0.866 (1006, 0.996) | 0.596 | 0.246 (1004) | OK | yes |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | dbn_none_anchored | 0.916 | 0.936 | 4/4 ✓ | +3 (+0) ✓ | 0.895 (2269, 1.000) | 0.797 | 0.789 (2269) | OK | yes |
| **mean** | **dbn_none_anchored** | 0.680 | 0.623 | 2/5 | 5/5 | 0.860 (11079, 0.991) | 0.602 | 0.374 (10191) | 0 problems / 0 pieces | 5/5 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | dbn_dedupe_anchored | 0.780 | 0.528 | 4/4 ✗ | +1 (+0) ✓ | 0.857 (2529, 0.997) | 0.775 | 0.382 (2263) | OK | yes |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | dbn_dedupe_anchored | 0.520 | 0.768 | 3/4 ✗ | -3 (+0) ✓ | 0.872 (1927, 0.974) | 0.436 | 0.236 (1962) | OK | yes |
| Liszt__Transcendental_Etudes__10__CaoJ03M | dbn_dedupe_anchored | 0.629 | 0.524 | 4/4 ✗ | -4 (+0) ✓ | 0.808 (3348, 0.989) | 0.408 | 0.218 (2693) | OK | yes |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | dbn_dedupe_anchored | 0.556 | 0.356 | 4/4 ✓ | -3 (+0) ✓ | 0.866 (1006, 0.996) | 0.596 | 0.246 (1004) | OK | yes |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | dbn_dedupe_anchored | 0.916 | 0.936 | 4/4 ✓ | +3 (+0) ✓ | 0.895 (2269, 1.000) | 0.797 | 0.789 (2269) | OK | yes |
| **mean** | **dbn_dedupe_anchored** | 0.680 | 0.623 | 2/5 | 5/5 | 0.860 (11079, 0.991) | 0.602 | 0.374 (10191) | 0 problems / 0 pieces | 5/5 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | hyb_anchored | 0.754 | 0.745 | 2/4 ✓ | +1 (+0) ✓ | 0.857 (2530, 0.998) | 0.743 | 0.714 (2263) | OK | yes |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | hyb_anchored | 0.506 | 0.756 | 3/4 ✗ | -3 (+0) ✓ | 0.873 (1930, 0.976) | 0.430 | 0.232 (1962) | OK | yes |
| Liszt__Transcendental_Etudes__10__CaoJ03M | hyb_anchored | 0.628 | 0.617 | 2/4 ✓ | -4 (+0) ✓ | 0.807 (3354, 0.991) | 0.397 | 0.334 (2693) | OK | yes |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | hyb_anchored | 0.538 | 0.340 | 2/4 ✗ | -3 (+0) ✓ | 0.866 (1006, 0.996) | 0.527 | 0.249 (1004) | OK | yes |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | hyb_anchored | 0.791 | 0.836 | 4/4 ✓ | +3 (+0) ✓ | 0.896 (2268, 1.000) | 0.695 | 0.603 (2269) | OK | yes |
| **mean** | **hyb_anchored** | 0.643 | 0.659 | 3/5 | 5/5 | 0.860 (11088, 0.992) | 0.558 | 0.426 (10191) | 0 problems / 0 pieces | 5/5 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | hyb_global | 0.780 | 0.778 | 2/4 ✓ | +1 (+0) ✓ | 0.857 (2529, 0.997) | 0.775 | 0.766 (2263) | OK | yes |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | hyb_global | 0.520 | 0.768 | 3/4 ✗ | -3 (+0) ✓ | 0.872 (1927, 0.974) | 0.436 | 0.236 (1962) | OK | yes |
| Liszt__Transcendental_Etudes__10__CaoJ03M | hyb_global | 0.629 | 0.588 | 2/4 ✓ | -4 (+0) ✓ | 0.808 (3348, 0.989) | 0.408 | 0.347 (2693) | OK | yes |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | hyb_global | 0.556 | 0.374 | 2/4 ✗ | -3 (+0) ✓ | 0.866 (1006, 0.996) | 0.596 | 0.316 (1004) | OK | yes |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | hyb_global | 0.916 | 0.936 | 4/4 ✓ | +3 (+0) ✓ | 0.895 (2269, 1.000) | 0.797 | 0.789 (2269) | OK | yes |
| **mean** | **hyb_global** | 0.680 | 0.689 | 3/5 | 5/5 | 0.860 (11079, 0.991) | 0.602 | 0.491 (10191) | 0 problems / 0 pieces | 5/5 |

## 上限 (正解拍注釈)

| Piece | Method | beat F1 | downbeat F1 | time sig | key | hand acc (n, coverage) | sub-beat acc | bar-pos acc (n) | checks | MuseScore loads |
|---|---|---|---|---|---|---|---|---|---|---|
| Beethoven__Piano_Sonatas__10-1__Hou02M | oracle | 1.000 | 1.000 | 2/4 ✓ | +1 (+0) ✓ | 0.857 (2532, 0.998) | 0.949 | 0.949 (2263) | OK | yes |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | oracle | 1.000 | 1.000 | 4/4 ✓ | -3 (+0) ✓ | 0.874 (1978, 1.000) | 0.924 | 0.924 (1962) | OK | yes |
| Liszt__Transcendental_Etudes__10__CaoJ03M | oracle | 1.000 | 0.995 | 2/4 ✓ | -4 (+0) ✓ | 0.804 (3373, 0.996) | 0.691 | 0.682 (2693) | OK | yes |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | oracle | 1.000 | 1.000 | 4/4 ✓ | -3 (+0) ✓ | 0.866 (1007, 0.997) | 0.988 | 0.988 (1004) | OK | yes |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | oracle | 1.000 | 1.000 | 4/4 ✓ | +3 (+0) ✓ | 0.896 (2267, 0.999) | 0.909 | 0.909 (2269) | OK | yes |
| **mean** | **oracle** | 1.000 | 0.999 | 5/5 | 5/5 | 0.859 (11157, 0.998) | 0.892 | 0.890 (10191) | 0 problems / 0 pieces | 5/5 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | oracle_fixedhands | 1.000 | 1.000 | 2/4 ✓ | +1 (+0) ✓ | 0.761 (2532, 0.998) | 0.949 | 0.949 (2263) | OK | yes |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | oracle_fixedhands | 1.000 | 1.000 | 4/4 ✓ | -3 (+0) ✓ | 0.865 (1978, 1.000) | 0.924 | 0.924 (1962) | OK | yes |
| Liszt__Transcendental_Etudes__10__CaoJ03M | oracle_fixedhands | 1.000 | 0.995 | 2/4 ✓ | -4 (+0) ✓ | 0.743 (3373, 0.996) | 0.691 | 0.682 (2693) | OK | yes |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | oracle_fixedhands | 1.000 | 1.000 | 4/4 ✓ | -3 (+0) ✓ | 0.730 (1007, 0.997) | 0.988 | 0.988 (1004) | OK | yes |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | oracle_fixedhands | 1.000 | 1.000 | 4/4 ✓ | +3 (+0) ✓ | 0.835 (2267, 0.999) | 0.909 | 0.909 (2269) | OK | yes |
| **mean** | **oracle_fixedhands** | 1.000 | 0.999 | 5/5 | 5/5 | 0.787 (11157, 0.998) | 0.892 | 0.890 (10191) | 0 problems / 0 pieces | 5/5 |

## 可読性の変種 (stage 6c)

| Piece | Method | beat F1 | downbeat F1 | time sig | key | hand acc (n, coverage) | sub-beat acc | bar-pos acc (n) | checks | MuseScore loads |
|---|---|---|---|---|---|---|---|---|---|---|
| Beethoven__Piano_Sonatas__10-1__Hou02M | rd_t0_single_g3 | 0.780 | 0.778 | 2/4 ✓ | +1 (+0) ✓ | 0.857 (2529, 0.997) | 0.775 | 0.766 (2263) | OK | yes |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | rd_t0_single_g3 | 0.520 | 0.768 | 3/4 ✗ | -3 (+0) ✓ | 0.872 (1927, 0.974) | 0.436 | 0.236 (1962) | OK | yes |
| Liszt__Transcendental_Etudes__10__CaoJ03M | rd_t0_single_g3 | 0.629 | 0.588 | 2/4 ✓ | -4 (+0) ✓ | 0.808 (3348, 0.989) | 0.408 | 0.347 (2693) | OK | yes |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | rd_t0_single_g3 | 0.556 | 0.374 | 2/4 ✗ | -3 (+0) ✓ | 0.866 (1006, 0.996) | 0.596 | 0.316 (1004) | OK | yes |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | rd_t0_single_g3 | 0.916 | 0.936 | 4/4 ✓ | +3 (+0) ✓ | 0.895 (2269, 1.000) | 0.797 | 0.789 (2269) | OK | yes |
| **mean** | **rd_t0_single_g3** | 0.680 | 0.689 | 3/5 | 5/5 | 0.860 (11079, 0.991) | 0.602 | 0.491 (10191) | 0 problems / 0 pieces | 5/5 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | rd_none_single_g3 | 0.780 | 0.778 | 2/4 ✓ | +1 (+0) ✓ | 0.857 (2529, 0.997) | 0.778 | 0.769 (2263) | OK | yes |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | rd_none_single_g3 | 0.520 | 0.768 | 3/4 ✗ | -3 (+0) ✓ | 0.872 (1927, 0.974) | 0.443 | 0.236 (1962) | OK | yes |
| Liszt__Transcendental_Etudes__10__CaoJ03M | rd_none_single_g3 | 0.629 | 0.588 | 2/4 ✓ | -4 (+0) ✓ | 0.808 (3349, 0.989) | 0.397 | 0.336 (2693) | OK | yes |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | rd_none_single_g3 | 0.556 | 0.374 | 2/4 ✗ | -3 (+0) ✓ | 0.866 (1006, 0.996) | 0.613 | 0.325 (1004) | OK | yes |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | rd_none_single_g3 | 0.916 | 0.936 | 4/4 ✓ | +3 (+0) ✓ | 0.895 (2269, 1.000) | 0.703 | 0.695 (2269) | OK | yes |
| **mean** | **rd_none_single_g3** | 0.680 | 0.689 | 3/5 | 5/5 | 0.860 (11080, 0.991) | 0.587 | 0.472 (10191) | 0 problems / 0 pieces | 5/5 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | rd_both_single_g3 | 0.780 | 0.778 | 2/4 ✓ | +1 (+0) ✓ | 0.857 (2529, 0.997) | 0.775 | 0.767 (2263) | OK | yes |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | rd_both_single_g3 | 0.520 | 0.768 | 3/4 ✗ | -3 (+0) ✓ | 0.872 (1927, 0.974) | 0.436 | 0.236 (1962) | OK | yes |
| Liszt__Transcendental_Etudes__10__CaoJ03M | rd_both_single_g3 | 0.629 | 0.588 | 2/4 ✓ | -4 (+0) ✓ | 0.808 (3348, 0.989) | 0.408 | 0.347 (2693) | OK | yes |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | rd_both_single_g3 | 0.556 | 0.374 | 2/4 ✗ | -3 (+0) ✓ | 0.866 (1006, 0.996) | 0.596 | 0.316 (1004) | OK | yes |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | rd_both_single_g3 | 0.916 | 0.936 | 4/4 ✓ | +3 (+0) ✓ | 0.895 (2269, 1.000) | 0.811 | 0.803 (2269) | OK | yes |
| **mean** | **rd_both_single_g3** | 0.680 | 0.689 | 3/5 | 5/5 | 0.860 (11079, 0.991) | 0.605 | 0.494 (10191) | 0 problems / 0 pieces | 5/5 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | rd_both_single_g6 | 0.780 | 0.778 | 2/4 ✓ | +1 (+0) ✓ | 0.857 (2529, 0.997) | 0.775 | 0.767 (2263) | OK | yes |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | rd_both_single_g6 | 0.520 | 0.768 | 3/4 ✗ | -3 (+0) ✓ | 0.872 (1927, 0.974) | 0.436 | 0.236 (1962) | OK | yes |
| Liszt__Transcendental_Etudes__10__CaoJ03M | rd_both_single_g6 | 0.629 | 0.588 | 2/4 ✓ | -4 (+0) ✓ | 0.808 (3348, 0.989) | 0.408 | 0.347 (2693) | OK | yes |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | rd_both_single_g6 | 0.556 | 0.374 | 2/4 ✗ | -3 (+0) ✓ | 0.866 (1006, 0.996) | 0.596 | 0.316 (1004) | OK | yes |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | rd_both_single_g6 | 0.916 | 0.936 | 4/4 ✓ | +3 (+0) ✓ | 0.895 (2269, 1.000) | 0.811 | 0.803 (2269) | OK | yes |
| **mean** | **rd_both_single_g6** | 0.680 | 0.689 | 3/5 | 5/5 | 0.860 (11079, 0.991) | 0.605 | 0.494 (10191) | 0 problems / 0 pieces | 5/5 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | rd_both_single_g12 | 0.780 | 0.778 | 2/4 ✓ | +1 (+0) ✓ | 0.857 (2529, 0.997) | 0.775 | 0.767 (2263) | OK | yes |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | rd_both_single_g12 | 0.520 | 0.768 | 3/4 ✗ | -3 (+0) ✓ | 0.872 (1927, 0.974) | 0.436 | 0.236 (1962) | OK | yes |
| Liszt__Transcendental_Etudes__10__CaoJ03M | rd_both_single_g12 | 0.629 | 0.588 | 2/4 ✓ | -4 (+0) ✓ | 0.808 (3348, 0.989) | 0.408 | 0.347 (2693) | OK | yes |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | rd_both_single_g12 | 0.556 | 0.374 | 2/4 ✗ | -3 (+0) ✓ | 0.866 (1006, 0.996) | 0.596 | 0.316 (1004) | OK | yes |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | rd_both_single_g12 | 0.916 | 0.936 | 4/4 ✓ | +3 (+0) ✓ | 0.895 (2269, 1.000) | 0.811 | 0.803 (2269) | OK | yes |
| **mean** | **rd_both_single_g12** | 0.680 | 0.689 | 3/5 | 5/5 | 0.860 (11079, 0.991) | 0.605 | 0.494 (10191) | 0 problems / 0 pieces | 5/5 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | rd_both_sustain3_g3 | 0.780 | 0.778 | 2/4 ✓ | +1 (+0) ✓ | 0.857 (2529, 0.997) | 0.775 | 0.767 (2263) | OK | yes |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | rd_both_sustain3_g3 | 0.520 | 0.768 | 3/4 ✗ | -3 (+0) ✓ | 0.872 (1927, 0.974) | 0.436 | 0.236 (1962) | OK | yes |
| Liszt__Transcendental_Etudes__10__CaoJ03M | rd_both_sustain3_g3 | 0.629 | 0.588 | 2/4 ✓ | -4 (+0) ✓ | 0.808 (3348, 0.989) | 0.408 | 0.347 (2693) | OK | yes |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | rd_both_sustain3_g3 | 0.556 | 0.374 | 2/4 ✗ | -3 (+0) ✓ | 0.866 (1006, 0.996) | 0.596 | 0.316 (1004) | OK | yes |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | rd_both_sustain3_g3 | 0.916 | 0.936 | 4/4 ✓ | +3 (+0) ✓ | 0.895 (2269, 1.000) | 0.811 | 0.803 (2269) | OK | yes |
| **mean** | **rd_both_sustain3_g3** | 0.680 | 0.689 | 3/5 | 5/5 | 0.860 (11079, 0.991) | 0.605 | 0.494 (10191) | 0 problems / 0 pieces | 5/5 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | rd_both_sustain3_g6 | 0.780 | 0.778 | 2/4 ✓ | +1 (+0) ✓ | 0.857 (2529, 0.997) | 0.775 | 0.767 (2263) | OK | yes |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | rd_both_sustain3_g6 | 0.520 | 0.768 | 3/4 ✗ | -3 (+0) ✓ | 0.872 (1927, 0.974) | 0.436 | 0.236 (1962) | OK | yes |
| Liszt__Transcendental_Etudes__10__CaoJ03M | rd_both_sustain3_g6 | 0.629 | 0.588 | 2/4 ✓ | -4 (+0) ✓ | 0.808 (3348, 0.989) | 0.408 | 0.347 (2693) | OK | yes |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | rd_both_sustain3_g6 | 0.556 | 0.374 | 2/4 ✗ | -3 (+0) ✓ | 0.866 (1006, 0.996) | 0.596 | 0.316 (1004) | OK | yes |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | rd_both_sustain3_g6 | 0.916 | 0.936 | 4/4 ✓ | +3 (+0) ✓ | 0.895 (2269, 1.000) | 0.811 | 0.803 (2269) | OK | yes |
| **mean** | **rd_both_sustain3_g6** | 0.680 | 0.689 | 3/5 | 5/5 | 0.860 (11079, 0.991) | 0.605 | 0.494 (10191) | 0 problems / 0 pieces | 5/5 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | rd_both_sustain3_g12 | 0.780 | 0.778 | 2/4 ✓ | +1 (+0) ✓ | 0.857 (2529, 0.997) | 0.775 | 0.767 (2263) | OK | yes |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | rd_both_sustain3_g12 | 0.520 | 0.768 | 3/4 ✗ | -3 (+0) ✓ | 0.872 (1927, 0.974) | 0.436 | 0.236 (1962) | OK | yes |
| Liszt__Transcendental_Etudes__10__CaoJ03M | rd_both_sustain3_g12 | 0.629 | 0.588 | 2/4 ✓ | -4 (+0) ✓ | 0.808 (3348, 0.989) | 0.408 | 0.347 (2693) | OK | yes |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | rd_both_sustain3_g12 | 0.556 | 0.374 | 2/4 ✗ | -3 (+0) ✓ | 0.866 (1006, 0.996) | 0.596 | 0.316 (1004) | OK | yes |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | rd_both_sustain3_g12 | 0.916 | 0.936 | 4/4 ✓ | +3 (+0) ✓ | 0.895 (2269, 1.000) | 0.811 | 0.803 (2269) | OK | yes |
| **mean** | **rd_both_sustain3_g12** | 0.680 | 0.689 | 3/5 | 5/5 | 0.860 (11079, 0.991) | 0.605 | 0.494 (10191) | 0 problems / 0 pieces | 5/5 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | rd_both_sustain6_g3 | 0.780 | 0.778 | 2/4 ✓ | +1 (+0) ✓ | 0.857 (2529, 0.997) | 0.775 | 0.767 (2263) | OK | yes |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | rd_both_sustain6_g3 | 0.520 | 0.768 | 3/4 ✗ | -3 (+0) ✓ | 0.872 (1927, 0.974) | 0.436 | 0.236 (1962) | OK | yes |
| Liszt__Transcendental_Etudes__10__CaoJ03M | rd_both_sustain6_g3 | 0.629 | 0.588 | 2/4 ✓ | -4 (+0) ✓ | 0.808 (3348, 0.989) | 0.408 | 0.347 (2693) | OK | yes |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | rd_both_sustain6_g3 | 0.556 | 0.374 | 2/4 ✗ | -3 (+0) ✓ | 0.866 (1006, 0.996) | 0.596 | 0.316 (1004) | OK | yes |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | rd_both_sustain6_g3 | 0.916 | 0.936 | 4/4 ✓ | +3 (+0) ✓ | 0.895 (2269, 1.000) | 0.811 | 0.803 (2269) | OK | yes |
| **mean** | **rd_both_sustain6_g3** | 0.680 | 0.689 | 3/5 | 5/5 | 0.860 (11079, 0.991) | 0.605 | 0.494 (10191) | 0 problems / 0 pieces | 5/5 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | rd_both_sustain6_g6 | 0.780 | 0.778 | 2/4 ✓ | +1 (+0) ✓ | 0.857 (2529, 0.997) | 0.775 | 0.767 (2263) | OK | yes |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | rd_both_sustain6_g6 | 0.520 | 0.768 | 3/4 ✗ | -3 (+0) ✓ | 0.872 (1927, 0.974) | 0.436 | 0.236 (1962) | OK | yes |
| Liszt__Transcendental_Etudes__10__CaoJ03M | rd_both_sustain6_g6 | 0.629 | 0.588 | 2/4 ✓ | -4 (+0) ✓ | 0.808 (3348, 0.989) | 0.408 | 0.347 (2693) | OK | yes |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | rd_both_sustain6_g6 | 0.556 | 0.374 | 2/4 ✗ | -3 (+0) ✓ | 0.866 (1006, 0.996) | 0.596 | 0.316 (1004) | OK | yes |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | rd_both_sustain6_g6 | 0.916 | 0.936 | 4/4 ✓ | +3 (+0) ✓ | 0.895 (2269, 1.000) | 0.811 | 0.803 (2269) | OK | yes |
| **mean** | **rd_both_sustain6_g6** | 0.680 | 0.689 | 3/5 | 5/5 | 0.860 (11079, 0.991) | 0.605 | 0.494 (10191) | 0 problems / 0 pieces | 5/5 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | rd_both_sustain6_g12 | 0.780 | 0.778 | 2/4 ✓ | +1 (+0) ✓ | 0.857 (2529, 0.997) | 0.775 | 0.767 (2263) | OK | yes |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | rd_both_sustain6_g12 | 0.520 | 0.768 | 3/4 ✗ | -3 (+0) ✓ | 0.872 (1927, 0.974) | 0.436 | 0.236 (1962) | OK | yes |
| Liszt__Transcendental_Etudes__10__CaoJ03M | rd_both_sustain6_g12 | 0.629 | 0.588 | 2/4 ✓ | -4 (+0) ✓ | 0.808 (3348, 0.989) | 0.408 | 0.347 (2693) | OK | yes |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | rd_both_sustain6_g12 | 0.556 | 0.374 | 2/4 ✗ | -3 (+0) ✓ | 0.866 (1006, 0.996) | 0.596 | 0.316 (1004) | OK | yes |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | rd_both_sustain6_g12 | 0.916 | 0.936 | 4/4 ✓ | +3 (+0) ✓ | 0.895 (2269, 1.000) | 0.811 | 0.803 (2269) | OK | yes |
| **mean** | **rd_both_sustain6_g12** | 0.680 | 0.689 | 3/5 | 5/5 | 0.860 (11079, 0.991) | 0.605 | 0.494 (10191) | 0 problems / 0 pieces | 5/5 |

## Key profiles (estimated fifths from this tier's input notes, independent of beats)

| Piece | annotated | krumhansl | temperley | aarden | bellman |
|---|---|---|---|---|---|
| Beethoven__Piano_Sonatas__10-1__Hou02M | +1 | +2 ✗ | +1 ✓ | +1 ✓ | +1 ✓ |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | -3 | -3 ✓ | -3 ✓ | -3 ✓ | -3 ✓ |
| Liszt__Transcendental_Etudes__10__CaoJ03M | -4 | -4 ✓ | -4 ✓ | -5 ✗ | -4 ✓ |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | -3 | -3 ✓ | -3 ✓ | -3 ✓ | -3 ✓ |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | +3 | +3 ✓ | +3 ✓ | +3 ✓ | +3 ✓ |
| **exact matches** | | **4/5** | **5/5** | **4/5** | **5/5** |

Off-grid reference notes (excluded from sub-beat / bar-pos accuracy): Beethoven 273, Chopin 16, Liszt 693, Rachmaninoff 6, Schubert 0.

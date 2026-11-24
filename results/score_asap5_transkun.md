# Score writing on asap5 (tier: transkun)
Input notes: transkun detections with labels transferred by match_notes. Label coverage (labelled / input): Beethoven 97.7%, Chopin 94.3%, Liszt 84.0%, Rachmaninoff 81.3%, Schubert 95.8%.
Mean rows are macro means over pieces. 'ours_audio_final0' is trained on the pieces that have a fold (optimistic reference, not for decisions). Time sig / key: method value, ✓ = equals annotation, key as fifths (difference to annotation).

## ベースライン

| Piece | Method | beat F1 | downbeat F1 | time sig | key | hand acc (n, coverage) | sub-beat acc | bar-pos acc (n) | checks | MuseScore loads |
|---|---|---|---|---|---|---|---|---|---|---|
| Beethoven__Piano_Sonatas__10-1__Hou02M | fixed | 0.246 | 0.106 | 4/4 ✗ | +0 (-1) ✗ | 0.764 (2518, 0.999) | 0.242 | 0.069 (2249) | OK | yes |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | fixed | 0.274 | 0.062 | 4/4 ✓ | +0 (+3) ✗ | 0.865 (1964, 0.998) | 0.221 | 0.033 (1952) | OK | yes |
| Liszt__Transcendental_Etudes__10__CaoJ03M | fixed | 0.226 | 0.109 | 4/4 ✗ | +0 (+4) ✗ | 0.743 (3319, 1.000) | 0.173 | 0.043 (2646) | OK | yes |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | fixed | 0.225 | 0.117 | 4/4 ✓ | +0 (+3) ✗ | 0.727 (984, 1.000) | 0.258 | 0.064 (978) | OK | yes |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | fixed | 0.238 | 0.047 | 4/4 ✓ | +0 (-3) ✗ | 0.835 (2237, 1.000) | 0.190 | 0.055 (2237) | OK | yes |
| **mean** | **fixed** | 0.242 | 0.088 | 3/5 | 0/5 | 0.787 (11022, 1.000) | 0.217 | 0.053 (10062) | 0 problems / 0 pieces | 5/5 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | musescore | 0.533 | 0.191 | 4/4 ✗ | +1 (+0) ✓ | 0.691 (2520, 1.000) | 0.308 | 0.074 (2249) | OK (parses, bar-sum 0) | yes |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | musescore | 0.299 | 0.130 | 4/4 ✓ | -3 (+0) ✓ | 0.883 (1967, 1.000) | 0.219 | 0.059 (1952) | OK (parses, bar-sum 0) | yes |
| Liszt__Transcendental_Etudes__10__CaoJ03M | musescore | 0.404 | 0.165 | 3/4 ✗ | -4 (+0) ✓ | 0.675 (3319, 1.000) | 0.351 | 0.128 (2646) | OK (parses, bar-sum 0) | yes |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | musescore | 0.420 | 0.136 | 4/4 ✓ | -3 (+0) ✓ | 0.760 (984, 1.000) | 0.319 | 0.079 (978) | OK (parses, bar-sum 0) | yes |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | musescore | 0.763 | 0.403 | 4/4 ✓ | +3 (+0) ✓ | 0.721 (2237, 1.000) | 0.595 | 0.288 (2237) | OK (parses, bar-sum 0) | yes |
| **mean** | **musescore** | 0.484 | 0.205 | 3/5 | 5/5 | 0.746 (11027, 1.000) | 0.358 | 0.126 (10062) | bar-sum problems 0 | 5/5 |

## 提案手法

| Piece | Method | beat F1 | downbeat F1 | time sig | key | hand acc (n, coverage) | sub-beat acc | bar-pos acc (n) | checks | MuseScore loads |
|---|---|---|---|---|---|---|---|---|---|---|
| Beethoven__Piano_Sonatas__10-1__Hou02M | ours_midi | 0.318 | 0.098 | 4/4 ✗ | +2 (+1) ✗ | 0.856 (2514, 0.998) | 0.351 | 0.083 (2249) | OK | yes |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | ours_midi | 0.303 | 0.162 | 3/4 ✗ | -3 (+0) ✓ | 0.873 (1962, 0.997) | 0.297 | 0.068 (1952) | OK | yes |
| Liszt__Transcendental_Etudes__10__CaoJ03M | ours_midi | 0.330 | 0.129 | 4/4 ✗ | -4 (+0) ✓ | 0.805 (3315, 0.999) | 0.300 | 0.072 (2646) | OK | yes |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | ours_midi | 0.237 | 0.055 | 3/4 ✗ | -3 (+0) ✓ | 0.865 (983, 0.999) | 0.251 | 0.041 (978) | OK | yes |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | ours_midi | 0.369 | 0.132 | 3/4 ✗ | +3 (+0) ✓ | 0.900 (2235, 0.999) | 0.324 | 0.089 (2237) | OK | yes |
| **mean** | **ours_midi** | 0.312 | 0.115 | 0/5 | 4/5 | 0.860 (11009, 0.998) | 0.304 | 0.071 (10062) | 0 problems / 0 pieces | 5/5 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | ours_audio (fold2) | 0.791 | 0.515 | 2/4 ✓ | +2 (+1) ✗ | 0.855 (2509, 0.996) | 0.744 | 0.482 (2249) | OK | yes |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | ours_audio (fold7) | 0.679 | 0.245 | 3/4 ✗ | -3 (+0) ✓ | 0.873 (1948, 0.990) | 0.485 | 0.144 (1952) | OK | yes |
| Liszt__Transcendental_Etudes__10__CaoJ03M | ours_audio (final0) [分割表に無し (final0 使用)] | 0.729 | 0.450 | 2/4 ✓ | -4 (+0) ✓ | 0.806 (3305, 0.996) | 0.476 | 0.319 (2646) | OK | yes |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | ours_audio (fold0) | 0.674 | 0.281 | 2/4 ✗ | -3 (+0) ✓ | 0.864 (980, 0.996) | 0.598 | 0.224 (978) | OK | yes |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | ours_audio (fold4) | 0.809 | 0.533 | 2/4 ✗ | +3 (+0) ✓ | 0.898 (2210, 0.988) | 0.589 | 0.174 (2237) | OK | yes |
| **mean** | **ours_audio** | 0.736 | 0.405 | 2/5 | 4/5 | 0.859 (10952, 0.993) | 0.578 | 0.269 (10062) | 0 problems / 0 pieces | 5/5 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | ours_audio_anchored (fold2) | 0.765 | 0.761 | 2/4 ✓ | +2 (+1) ✗ | 0.856 (2514, 0.998) | 0.750 | 0.722 (2249) | OK | yes |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | ours_audio_anchored (fold7) | 0.543 | 0.673 | 3/4 ✗ | -3 (+0) ✓ | 0.873 (1959, 0.996) | 0.445 | 0.211 (1952) | OK | yes |
| Liszt__Transcendental_Etudes__10__CaoJ03M | ours_audio_anchored (final0) [分割表に無し (final0 使用)] | 0.627 | 0.640 | 2/4 ✓ | -4 (+0) ✓ | 0.806 (3314, 0.998) | 0.423 | 0.350 (2646) | OK | yes |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | ours_audio_anchored (fold0) | 0.611 | 0.371 | 2/4 ✗ | -3 (+0) ✓ | 0.865 (982, 0.998) | 0.590 | 0.282 (978) | OK | yes |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | ours_audio_anchored (fold4) | 0.823 | 0.746 | 2/4 ✗ | +3 (+0) ✓ | 0.898 (2212, 0.989) | 0.631 | 0.324 (2237) | OK | yes |
| **mean** | **ours_audio_anchored** | 0.674 | 0.638 | 2/5 | 4/5 | 0.859 (10981, 0.996) | 0.568 | 0.378 (10062) | 0 problems / 0 pieces | 5/5 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | ours_default (fold2) | 0.780 | 0.778 | 2/4 ✓ | +1 (+0) ✓ | 0.856 (2513, 0.997) | 0.775 | 0.767 (2249) | OK | yes |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | ours_default (fold7) | 0.520 | 0.768 | 3/4 ✗ | -3 (+0) ✓ | 0.871 (1921, 0.977) | 0.434 | 0.235 (1952) | OK | yes |
| Liszt__Transcendental_Etudes__10__CaoJ03M | ours_default (final0) [分割表に無し (final0 使用)] | 0.629 | 0.588 | 2/4 ✓ | -4 (+0) ✓ | 0.809 (3289, 0.991) | 0.408 | 0.346 (2646) | OK | yes |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | ours_default (fold0) | 0.556 | 0.374 | 2/4 ✗ | -3 (+0) ✓ | 0.865 (982, 0.998) | 0.595 | 0.315 (978) | OK | yes |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | ours_default (fold4) | 0.916 | 0.936 | 4/4 ✓ | +3 (+0) ✓ | 0.899 (2237, 1.000) | 0.808 | 0.801 (2237) | OK | yes |
| **mean** | **ours_default** | 0.680 | 0.689 | 3/5 | 5/5 | 0.860 (10942, 0.993) | 0.604 | 0.493 (10062) | 0 problems / 0 pieces | 5/5 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | ours_audio_final0 (参考: 学習データを含む) | 0.897 | 0.529 | 2/4 ✓ | +2 (+1) ✗ | 0.858 (2505, 0.994) | 0.804 | 0.413 (2249) | OK | yes |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | ours_audio_final0 (参考: 学習データを含む) | 0.830 | 0.260 | 4/4 ✓ | -3 (+0) ✓ | 0.873 (1956, 0.994) | 0.629 | 0.242 (1952) | OK | yes |
| Liszt__Transcendental_Etudes__10__CaoJ03M | ours_audio_final0 (参考: 学習データを含む) [分割表に無し (final0 使用)] | 0.729 | 0.450 | 2/4 ✓ | -4 (+0) ✓ | 0.806 (3305, 0.996) | 0.476 | 0.319 (2646) | OK | yes |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | ours_audio_final0 (参考: 学習データを含む) | 0.798 | 0.446 | 2/4 ✗ | -3 (+0) ✓ | 0.865 (982, 0.998) | 0.713 | 0.271 (978) | OK | yes |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | ours_audio_final0 (参考: 学習データを含む) | 0.974 | 0.508 | 4/4 ✓ | +3 (+0) ✓ | 0.900 (2235, 0.999) | 0.878 | 0.447 (2237) | OK | yes |
| **mean** | **ours_audio_final0 (参考: 学習データを含む)** | 0.845 | 0.439 | 4/5 | 4/5 | 0.860 (10983, 0.996) | 0.700 | 0.338 (10062) | 0 problems / 0 pieces | 5/5 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | ours_audio_final0_anchored (参考: 学習データを含む) | 0.890 | 0.904 | 2/4 ✓ | +2 (+1) ✗ | 0.856 (2515, 0.998) | 0.862 | 0.852 (2249) | OK | yes |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | ours_audio_final0_anchored (参考: 学習データを含む) | 0.622 | 0.748 | 4/4 ✓ | -3 (+0) ✓ | 0.873 (1963, 0.998) | 0.515 | 0.471 (1952) | OK | yes |
| Liszt__Transcendental_Etudes__10__CaoJ03M | ours_audio_final0_anchored (参考: 学習データを含む) [分割表に無し (final0 使用)] | 0.627 | 0.640 | 2/4 ✓ | -4 (+0) ✓ | 0.806 (3314, 0.998) | 0.423 | 0.350 (2646) | OK | yes |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | ours_audio_final0_anchored (参考: 学習データを含む) | 0.696 | 0.532 | 2/4 ✗ | -3 (+0) ✓ | 0.865 (982, 0.998) | 0.704 | 0.372 (978) | OK | yes |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | ours_audio_final0_anchored (参考: 学習データを含む) | 0.916 | 0.942 | 4/4 ✓ | +3 (+0) ✓ | 0.899 (2236, 1.000) | 0.841 | 0.818 (2237) | OK | yes |
| **mean** | **ours_audio_final0_anchored (参考: 学習データを含む)** | 0.750 | 0.753 | 4/5 | 4/5 | 0.860 (11010, 0.998) | 0.669 | 0.573 (10062) | 0 problems / 0 pieces | 5/5 |

## 拍の後処理の変種 (stage 5c / 5d)

| Piece | Method | beat F1 | downbeat F1 | time sig | key | hand acc (n, coverage) | sub-beat acc | bar-pos acc (n) | checks | MuseScore loads |
|---|---|---|---|---|---|---|---|---|---|---|
| Beethoven__Piano_Sonatas__10-1__Hou02M | bt_none_global | 0.791 | 0.515 | 2/4 ✓ | +1 (+0) ✓ | 0.855 (2509, 0.996) | 0.744 | 0.482 (2249) | OK | yes |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | bt_none_global | 0.679 | 0.245 | 3/4 ✗ | -3 (+0) ✓ | 0.873 (1948, 0.990) | 0.485 | 0.144 (1952) | OK | yes |
| Liszt__Transcendental_Etudes__10__CaoJ03M | bt_none_global | 0.729 | 0.450 | 2/4 ✓ | -4 (+0) ✓ | 0.806 (3305, 0.996) | 0.476 | 0.319 (2646) | OK | yes |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | bt_none_global | 0.674 | 0.281 | 2/4 ✗ | -3 (+0) ✓ | 0.864 (980, 0.996) | 0.598 | 0.224 (978) | OK | yes |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | bt_none_global | 0.809 | 0.533 | 2/4 ✗ | +3 (+0) ✓ | 0.898 (2210, 0.988) | 0.589 | 0.174 (2237) | OK | yes |
| **mean** | **bt_none_global** | 0.736 | 0.405 | 2/5 | 5/5 | 0.859 (10952, 0.993) | 0.578 | 0.269 (10062) | 0 problems / 0 pieces | 5/5 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | bt_none_anchored | 0.765 | 0.761 | 2/4 ✓ | +1 (+0) ✓ | 0.856 (2514, 0.998) | 0.750 | 0.722 (2249) | OK | yes |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | bt_none_anchored | 0.543 | 0.673 | 3/4 ✗ | -3 (+0) ✓ | 0.873 (1959, 0.996) | 0.445 | 0.211 (1952) | OK | yes |
| Liszt__Transcendental_Etudes__10__CaoJ03M | bt_none_anchored | 0.627 | 0.640 | 2/4 ✓ | -4 (+0) ✓ | 0.806 (3314, 0.998) | 0.423 | 0.350 (2646) | OK | yes |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | bt_none_anchored | 0.611 | 0.371 | 2/4 ✗ | -3 (+0) ✓ | 0.865 (982, 0.998) | 0.590 | 0.282 (978) | OK | yes |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | bt_none_anchored | 0.823 | 0.746 | 2/4 ✗ | +3 (+0) ✓ | 0.898 (2212, 0.989) | 0.631 | 0.324 (2237) | OK | yes |
| **mean** | **bt_none_anchored** | 0.674 | 0.638 | 2/5 | 5/5 | 0.859 (10981, 0.996) | 0.568 | 0.378 (10062) | 0 problems / 0 pieces | 5/5 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | bt_dedupe_anchored | 0.774 | 0.765 | 2/4 ✓ | +1 (+0) ✓ | 0.856 (2514, 0.998) | 0.753 | 0.725 (2249) | OK | yes |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | bt_dedupe_anchored | 0.636 | 0.585 | 2/4 ✗ | -3 (+0) ✓ | 0.873 (1951, 0.992) | 0.464 | 0.239 (1952) | OK | yes |
| Liszt__Transcendental_Etudes__10__CaoJ03M | bt_dedupe_anchored | 0.677 | 0.681 | 2/4 ✓ | -4 (+0) ✓ | 0.806 (3312, 0.998) | 0.437 | 0.367 (2646) | OK | yes |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | bt_dedupe_anchored | 0.633 | 0.417 | 2/4 ✗ | -3 (+0) ✓ | 0.865 (982, 0.998) | 0.589 | 0.285 (978) | OK | yes |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | bt_dedupe_anchored | 0.821 | 0.746 | 2/4 ✗ | +3 (+0) ✓ | 0.898 (2212, 0.989) | 0.630 | 0.323 (2237) | OK | yes |
| **mean** | **bt_dedupe_anchored** | 0.708 | 0.639 | 2/5 | 5/5 | 0.859 (10971, 0.995) | 0.575 | 0.388 (10062) | 0 problems / 0 pieces | 5/5 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | bt_unify_global | 0.805 | 0.724 | 2/4 ✓ | +1 (+0) ✓ | 0.856 (2514, 0.998) | 0.779 | 0.688 (2249) | OK | yes |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | bt_unify_global | 0.608 | 0.400 | 2/4 ✗ | -3 (+0) ✓ | 0.873 (1911, 0.972) | 0.429 | 0.117 (1952) | OK | yes |
| Liszt__Transcendental_Etudes__10__CaoJ03M | bt_unify_global | 0.761 | 0.497 | 2/4 ✓ | -4 (+0) ✓ | 0.810 (3264, 0.983) | 0.484 | 0.284 (2646) | OK | yes |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | bt_unify_global | 0.602 | 0.210 | 2/4 ✗ | -3 (+0) ✓ | 0.864 (978, 0.994) | 0.487 | 0.092 (978) | OK | yes |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | bt_unify_global | 0.809 | 0.505 | 2/4 ✗ | +3 (+0) ✓ | 0.898 (2213, 0.989) | 0.593 | 0.169 (2237) | OK | yes |
| **mean** | **bt_unify_global** | 0.717 | 0.467 | 2/5 | 5/5 | 0.860 (10880, 0.987) | 0.554 | 0.270 (10062) | 0 problems / 0 pieces | 5/5 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | bt_unify_anchored | 0.774 | 0.763 | 2/4 ✓ | +1 (+0) ✓ | 0.856 (2517, 0.999) | 0.749 | 0.724 (2249) | OK | yes |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | bt_unify_anchored | 0.593 | 0.667 | 2/4 ✗ | -3 (+0) ✓ | 0.875 (1929, 0.981) | 0.401 | 0.205 (1952) | OK | yes |
| Liszt__Transcendental_Etudes__10__CaoJ03M | bt_unify_anchored | 0.706 | 0.696 | 2/4 ✓ | -4 (+0) ✓ | 0.805 (3309, 0.997) | 0.466 | 0.401 (2646) | OK | yes |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | bt_unify_anchored | 0.592 | 0.400 | 2/4 ✗ | -3 (+0) ✓ | 0.865 (982, 0.998) | 0.565 | 0.255 (978) | OK | yes |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | bt_unify_anchored | 0.821 | 0.746 | 2/4 ✗ | +3 (+0) ✓ | 0.898 (2212, 0.989) | 0.629 | 0.326 (2237) | OK | yes |
| **mean** | **bt_unify_anchored** | 0.697 | 0.654 | 2/5 | 5/5 | 0.860 (10949, 0.993) | 0.562 | 0.382 (10062) | 0 problems / 0 pieces | 5/5 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | dbn_none_global | 0.780 | 0.528 | 4/4 ✗ | +1 (+0) ✓ | 0.856 (2513, 0.997) | 0.774 | 0.383 (2249) | OK | yes |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | dbn_none_global | 0.520 | 0.768 | 3/4 ✗ | -3 (+0) ✓ | 0.871 (1921, 0.977) | 0.434 | 0.235 (1952) | OK | yes |
| Liszt__Transcendental_Etudes__10__CaoJ03M | dbn_none_global | 0.629 | 0.524 | 4/4 ✗ | -4 (+0) ✓ | 0.809 (3289, 0.991) | 0.408 | 0.219 (2646) | OK | yes |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | dbn_none_global | 0.556 | 0.356 | 4/4 ✓ | -3 (+0) ✓ | 0.865 (982, 0.998) | 0.595 | 0.251 (978) | OK | yes |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | dbn_none_global | 0.916 | 0.936 | 4/4 ✓ | +3 (+0) ✓ | 0.899 (2236, 1.000) | 0.795 | 0.788 (2237) | OK | yes |
| **mean** | **dbn_none_global** | 0.680 | 0.623 | 2/5 | 5/5 | 0.860 (10941, 0.992) | 0.601 | 0.375 (10062) | 0 problems / 0 pieces | 5/5 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | dbn_none_anchored | 0.780 | 0.528 | 4/4 ✗ | +1 (+0) ✓ | 0.856 (2513, 0.997) | 0.774 | 0.383 (2249) | OK | yes |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | dbn_none_anchored | 0.520 | 0.768 | 3/4 ✗ | -3 (+0) ✓ | 0.871 (1921, 0.977) | 0.434 | 0.235 (1952) | OK | yes |
| Liszt__Transcendental_Etudes__10__CaoJ03M | dbn_none_anchored | 0.629 | 0.524 | 4/4 ✗ | -4 (+0) ✓ | 0.809 (3289, 0.991) | 0.408 | 0.219 (2646) | OK | yes |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | dbn_none_anchored | 0.556 | 0.356 | 4/4 ✓ | -3 (+0) ✓ | 0.865 (982, 0.998) | 0.595 | 0.251 (978) | OK | yes |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | dbn_none_anchored | 0.916 | 0.936 | 4/4 ✓ | +3 (+0) ✓ | 0.899 (2236, 1.000) | 0.795 | 0.788 (2237) | OK | yes |
| **mean** | **dbn_none_anchored** | 0.680 | 0.623 | 2/5 | 5/5 | 0.860 (10941, 0.992) | 0.601 | 0.375 (10062) | 0 problems / 0 pieces | 5/5 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | dbn_dedupe_anchored | 0.780 | 0.528 | 4/4 ✗ | +1 (+0) ✓ | 0.856 (2513, 0.997) | 0.774 | 0.383 (2249) | OK | yes |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | dbn_dedupe_anchored | 0.520 | 0.768 | 3/4 ✗ | -3 (+0) ✓ | 0.871 (1921, 0.977) | 0.434 | 0.235 (1952) | OK | yes |
| Liszt__Transcendental_Etudes__10__CaoJ03M | dbn_dedupe_anchored | 0.629 | 0.524 | 4/4 ✗ | -4 (+0) ✓ | 0.809 (3289, 0.991) | 0.408 | 0.219 (2646) | OK | yes |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | dbn_dedupe_anchored | 0.556 | 0.356 | 4/4 ✓ | -3 (+0) ✓ | 0.865 (982, 0.998) | 0.595 | 0.251 (978) | OK | yes |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | dbn_dedupe_anchored | 0.916 | 0.936 | 4/4 ✓ | +3 (+0) ✓ | 0.899 (2236, 1.000) | 0.795 | 0.788 (2237) | OK | yes |
| **mean** | **dbn_dedupe_anchored** | 0.680 | 0.623 | 2/5 | 5/5 | 0.860 (10941, 0.992) | 0.601 | 0.375 (10062) | 0 problems / 0 pieces | 5/5 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | hyb_anchored | 0.754 | 0.745 | 2/4 ✓ | +1 (+0) ✓ | 0.856 (2514, 0.998) | 0.743 | 0.714 (2249) | OK | yes |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | hyb_anchored | 0.506 | 0.756 | 3/4 ✗ | -3 (+0) ✓ | 0.872 (1923, 0.978) | 0.428 | 0.231 (1952) | OK | yes |
| Liszt__Transcendental_Etudes__10__CaoJ03M | hyb_anchored | 0.628 | 0.617 | 2/4 ✓ | -4 (+0) ✓ | 0.809 (3294, 0.992) | 0.396 | 0.333 (2646) | OK | yes |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | hyb_anchored | 0.538 | 0.340 | 2/4 ✗ | -3 (+0) ✓ | 0.865 (982, 0.998) | 0.532 | 0.251 (978) | OK | yes |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | hyb_anchored | 0.791 | 0.836 | 4/4 ✓ | +3 (+0) ✓ | 0.899 (2236, 1.000) | 0.697 | 0.603 (2237) | OK | yes |
| **mean** | **hyb_anchored** | 0.643 | 0.659 | 3/5 | 5/5 | 0.860 (10949, 0.993) | 0.559 | 0.426 (10062) | 0 problems / 0 pieces | 5/5 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | hyb_global | 0.780 | 0.778 | 2/4 ✓ | +1 (+0) ✓ | 0.856 (2513, 0.997) | 0.774 | 0.766 (2249) | OK | yes |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | hyb_global | 0.520 | 0.768 | 3/4 ✗ | -3 (+0) ✓ | 0.871 (1921, 0.977) | 0.434 | 0.235 (1952) | OK | yes |
| Liszt__Transcendental_Etudes__10__CaoJ03M | hyb_global | 0.629 | 0.588 | 2/4 ✓ | -4 (+0) ✓ | 0.809 (3289, 0.991) | 0.408 | 0.346 (2646) | OK | yes |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | hyb_global | 0.556 | 0.374 | 2/4 ✗ | -3 (+0) ✓ | 0.865 (982, 0.998) | 0.595 | 0.315 (978) | OK | yes |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | hyb_global | 0.916 | 0.936 | 4/4 ✓ | +3 (+0) ✓ | 0.899 (2236, 1.000) | 0.795 | 0.788 (2237) | OK | yes |
| **mean** | **hyb_global** | 0.680 | 0.689 | 3/5 | 5/5 | 0.860 (10941, 0.992) | 0.601 | 0.490 (10062) | 0 problems / 0 pieces | 5/5 |

## 上限 (正解拍注釈)

| Piece | Method | beat F1 | downbeat F1 | time sig | key | hand acc (n, coverage) | sub-beat acc | bar-pos acc (n) | checks | MuseScore loads |
|---|---|---|---|---|---|---|---|---|---|---|
| Beethoven__Piano_Sonatas__10-1__Hou02M | oracle | 1.000 | 1.000 | 2/4 ✓ | +1 (+0) ✓ | 0.856 (2515, 0.998) | 0.950 | 0.950 (2249) | OK | yes |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | oracle | 1.000 | 1.000 | 4/4 ✓ | -3 (+0) ✓ | 0.873 (1967, 1.000) | 0.925 | 0.925 (1952) | OK | yes |
| Liszt__Transcendental_Etudes__10__CaoJ03M | oracle | 1.000 | 0.995 | 2/4 ✓ | -4 (+0) ✓ | 0.806 (3306, 0.996) | 0.693 | 0.685 (2646) | OK | yes |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | oracle | 1.000 | 1.000 | 4/4 ✓ | -3 (+0) ✓ | 0.865 (983, 0.999) | 0.988 | 0.988 (978) | OK | yes |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | oracle | 1.000 | 1.000 | 4/4 ✓ | +3 (+0) ✓ | 0.900 (2235, 0.999) | 0.908 | 0.908 (2237) | OK | yes |
| **mean** | **oracle** | 1.000 | 0.999 | 5/5 | 5/5 | 0.860 (11006, 0.998) | 0.893 | 0.891 (10062) | 0 problems / 0 pieces | 5/5 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | oracle_fixedhands | 1.000 | 1.000 | 2/4 ✓ | +1 (+0) ✓ | 0.763 (2515, 0.998) | 0.950 | 0.950 (2249) | OK | yes |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | oracle_fixedhands | 1.000 | 1.000 | 4/4 ✓ | -3 (+0) ✓ | 0.865 (1967, 1.000) | 0.925 | 0.925 (1952) | OK | yes |
| Liszt__Transcendental_Etudes__10__CaoJ03M | oracle_fixedhands | 1.000 | 0.995 | 2/4 ✓ | -4 (+0) ✓ | 0.743 (3306, 0.996) | 0.693 | 0.685 (2646) | OK | yes |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | oracle_fixedhands | 1.000 | 1.000 | 4/4 ✓ | -3 (+0) ✓ | 0.726 (983, 0.999) | 0.988 | 0.988 (978) | OK | yes |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | oracle_fixedhands | 1.000 | 1.000 | 4/4 ✓ | +3 (+0) ✓ | 0.835 (2235, 0.999) | 0.908 | 0.908 (2237) | OK | yes |
| **mean** | **oracle_fixedhands** | 1.000 | 0.999 | 5/5 | 5/5 | 0.786 (11006, 0.998) | 0.893 | 0.891 (10062) | 0 problems / 0 pieces | 5/5 |

## 可読性の変種 (stage 6c)

| Piece | Method | beat F1 | downbeat F1 | time sig | key | hand acc (n, coverage) | sub-beat acc | bar-pos acc (n) | checks | MuseScore loads |
|---|---|---|---|---|---|---|---|---|---|---|
| Beethoven__Piano_Sonatas__10-1__Hou02M | rd_t0_single_g3 | 0.780 | 0.778 | 2/4 ✓ | +1 (+0) ✓ | 0.856 (2513, 0.997) | 0.774 | 0.766 (2249) | OK | yes |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | rd_t0_single_g3 | 0.520 | 0.768 | 3/4 ✗ | -3 (+0) ✓ | 0.871 (1921, 0.977) | 0.434 | 0.235 (1952) | OK | yes |
| Liszt__Transcendental_Etudes__10__CaoJ03M | rd_t0_single_g3 | 0.629 | 0.588 | 2/4 ✓ | -4 (+0) ✓ | 0.809 (3289, 0.991) | 0.408 | 0.346 (2646) | OK | yes |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | rd_t0_single_g3 | 0.556 | 0.374 | 2/4 ✗ | -3 (+0) ✓ | 0.865 (982, 0.998) | 0.595 | 0.315 (978) | OK | yes |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | rd_t0_single_g3 | 0.916 | 0.936 | 4/4 ✓ | +3 (+0) ✓ | 0.899 (2236, 1.000) | 0.795 | 0.788 (2237) | OK | yes |
| **mean** | **rd_t0_single_g3** | 0.680 | 0.689 | 3/5 | 5/5 | 0.860 (10941, 0.992) | 0.601 | 0.490 (10062) | 0 problems / 0 pieces | 5/5 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | rd_none_single_g3 | 0.780 | 0.778 | 2/4 ✓ | +1 (+0) ✓ | 0.856 (2513, 0.997) | 0.777 | 0.769 (2249) | OK | yes |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | rd_none_single_g3 | 0.520 | 0.768 | 3/4 ✗ | -3 (+0) ✓ | 0.871 (1921, 0.977) | 0.441 | 0.235 (1952) | OK | yes |
| Liszt__Transcendental_Etudes__10__CaoJ03M | rd_none_single_g3 | 0.629 | 0.588 | 2/4 ✓ | -4 (+0) ✓ | 0.809 (3290, 0.991) | 0.398 | 0.337 (2646) | OK | yes |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | rd_none_single_g3 | 0.556 | 0.374 | 2/4 ✗ | -3 (+0) ✓ | 0.865 (982, 0.998) | 0.609 | 0.322 (978) | OK | yes |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | rd_none_single_g3 | 0.916 | 0.936 | 4/4 ✓ | +3 (+0) ✓ | 0.899 (2237, 1.000) | 0.703 | 0.696 (2237) | OK | yes |
| **mean** | **rd_none_single_g3** | 0.680 | 0.689 | 3/5 | 5/5 | 0.860 (10943, 0.993) | 0.586 | 0.472 (10062) | 0 problems / 0 pieces | 5/5 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | rd_both_single_g3 | 0.780 | 0.778 | 2/4 ✓ | +1 (+0) ✓ | 0.856 (2513, 0.997) | 0.775 | 0.767 (2249) | OK | yes |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | rd_both_single_g3 | 0.520 | 0.768 | 3/4 ✗ | -3 (+0) ✓ | 0.871 (1921, 0.977) | 0.434 | 0.235 (1952) | OK | yes |
| Liszt__Transcendental_Etudes__10__CaoJ03M | rd_both_single_g3 | 0.629 | 0.588 | 2/4 ✓ | -4 (+0) ✓ | 0.809 (3289, 0.991) | 0.408 | 0.346 (2646) | OK | yes |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | rd_both_single_g3 | 0.556 | 0.374 | 2/4 ✗ | -3 (+0) ✓ | 0.865 (982, 0.998) | 0.595 | 0.315 (978) | OK | yes |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | rd_both_single_g3 | 0.916 | 0.936 | 4/4 ✓ | +3 (+0) ✓ | 0.899 (2237, 1.000) | 0.808 | 0.801 (2237) | OK | yes |
| **mean** | **rd_both_single_g3** | 0.680 | 0.689 | 3/5 | 5/5 | 0.860 (10942, 0.993) | 0.604 | 0.493 (10062) | 0 problems / 0 pieces | 5/5 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | rd_both_single_g6 | 0.780 | 0.778 | 2/4 ✓ | +1 (+0) ✓ | 0.856 (2513, 0.997) | 0.775 | 0.767 (2249) | OK | yes |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | rd_both_single_g6 | 0.520 | 0.768 | 3/4 ✗ | -3 (+0) ✓ | 0.871 (1921, 0.977) | 0.434 | 0.235 (1952) | OK | yes |
| Liszt__Transcendental_Etudes__10__CaoJ03M | rd_both_single_g6 | 0.629 | 0.588 | 2/4 ✓ | -4 (+0) ✓ | 0.809 (3289, 0.991) | 0.408 | 0.346 (2646) | OK | yes |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | rd_both_single_g6 | 0.556 | 0.374 | 2/4 ✗ | -3 (+0) ✓ | 0.865 (982, 0.998) | 0.595 | 0.315 (978) | OK | yes |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | rd_both_single_g6 | 0.916 | 0.936 | 4/4 ✓ | +3 (+0) ✓ | 0.899 (2237, 1.000) | 0.808 | 0.801 (2237) | OK | yes |
| **mean** | **rd_both_single_g6** | 0.680 | 0.689 | 3/5 | 5/5 | 0.860 (10942, 0.993) | 0.604 | 0.493 (10062) | 0 problems / 0 pieces | 5/5 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | rd_both_single_g12 | 0.780 | 0.778 | 2/4 ✓ | +1 (+0) ✓ | 0.856 (2513, 0.997) | 0.775 | 0.767 (2249) | OK | yes |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | rd_both_single_g12 | 0.520 | 0.768 | 3/4 ✗ | -3 (+0) ✓ | 0.871 (1921, 0.977) | 0.434 | 0.235 (1952) | OK | yes |
| Liszt__Transcendental_Etudes__10__CaoJ03M | rd_both_single_g12 | 0.629 | 0.588 | 2/4 ✓ | -4 (+0) ✓ | 0.809 (3289, 0.991) | 0.408 | 0.346 (2646) | OK | yes |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | rd_both_single_g12 | 0.556 | 0.374 | 2/4 ✗ | -3 (+0) ✓ | 0.865 (982, 0.998) | 0.595 | 0.315 (978) | OK | yes |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | rd_both_single_g12 | 0.916 | 0.936 | 4/4 ✓ | +3 (+0) ✓ | 0.899 (2237, 1.000) | 0.808 | 0.801 (2237) | OK | yes |
| **mean** | **rd_both_single_g12** | 0.680 | 0.689 | 3/5 | 5/5 | 0.860 (10942, 0.993) | 0.604 | 0.493 (10062) | 0 problems / 0 pieces | 5/5 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | rd_both_sustain3_g3 | 0.780 | 0.778 | 2/4 ✓ | +1 (+0) ✓ | 0.856 (2513, 0.997) | 0.775 | 0.767 (2249) | OK | yes |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | rd_both_sustain3_g3 | 0.520 | 0.768 | 3/4 ✗ | -3 (+0) ✓ | 0.871 (1921, 0.977) | 0.434 | 0.235 (1952) | OK | yes |
| Liszt__Transcendental_Etudes__10__CaoJ03M | rd_both_sustain3_g3 | 0.629 | 0.588 | 2/4 ✓ | -4 (+0) ✓ | 0.809 (3289, 0.991) | 0.408 | 0.346 (2646) | OK | yes |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | rd_both_sustain3_g3 | 0.556 | 0.374 | 2/4 ✗ | -3 (+0) ✓ | 0.865 (982, 0.998) | 0.595 | 0.315 (978) | OK | yes |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | rd_both_sustain3_g3 | 0.916 | 0.936 | 4/4 ✓ | +3 (+0) ✓ | 0.899 (2237, 1.000) | 0.808 | 0.801 (2237) | OK | yes |
| **mean** | **rd_both_sustain3_g3** | 0.680 | 0.689 | 3/5 | 5/5 | 0.860 (10942, 0.993) | 0.604 | 0.493 (10062) | 0 problems / 0 pieces | 5/5 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | rd_both_sustain3_g6 | 0.780 | 0.778 | 2/4 ✓ | +1 (+0) ✓ | 0.856 (2513, 0.997) | 0.775 | 0.767 (2249) | OK | yes |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | rd_both_sustain3_g6 | 0.520 | 0.768 | 3/4 ✗ | -3 (+0) ✓ | 0.871 (1921, 0.977) | 0.434 | 0.235 (1952) | OK | yes |
| Liszt__Transcendental_Etudes__10__CaoJ03M | rd_both_sustain3_g6 | 0.629 | 0.588 | 2/4 ✓ | -4 (+0) ✓ | 0.809 (3289, 0.991) | 0.408 | 0.346 (2646) | OK | yes |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | rd_both_sustain3_g6 | 0.556 | 0.374 | 2/4 ✗ | -3 (+0) ✓ | 0.865 (982, 0.998) | 0.595 | 0.315 (978) | OK | yes |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | rd_both_sustain3_g6 | 0.916 | 0.936 | 4/4 ✓ | +3 (+0) ✓ | 0.899 (2237, 1.000) | 0.808 | 0.801 (2237) | OK | yes |
| **mean** | **rd_both_sustain3_g6** | 0.680 | 0.689 | 3/5 | 5/5 | 0.860 (10942, 0.993) | 0.604 | 0.493 (10062) | 0 problems / 0 pieces | 5/5 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | rd_both_sustain3_g12 | 0.780 | 0.778 | 2/4 ✓ | +1 (+0) ✓ | 0.856 (2513, 0.997) | 0.775 | 0.767 (2249) | OK | yes |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | rd_both_sustain3_g12 | 0.520 | 0.768 | 3/4 ✗ | -3 (+0) ✓ | 0.871 (1921, 0.977) | 0.434 | 0.235 (1952) | OK | yes |
| Liszt__Transcendental_Etudes__10__CaoJ03M | rd_both_sustain3_g12 | 0.629 | 0.588 | 2/4 ✓ | -4 (+0) ✓ | 0.809 (3289, 0.991) | 0.408 | 0.346 (2646) | OK | yes |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | rd_both_sustain3_g12 | 0.556 | 0.374 | 2/4 ✗ | -3 (+0) ✓ | 0.865 (982, 0.998) | 0.595 | 0.315 (978) | OK | yes |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | rd_both_sustain3_g12 | 0.916 | 0.936 | 4/4 ✓ | +3 (+0) ✓ | 0.899 (2237, 1.000) | 0.808 | 0.801 (2237) | OK | yes |
| **mean** | **rd_both_sustain3_g12** | 0.680 | 0.689 | 3/5 | 5/5 | 0.860 (10942, 0.993) | 0.604 | 0.493 (10062) | 0 problems / 0 pieces | 5/5 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | rd_both_sustain6_g3 | 0.780 | 0.778 | 2/4 ✓ | +1 (+0) ✓ | 0.856 (2513, 0.997) | 0.775 | 0.767 (2249) | OK | yes |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | rd_both_sustain6_g3 | 0.520 | 0.768 | 3/4 ✗ | -3 (+0) ✓ | 0.871 (1921, 0.977) | 0.434 | 0.235 (1952) | OK | yes |
| Liszt__Transcendental_Etudes__10__CaoJ03M | rd_both_sustain6_g3 | 0.629 | 0.588 | 2/4 ✓ | -4 (+0) ✓ | 0.809 (3289, 0.991) | 0.408 | 0.346 (2646) | OK | yes |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | rd_both_sustain6_g3 | 0.556 | 0.374 | 2/4 ✗ | -3 (+0) ✓ | 0.865 (982, 0.998) | 0.595 | 0.315 (978) | OK | yes |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | rd_both_sustain6_g3 | 0.916 | 0.936 | 4/4 ✓ | +3 (+0) ✓ | 0.899 (2237, 1.000) | 0.808 | 0.801 (2237) | OK | yes |
| **mean** | **rd_both_sustain6_g3** | 0.680 | 0.689 | 3/5 | 5/5 | 0.860 (10942, 0.993) | 0.604 | 0.493 (10062) | 0 problems / 0 pieces | 5/5 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | rd_both_sustain6_g6 | 0.780 | 0.778 | 2/4 ✓ | +1 (+0) ✓ | 0.856 (2513, 0.997) | 0.775 | 0.767 (2249) | OK | yes |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | rd_both_sustain6_g6 | 0.520 | 0.768 | 3/4 ✗ | -3 (+0) ✓ | 0.871 (1921, 0.977) | 0.434 | 0.235 (1952) | OK | yes |
| Liszt__Transcendental_Etudes__10__CaoJ03M | rd_both_sustain6_g6 | 0.629 | 0.588 | 2/4 ✓ | -4 (+0) ✓ | 0.809 (3289, 0.991) | 0.408 | 0.346 (2646) | OK | yes |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | rd_both_sustain6_g6 | 0.556 | 0.374 | 2/4 ✗ | -3 (+0) ✓ | 0.865 (982, 0.998) | 0.595 | 0.315 (978) | OK | yes |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | rd_both_sustain6_g6 | 0.916 | 0.936 | 4/4 ✓ | +3 (+0) ✓ | 0.899 (2237, 1.000) | 0.808 | 0.801 (2237) | OK | yes |
| **mean** | **rd_both_sustain6_g6** | 0.680 | 0.689 | 3/5 | 5/5 | 0.860 (10942, 0.993) | 0.604 | 0.493 (10062) | 0 problems / 0 pieces | 5/5 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | rd_both_sustain6_g12 | 0.780 | 0.778 | 2/4 ✓ | +1 (+0) ✓ | 0.856 (2513, 0.997) | 0.775 | 0.767 (2249) | OK | yes |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | rd_both_sustain6_g12 | 0.520 | 0.768 | 3/4 ✗ | -3 (+0) ✓ | 0.871 (1921, 0.977) | 0.434 | 0.235 (1952) | OK | yes |
| Liszt__Transcendental_Etudes__10__CaoJ03M | rd_both_sustain6_g12 | 0.629 | 0.588 | 2/4 ✓ | -4 (+0) ✓ | 0.809 (3289, 0.991) | 0.408 | 0.346 (2646) | OK | yes |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | rd_both_sustain6_g12 | 0.556 | 0.374 | 2/4 ✗ | -3 (+0) ✓ | 0.865 (982, 0.998) | 0.595 | 0.315 (978) | OK | yes |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | rd_both_sustain6_g12 | 0.916 | 0.936 | 4/4 ✓ | +3 (+0) ✓ | 0.899 (2237, 1.000) | 0.808 | 0.801 (2237) | OK | yes |
| **mean** | **rd_both_sustain6_g12** | 0.680 | 0.689 | 3/5 | 5/5 | 0.860 (10942, 0.993) | 0.604 | 0.493 (10062) | 0 problems / 0 pieces | 5/5 |

## Key profiles (estimated fifths from this tier's input notes, independent of beats)

| Piece | annotated | krumhansl | temperley | aarden | bellman |
|---|---|---|---|---|---|
| Beethoven__Piano_Sonatas__10-1__Hou02M | +1 | +2 ✗ | +1 ✓ | +1 ✓ | +1 ✓ |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | -3 | -3 ✓ | -3 ✓ | -3 ✓ | -3 ✓ |
| Liszt__Transcendental_Etudes__10__CaoJ03M | -4 | -4 ✓ | -4 ✓ | -5 ✗ | -4 ✓ |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | -3 | -3 ✓ | -3 ✓ | -3 ✓ | -3 ✓ |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | +3 | +3 ✓ | +3 ✓ | +3 ✓ | +3 ✓ |
| **exact matches** | | **4/5** | **5/5** | **4/5** | **5/5** |

Off-grid reference notes (excluded from sub-beat / bar-pos accuracy): Beethoven 271, Chopin 15, Liszt 673, Rachmaninoff 6, Schubert 0.

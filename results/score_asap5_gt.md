# Score writing on asap5 (tier: gt)
Input notes: ground-truth performance. Label coverage (labelled / input): Beethoven 97.2%, Chopin 93.7%, Liszt 82.7%, Rachmaninoff 80.9%, Schubert 96.0%.
Mean rows are macro means over pieces. 'ours_audio_final0' is trained on four of the five pieces (optimistic reference, not for decisions). Time sig / key: method value, ✓ = equals annotation, key as fifths (difference to annotation).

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
| Beethoven__Piano_Sonatas__10-1__Hou02M | ours_midi | ERROR: ValueError: staff 2 beat 161 (ticks 1932..1944) mixes triplet boundaries and 16th boundaries (positions in beat: [4, 9]) |||||||||
| Chopin__Etudes_op_10__12__Bult-ItoS04M | ours_midi | 0.287 | 0.139 | 3/4 ✗ | -3 (+0) ✓ | 0.874 (1970, 0.996) | 0.292 | 0.064 (1962) | OK | yes |
| Liszt__Transcendental_Etudes__10__CaoJ03M | ours_midi | ERROR: ValueError: staff 1 beat 221 (ticks 2652..2664) mixes triplet boundaries and 16th boundaries (positions in beat: [3, 8]); staff 2 beat 176 (ticks 2112..2124) mixes triplet boundaries and 16th boundaries (positions in beat: [3, 8]) |||||||||
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | ours_midi | ERROR: ValueError: staff 2 beat 73 (ticks 876..888) mixes triplet boundaries and 16th boundaries (positions in beat: [3, 8]) |||||||||
| Schubert__Piano_Sonatas__664-1__BuiJL06M | ours_midi | ERROR: ValueError: staff 2 beat 402 (ticks 4824..4836) mixes triplet boundaries and 16th boundaries (positions in beat: [3, 8]); staff 2 beat 485 (ticks 5820..5832) mixes triplet boundaries and 16th boundaries (positions in beat: [3, 8]) |||||||||
| **mean** | **ours_midi** | 0.287 | 0.139 | 0/1 | 1/1 | 0.874 (1970, 0.996) | 0.292 | 0.064 (1962) | 0 problems / 0 pieces | 1/1 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | ours_audio (fold2) | 0.791 | 0.515 | 2/4 ✓ | +2 (+1) ✗ | 0.857 (2524, 0.995) | 0.745 | 0.483 (2263) | OK | yes |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | ours_audio (fold7) | ERROR: ValueError: staff 1 beat 18 (ticks 216..228) mixes triplet boundaries and 16th boundaries (positions in beat: [3, 8]); staff 1 beat 89 (ticks 1068..1080) mixes triplet boundaries and 16th boundaries (positions in beat: [3, 8]); staff 1 beat 93 (ticks 1116..1128) mixes triplet boundaries and 16th boundaries (positions in beat: [4, 9]) |||||||||
| Liszt__Transcendental_Etudes__10__CaoJ03M | ours_audio (final0) [分割表に無し (final0 使用)] | ERROR: ValueError: staff 2 beat 321 (ticks 3852..3864) mixes triplet boundaries and 16th boundaries (positions in beat: [3, 8]); staff 2 beat 366 (ticks 4392..4404) mixes triplet boundaries and 16th boundaries (positions in beat: [3, 8]); staff 2 beat 459 (ticks 5508..5520) mixes triplet boundaries and 16th boundaries (positions in beat: [4, 9]) |||||||||
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | ours_audio (fold0) | 0.674 | 0.281 | 2/4 ✗ | -3 (+0) ✓ | 0.865 (1002, 0.992) | 0.601 | 0.224 (1004) | OK | yes |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | ours_audio (fold4) | 0.809 | 0.533 | 2/4 ✗ | +3 (+0) ✓ | 0.894 (2242, 0.988) | 0.592 | 0.175 (2269) | OK | yes |
| **mean** | **ours_audio** | 0.758 | 0.443 | 1/3 | 2/3 | 0.872 (5768, 0.992) | 0.646 | 0.294 (5536) | 0 problems / 0 pieces | 3/3 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | ours_audio_final0 (参考: 学習データを含む) | 0.897 | 0.529 | 2/4 ✓ | +2 (+1) ✗ | 0.859 (2519, 0.993) | 0.802 | 0.411 (2263) | OK | yes |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | ours_audio_final0 (参考: 学習データを含む) | ERROR: ValueError: staff 1 beat 122 (ticks 1464..1476) mixes triplet boundaries and 16th boundaries (positions in beat: [4, 9]) |||||||||
| Liszt__Transcendental_Etudes__10__CaoJ03M | ours_audio_final0 (参考: 学習データを含む) [分割表に無し (final0 使用)] | ERROR: ValueError: staff 2 beat 321 (ticks 3852..3864) mixes triplet boundaries and 16th boundaries (positions in beat: [3, 8]); staff 2 beat 366 (ticks 4392..4404) mixes triplet boundaries and 16th boundaries (positions in beat: [3, 8]); staff 2 beat 459 (ticks 5508..5520) mixes triplet boundaries and 16th boundaries (positions in beat: [4, 9]) |||||||||
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | ours_audio_final0 (参考: 学習データを含む) | 0.798 | 0.446 | 2/4 ✗ | -3 (+0) ✓ | 0.866 (1006, 0.996) | 0.712 | 0.274 (1004) | OK | yes |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | ours_audio_final0 (参考: 学習データを含む) | 0.974 | 0.508 | 4/4 ✓ | +3 (+0) ✓ | 0.896 (2267, 0.999) | 0.883 | 0.451 (2269) | OK | yes |
| **mean** | **ours_audio_final0 (参考: 学習データを含む)** | 0.890 | 0.494 | 2/3 | 2/3 | 0.874 (5792, 0.996) | 0.799 | 0.379 (5536) | 0 problems / 0 pieces | 3/3 |

## 上限 (正解拍注釈)

| Piece | Method | beat F1 | downbeat F1 | time sig | key | hand acc (n, coverage) | sub-beat acc | bar-pos acc (n) | checks | MuseScore loads |
|---|---|---|---|---|---|---|---|---|---|---|
| Beethoven__Piano_Sonatas__10-1__Hou02M | oracle | 1.000 | 1.000 | 2/4 ✓ | +2 (+1) ✗ | 0.857 (2532, 0.998) | 0.948 | 0.948 (2263) | OK | yes |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | oracle | 1.000 | 1.000 | 4/4 ✓ | -3 (+0) ✓ | 0.874 (1978, 1.000) | 0.924 | 0.924 (1962) | OK | yes |
| Liszt__Transcendental_Etudes__10__CaoJ03M | oracle | 1.000 | 0.995 | 2/4 ✓ | -4 (+0) ✓ | 0.804 (3373, 0.996) | 0.691 | 0.682 (2693) | OK | yes |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | oracle | 1.000 | 1.000 | 4/4 ✓ | -3 (+0) ✓ | 0.866 (1007, 0.997) | 0.988 | 0.988 (1004) | OK | yes |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | oracle | 1.000 | 1.000 | 4/4 ✓ | +3 (+0) ✓ | 0.895 (2269, 1.000) | 0.904 | 0.904 (2269) | OK | yes |
| **mean** | **oracle** | 1.000 | 0.999 | 5/5 | 4/5 | 0.859 (11159, 0.998) | 0.891 | 0.889 (10191) | 0 problems / 0 pieces | 5/5 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | oracle_fixedhands | 1.000 | 1.000 | 2/4 ✓ | +2 (+1) ✗ | 0.761 (2532, 0.998) | 0.948 | 0.948 (2263) | OK | yes |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | oracle_fixedhands | 1.000 | 1.000 | 4/4 ✓ | -3 (+0) ✓ | 0.865 (1978, 1.000) | 0.924 | 0.924 (1962) | OK | yes |
| Liszt__Transcendental_Etudes__10__CaoJ03M | oracle_fixedhands | 1.000 | 0.995 | 2/4 ✓ | -4 (+0) ✓ | 0.743 (3373, 0.996) | 0.691 | 0.682 (2693) | OK | yes |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | oracle_fixedhands | 1.000 | 1.000 | 4/4 ✓ | -3 (+0) ✓ | 0.730 (1007, 0.997) | 0.988 | 0.988 (1004) | OK | yes |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | oracle_fixedhands | 1.000 | 1.000 | 4/4 ✓ | +3 (+0) ✓ | 0.835 (2269, 1.000) | 0.904 | 0.904 (2269) | OK | yes |
| **mean** | **oracle_fixedhands** | 1.000 | 0.999 | 5/5 | 4/5 | 0.787 (11159, 0.998) | 0.891 | 0.889 (10191) | 0 problems / 0 pieces | 5/5 |

Off-grid reference notes (excluded from sub-beat / bar-pos accuracy): Beethoven 273, Chopin 16, Liszt 693, Rachmaninoff 6, Schubert 0.

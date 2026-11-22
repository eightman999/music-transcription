# Score writing on asap5 (tier: transkun)
Input notes: transkun detections with labels transferred by match_notes. Label coverage (labelled / input): Beethoven 97.7%, Chopin 94.3%, Liszt 84.0%, Rachmaninoff 81.3%, Schubert 95.8%.
Mean rows are macro means over pieces. 'ours_audio_final0' is trained on four of the five pieces (optimistic reference, not for decisions). Time sig / key: method value, ✓ = equals annotation, key as fifths (difference to annotation).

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
| Beethoven__Piano_Sonatas__10-1__Hou02M | ours_midi | ERROR: ValueError: staff 2 beat 161 (ticks 1932..1944) mixes triplet boundaries and 16th boundaries (positions in beat: [4, 9]) |||||||||
| Chopin__Etudes_op_10__12__Bult-ItoS04M | ours_midi | 0.303 | 0.162 | 3/4 ✗ | -3 (+0) ✓ | 0.873 (1962, 0.997) | 0.297 | 0.068 (1952) | OK | yes |
| Liszt__Transcendental_Etudes__10__CaoJ03M | ours_midi | ERROR: ValueError: staff 1 beat 221 (ticks 2652..2664) mixes triplet boundaries and 16th boundaries (positions in beat: [3, 8]); staff 2 beat 176 (ticks 2112..2124) mixes triplet boundaries and 16th boundaries (positions in beat: [3, 8]) |||||||||
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | ours_midi | 0.237 | 0.055 | 3/4 ✗ | -3 (+0) ✓ | 0.865 (983, 0.999) | 0.251 | 0.041 (978) | OK | yes |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | ours_midi | ERROR: ValueError: staff 2 beat 283 (ticks 3396..3408) mixes triplet boundaries and 16th boundaries (positions in beat: [3, 8]); staff 2 beat 402 (ticks 4824..4836) mixes triplet boundaries and 16th boundaries (positions in beat: [3, 8]); staff 2 beat 485 (ticks 5820..5832) mixes triplet boundaries and 16th boundaries (positions in beat: [3, 8]) |||||||||
| **mean** | **ours_midi** | 0.270 | 0.108 | 0/2 | 2/2 | 0.869 (2945, 0.998) | 0.274 | 0.054 (2930) | 0 problems / 0 pieces | 2/2 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | ours_audio (fold2) | ERROR: ValueError: staff 1 beat 384 (ticks 4608..4620) mixes triplet boundaries and 16th boundaries (positions in beat: [4, 9]) |||||||||
| Chopin__Etudes_op_10__12__Bult-ItoS04M | ours_audio (fold7) | ERROR: ValueError: staff 1 beat 93 (ticks 1116..1128) mixes triplet boundaries and 16th boundaries (positions in beat: [4, 9]); staff 2 beat 147 (ticks 1764..1776) mixes triplet boundaries and 16th boundaries (positions in beat: [3, 8]) |||||||||
| Liszt__Transcendental_Etudes__10__CaoJ03M | ours_audio (final0) [分割表に無し (final0 使用)] | ERROR: ValueError: staff 1 beat 102 (ticks 1224..1236) mixes triplet boundaries and 16th boundaries (positions in beat: [4, 9]); staff 2 beat 321 (ticks 3852..3864) mixes triplet boundaries and 16th boundaries (positions in beat: [3, 8]); staff 2 beat 366 (ticks 4392..4404) mixes triplet boundaries and 16th boundaries (positions in beat: [3, 8]); staff 2 beat 459 (ticks 5508..5520) mixes triplet boundaries and 16th boundaries (positions in beat: [4, 9]) |||||||||
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | ours_audio (fold0) | 0.674 | 0.281 | 2/4 ✗ | -3 (+0) ✓ | 0.864 (980, 0.996) | 0.598 | 0.224 (978) | OK | yes |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | ours_audio (fold4) | 0.809 | 0.533 | 2/4 ✗ | +3 (+0) ✓ | 0.898 (2210, 0.988) | 0.589 | 0.174 (2237) | OK | yes |
| **mean** | **ours_audio** | 0.741 | 0.407 | 0/2 | 2/2 | 0.881 (3190, 0.992) | 0.593 | 0.199 (3215) | 0 problems / 0 pieces | 2/2 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | ours_audio_final0 (参考: 学習データを含む) | 0.897 | 0.529 | 2/4 ✓ | +2 (+1) ✗ | 0.858 (2505, 0.994) | 0.804 | 0.413 (2249) | OK | yes |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | ours_audio_final0 (参考: 学習データを含む) | ERROR: ValueError: staff 2 beat 350 (ticks 4200..4212) mixes triplet boundaries and 16th boundaries (positions in beat: [3, 8]) |||||||||
| Liszt__Transcendental_Etudes__10__CaoJ03M | ours_audio_final0 (参考: 学習データを含む) [分割表に無し (final0 使用)] | ERROR: ValueError: staff 1 beat 102 (ticks 1224..1236) mixes triplet boundaries and 16th boundaries (positions in beat: [4, 9]); staff 2 beat 321 (ticks 3852..3864) mixes triplet boundaries and 16th boundaries (positions in beat: [3, 8]); staff 2 beat 366 (ticks 4392..4404) mixes triplet boundaries and 16th boundaries (positions in beat: [3, 8]); staff 2 beat 459 (ticks 5508..5520) mixes triplet boundaries and 16th boundaries (positions in beat: [4, 9]) |||||||||
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | ours_audio_final0 (参考: 学習データを含む) | 0.798 | 0.446 | 2/4 ✗ | -3 (+0) ✓ | 0.865 (982, 0.998) | 0.713 | 0.271 (978) | OK | yes |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | ours_audio_final0 (参考: 学習データを含む) | 0.974 | 0.508 | 4/4 ✓ | +3 (+0) ✓ | 0.900 (2235, 0.999) | 0.878 | 0.447 (2237) | OK | yes |
| **mean** | **ours_audio_final0 (参考: 学習データを含む)** | 0.890 | 0.494 | 2/3 | 2/3 | 0.874 (5722, 0.997) | 0.798 | 0.377 (5464) | 0 problems / 0 pieces | 3/3 |

## 上限 (正解拍注釈)

| Piece | Method | beat F1 | downbeat F1 | time sig | key | hand acc (n, coverage) | sub-beat acc | bar-pos acc (n) | checks | MuseScore loads |
|---|---|---|---|---|---|---|---|---|---|---|
| Beethoven__Piano_Sonatas__10-1__Hou02M | oracle | 1.000 | 1.000 | 2/4 ✓ | +2 (+1) ✗ | 0.856 (2515, 0.998) | 0.949 | 0.949 (2249) | OK | yes |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | oracle | 1.000 | 1.000 | 4/4 ✓ | -3 (+0) ✓ | 0.873 (1967, 1.000) | 0.925 | 0.925 (1952) | OK | yes |
| Liszt__Transcendental_Etudes__10__CaoJ03M | oracle | 1.000 | 0.995 | 2/4 ✓ | -4 (+0) ✓ | 0.806 (3306, 0.996) | 0.692 | 0.683 (2646) | OK | yes |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | oracle | 1.000 | 1.000 | 4/4 ✓ | -3 (+0) ✓ | 0.865 (983, 0.999) | 0.988 | 0.988 (978) | OK | yes |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | oracle | 1.000 | 1.000 | 4/4 ✓ | +3 (+0) ✓ | 0.900 (2235, 0.999) | 0.898 | 0.898 (2237) | OK | yes |
| **mean** | **oracle** | 1.000 | 0.999 | 5/5 | 4/5 | 0.860 (11006, 0.998) | 0.890 | 0.889 (10062) | 0 problems / 0 pieces | 5/5 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | oracle_fixedhands | 1.000 | 1.000 | 2/4 ✓ | +2 (+1) ✗ | 0.763 (2515, 0.998) | 0.949 | 0.949 (2249) | OK | yes |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | oracle_fixedhands | 1.000 | 1.000 | 4/4 ✓ | -3 (+0) ✓ | 0.865 (1967, 1.000) | 0.925 | 0.925 (1952) | OK | yes |
| Liszt__Transcendental_Etudes__10__CaoJ03M | oracle_fixedhands | 1.000 | 0.995 | 2/4 ✓ | -4 (+0) ✓ | 0.743 (3306, 0.996) | 0.692 | 0.683 (2646) | OK | yes |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | oracle_fixedhands | 1.000 | 1.000 | 4/4 ✓ | -3 (+0) ✓ | 0.726 (983, 0.999) | 0.988 | 0.988 (978) | OK | yes |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | oracle_fixedhands | 1.000 | 1.000 | 4/4 ✓ | +3 (+0) ✓ | 0.835 (2235, 0.999) | 0.898 | 0.898 (2237) | OK | yes |
| **mean** | **oracle_fixedhands** | 1.000 | 0.999 | 5/5 | 4/5 | 0.786 (11006, 0.998) | 0.890 | 0.889 (10062) | 0 problems / 0 pieces | 5/5 |

Off-grid reference notes (excluded from sub-beat / bar-pos accuracy): Beethoven 271, Chopin 15, Liszt 673, Rachmaninoff 6, Schubert 0.

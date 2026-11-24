# Score writing on asap_dev2 (tier: gt)
Input notes: ground-truth performance. Label coverage (labelled / input): Bach 95.4%, Beethoven 95.9%, Beethoven 97.1%, Chopin 87.2%, Chopin 82.6%, Chopin 91.3%, Chopin 93.0%, Liszt 87.7%, Rachmaninoff 73.1%, Schubert 96.2%.
Mean rows are macro means over pieces. 'ours_audio_final0' is trained on the pieces that have a fold (optimistic reference, not for decisions). Time sig / key: method value, ✓ = equals annotation, key as fifths (difference to annotation).

## 可読性の変種 (stage 6c)

| Piece | Method | beat F1 | downbeat F1 | time sig | key | hand acc (n, coverage) | sub-beat acc | bar-pos acc (n) | checks | MuseScore loads |
|---|---|---|---|---|---|---|---|---|---|---|
| Bach__Prelude__bwv_874__BianF01M | cmp_s3_60 | 0.996 | 0.671 | 6/8 ✗ | +2 (+0) ✓ | 0.932 (1501, 1.000) | 0.967 | 0.479 (1404) | OK | yes |
| Beethoven__Piano_Sonatas__27-1__Ko05M | cmp_s3_60 | 0.748 | 0.661 | 3/4 ✓ | +1 (+0) ✓ | 0.846 (2504, 0.994) | 0.687 | 0.570 (2491) | OK | yes |
| Beethoven__Piano_Sonatas__4-1__Chon03M | cmp_s3_60 | 0.861 | 0.714 | 6/8 ✓ | -3 (+0) ✓ | 0.891 (3894, 1.000) | 0.767 | 0.640 (3871) | OK | yes |
| Chopin__Ballades__3__Ko11M | cmp_s3_60 | 0.675 | 0.633 | 6/8 ✓ | -4 (+0) ✓ | 0.921 (3965, 0.994) | 0.590 | 0.525 (3893) | OK | yes |
| Chopin__Barcarolle__LeeSH05M | cmp_s3_60 | 0.583 | 0.318 | 6/8 ✗ | -6 (-12) ✗ | 0.908 (3868, 0.996) | 0.635 | 0.265 (3554) | OK | yes |
| Chopin__Etudes_op_25__5__Levitsky10M | cmp_s3_60 | 0.479 | 0.385 | 9/8 ✗ | +4 (+3) ✗ | 0.895 (1966, 0.992) | 0.280 | 0.149 (1890) | OK | yes |
| Chopin__Scherzos__31__HuNY08M | cmp_s3_60 | 0.447 | 0.514 | 6/8 ✗ | -5 (+0) ✓ | 0.876 (5579, 0.997) | 0.374 | 0.178 (5533) | OK | yes |
| Liszt__Gran_Etudes_de_Paganini__2_La_campanella__BuiJL03M | cmp_s3_60 | 0.434 | 0.538 | 3/4 ✗ | +5 (+0) ✓ | 0.874 (3482, 0.972) | 0.216 | 0.115 (2972) | OK | yes |
| Rachmaninoff__Preludes_op_23__4__ChenGuang12M | cmp_s3_60 | 0.470 | 0.230 | 6/8 ✗ | +2 (+0) ✓ | 0.787 (990, 0.999) | 0.474 | 0.170 (982) | OK | yes |
| Schubert__Moment_Musical_no_1__MunA10M | cmp_s3_60 | 0.738 | 0.342 | 6/8 ✗ | +1 (+1) ✗ | 0.929 (2532, 1.000) | 0.640 | 0.247 (2473) | OK | yes |
| **mean** | **cmp_s3_60** | 0.643 | 0.500 | 3/10 | 7/10 | 0.886 (30281, 0.995) | 0.563 | 0.334 (29063) | 0 problems / 0 pieces | 10/10 |
| Bach__Prelude__bwv_874__BianF01M | regrid_s3_60 | 0.996 | 0.671 | 6/8 ✗ | +2 (+0) ✓ | 0.932 (1501, 1.000) | 0.967 | 0.479 (1404) | OK | yes |
| Beethoven__Piano_Sonatas__27-1__Ko05M | regrid_s3_60 | 0.622 | 0.465 | 3/4 ✓ | +1 (+0) ✓ | 0.846 (2519, 1.000) | 0.654 | 0.525 (2491) | OK | yes |
| Beethoven__Piano_Sonatas__4-1__Chon03M | regrid_s3_60 | 0.853 | 0.291 | 12/8 ✗ | -3 (+0) ✓ | 0.891 (3894, 1.000) | 0.763 | 0.200 (3871) | OK | yes |
| Chopin__Ballades__3__Ko11M | regrid_s3_60 | 0.640 | 0.505 | 6/8 ✓ | -4 (+0) ✓ | 0.921 (3961, 0.993) | 0.574 | 0.449 (3893) | OK | yes |
| Chopin__Barcarolle__LeeSH05M | regrid_s3_60 | 0.541 | 0.251 | 6/8 ✗ | -6 (-12) ✗ | 0.908 (3868, 0.996) | 0.573 | 0.201 (3554) | OK | yes |
| Chopin__Etudes_op_25__5__Levitsky10M | regrid_s3_60 | 0.381 | 0.321 | 6/8 ✗ | +4 (+3) ✗ | 0.895 (1967, 0.993) | 0.218 | 0.098 (1890) | OK | yes |
| Chopin__Scherzos__31__HuNY08M | regrid_s3_60 | 0.430 | 0.456 | 2/4 ✗ | -5 (+0) ✓ | 0.879 (5533, 0.989) | 0.392 | 0.187 (5533) | OK | yes |
| Liszt__Gran_Etudes_de_Paganini__2_La_campanella__BuiJL03M | regrid_s3_60 | 0.348 | 0.342 | 3/4 ✗ | +5 (+0) ✓ | 0.872 (3581, 1.000) | 0.214 | 0.090 (2972) | OK | yes |
| Rachmaninoff__Preludes_op_23__4__ChenGuang12M | regrid_s3_60 | 0.447 | 0.206 | 6/8 ✗ | +2 (+0) ✓ | 0.787 (990, 0.999) | 0.462 | 0.160 (982) | OK | yes |
| Schubert__Moment_Musical_no_1__MunA10M | regrid_s3_60 | 0.708 | 0.269 | 6/8 ✗ | +1 (+1) ✗ | 0.929 (2532, 1.000) | 0.623 | 0.222 (2473) | OK | yes |
| **mean** | **regrid_s3_60** | 0.596 | 0.378 | 2/10 | 7/10 | 0.886 (30346, 0.997) | 0.544 | 0.261 (29063) | 0 problems / 0 pieces | 10/10 |

## Key profiles (estimated fifths from this tier's input notes, independent of beats)

| Piece | annotated | krumhansl | temperley | aarden | bellman |
|---|---|---|---|---|---|
| Bach__Prelude__bwv_874__BianF01M | +2 | +2 ✓ | +2 ✓ | +2 ✓ | +2 ✓ |
| Beethoven__Piano_Sonatas__27-1__Ko05M | +1 | +1 ✓ | +1 ✓ | +1 ✓ | +1 ✓ |
| Beethoven__Piano_Sonatas__4-1__Chon03M | -3 | -3 ✓ | -3 ✓ | -3 ✓ | -3 ✓ |
| Chopin__Ballades__3__Ko11M | -4 | -4 ✓ | -4 ✓ | -4 ✓ | -4 ✓ |
| Chopin__Barcarolle__LeeSH05M | +6 | -6 ✗ | -6 ✗ | -6 ✗ | -6 ✗ |
| Chopin__Etudes_op_25__5__Levitsky10M | +1 | +4 ✗ | +4 ✗ | +4 ✗ | +4 ✗ |
| Chopin__Scherzos__31__HuNY08M | -5 | -5 ✓ | -5 ✓ | -5 ✓ | -5 ✓ |
| Liszt__Gran_Etudes_de_Paganini__2_La_campanella__BuiJL03M | +5 | -6 ✗ | +5 ✓ | +5 ✓ | +5 ✓ |
| Rachmaninoff__Preludes_op_23__4__ChenGuang12M | +2 | +2 ✓ | +2 ✓ | +2 ✓ | +2 ✓ |
| Schubert__Moment_Musical_no_1__MunA10M | +0 | +1 ✗ | +1 ✗ | +1 ✗ | +1 ✗ |
| **exact matches** | | **6/10** | **7/10** | **7/10** | **7/10** |

Off-grid reference notes (excluded from sub-beat / bar-pos accuracy): Bach 97, Beethoven 28, Beethoven 24, Chopin 94, Chopin 328, Chopin 91, Chopin 61, Liszt 610, Rachmaninoff 9, Schubert 60.

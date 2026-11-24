# Stage 7c: automatic compound decision, test sets (asap5 + asap_test2, scope all, run once after the choice was committed)

Chosen on the development sets (`results/meter_choice.json`): **`cmp_s3_60`**; `ours_default` follows it, `cmp_off` is the previous default. `asap_test2` is a MAESTRO train/validation recording set (`detector_leak`): its transkun tier is optimistic. Variants other than the chosen one and `cmp_off` are labelled 参考 (選択には不使用). Note: the `oracle` rows were run a second time (merged into the result files) after `eval_score.py` was changed to pin `compound=False` for `oracle` (the first run followed the new default `auto` by mistake); no other row was re-run.

## Tier gt

### Means: all 14 (14 pieces)

| subset | pieces | time signature | beat_f1 | downbeat_f1 | subbeat_acc | barpos_acc | barpos_equiv | notevalue_acc |
|---|---|---|---|---|---|---|---|---|
| cmp_off | n=14 | ts_exact 4, ts_equiv 5 | 0.645 | 0.610 | 0.502 | 0.362 | 0.458 | 0.316 |
| ours_default | n=14 | ts_exact 4, ts_equiv 5 | 0.645 | 0.610 | 0.513 | 0.373 | 0.469 | 0.340 |
| cmp_s3_55 (参考 (選択には不使用)) | n=14 | ts_exact 5, ts_equiv 6 | 0.645 | 0.610 | 0.525 | 0.376 | 0.515 | 0.393 |
| cmp_s3_65 (参考 (選択には不使用)) | n=14 | ts_exact 3, ts_equiv 4 | 0.645 | 0.610 | 0.498 | 0.359 | 0.455 | 0.311 |
| sub3_s3_55 (参考 (選択には不使用)) | n=14 | ts_exact 5, ts_equiv 6 | 0.588 | 0.543 | 0.442 | 0.292 | 0.441 | 0.276 |
| sub3_s3_60 (参考 (選択には不使用)) | n=14 | ts_exact 3, ts_equiv 4 | 0.588 | 0.538 | 0.453 | 0.286 | 0.408 | 0.266 |
| sub3_s3_65 (参考 (選択には不使用)) | n=14 | ts_exact 3, ts_equiv 4 | 0.613 | 0.570 | 0.471 | 0.314 | 0.410 | 0.279 |
| fixed | n=14 | ts_exact 3, ts_equiv 3 | 0.257 | 0.074 | 0.190 | 0.045 | 0.070 | - |
| musescore | n=14 | ts_exact 5, ts_equiv 6 | 0.484 | 0.164 | 0.338 | 0.078 | 0.123 | - |
| oracle | n=14 | ts_exact 9, ts_equiv 10 | 1.000 | 0.999 | 0.824 | 0.824 | 0.824 | 0.543 |
| oracle_compound | n=14 | ts_exact 13, ts_equiv 14 | 1.000 | 0.999 | 0.905 | 0.904 | 0.905 | 0.653 |

### Means: asap5 (5 pieces)

| subset | pieces | time signature | beat_f1 | downbeat_f1 | subbeat_acc | barpos_acc | barpos_equiv | notevalue_acc |
|---|---|---|---|---|---|---|---|---|
| cmp_off | n=5 | ts_exact 3, ts_equiv 3 | 0.680 | 0.689 | 0.605 | 0.494 | 0.543 | 0.521 |
| ours_default | n=5 | ts_exact 2, ts_equiv 2 | 0.680 | 0.689 | 0.597 | 0.485 | 0.534 | 0.507 |
| cmp_s3_55 (参考 (選択には不使用)) | n=5 | ts_exact 2, ts_equiv 2 | 0.680 | 0.689 | 0.597 | 0.485 | 0.534 | 0.507 |
| cmp_s3_65 (参考 (選択には不使用)) | n=5 | ts_exact 2, ts_equiv 2 | 0.680 | 0.689 | 0.597 | 0.485 | 0.534 | 0.507 |
| sub3_s3_55 (参考 (選択には不使用)) | n=5 | ts_exact 2, ts_equiv 2 | 0.591 | 0.578 | 0.521 | 0.360 | 0.409 | 0.416 |
| sub3_s3_60 (参考 (選択には不使用)) | n=5 | ts_exact 2, ts_equiv 2 | 0.591 | 0.578 | 0.521 | 0.360 | 0.409 | 0.416 |
| sub3_s3_65 (参考 (選択には不使用)) | n=5 | ts_exact 2, ts_equiv 2 | 0.591 | 0.578 | 0.521 | 0.360 | 0.409 | 0.416 |
| fixed | n=5 | ts_exact 3, ts_equiv 3 | 0.242 | 0.088 | 0.218 | 0.053 | 0.110 | - |
| musescore | n=5 | ts_exact 3, ts_equiv 3 | 0.495 | 0.136 | 0.353 | 0.068 | 0.148 | - |
| oracle | n=5 | ts_exact 5, ts_equiv 5 | 1.000 | 0.999 | 0.892 | 0.890 | 0.892 | 0.603 |
| oracle_compound | n=5 | ts_exact 5, ts_equiv 5 | 1.000 | 0.999 | 0.892 | 0.890 | 0.892 | 0.603 |

### Means: asap_test2 (9 pieces)

| subset | pieces | time signature | beat_f1 | downbeat_f1 | subbeat_acc | barpos_acc | barpos_equiv | notevalue_acc |
|---|---|---|---|---|---|---|---|---|
| cmp_off | n=9 | ts_exact 1, ts_equiv 2 | 0.626 | 0.566 | 0.444 | 0.288 | 0.411 | 0.203 |
| ours_default | n=9 | ts_exact 2, ts_equiv 3 | 0.626 | 0.566 | 0.466 | 0.310 | 0.433 | 0.247 |
| cmp_s3_55 (参考 (選択には不使用)) | n=9 | ts_exact 3, ts_equiv 4 | 0.626 | 0.566 | 0.485 | 0.315 | 0.504 | 0.329 |
| cmp_s3_65 (参考 (選択には不使用)) | n=9 | ts_exact 1, ts_equiv 2 | 0.626 | 0.566 | 0.444 | 0.288 | 0.411 | 0.203 |
| sub3_s3_55 (参考 (選択には不使用)) | n=9 | ts_exact 3, ts_equiv 4 | 0.587 | 0.523 | 0.398 | 0.255 | 0.460 | 0.199 |
| sub3_s3_60 (参考 (選択には不使用)) | n=9 | ts_exact 1, ts_equiv 2 | 0.586 | 0.516 | 0.415 | 0.245 | 0.407 | 0.182 |
| sub3_s3_65 (参考 (選択には不使用)) | n=9 | ts_exact 1, ts_equiv 2 | 0.626 | 0.566 | 0.444 | 0.288 | 0.411 | 0.203 |
| fixed | n=9 | ts_exact 0, ts_equiv 0 | 0.265 | 0.067 | 0.175 | 0.040 | 0.047 | - |
| musescore | n=9 | ts_exact 2, ts_equiv 3 | 0.478 | 0.180 | 0.330 | 0.084 | 0.110 | - |
| oracle | n=9 | ts_exact 4, ts_equiv 5 | 1.000 | 1.000 | 0.787 | 0.787 | 0.787 | 0.510 |
| oracle_compound | n=9 | ts_exact 8, ts_equiv 9 | 1.000 | 1.000 | 0.912 | 0.912 | 0.912 | 0.681 |

### Means: annotated compound (4 pieces)

| subset | pieces | time signature | beat_f1 | downbeat_f1 | subbeat_acc | barpos_acc | barpos_equiv | notevalue_acc |
|---|---|---|---|---|---|---|---|---|
| cmp_off | n=4 | ts_exact 0, ts_equiv 0 | 0.669 | 0.544 | 0.381 | 0.222 | 0.384 | 0.094 |
| ours_default | n=4 | ts_exact 1, ts_equiv 1 | 0.669 | 0.544 | 0.431 | 0.271 | 0.433 | 0.194 |
| cmp_s3_55 (参考 (選択には不使用)) | n=4 | ts_exact 2, ts_equiv 2 | 0.669 | 0.544 | 0.489 | 0.295 | 0.504 | 0.361 |
| cmp_s3_65 (参考 (選択には不使用)) | n=4 | ts_exact 0, ts_equiv 0 | 0.669 | 0.544 | 0.381 | 0.222 | 0.384 | 0.094 |
| sub3_s3_55 (参考 (選択には不使用)) | n=4 | ts_exact 0, ts_equiv 0 | 0.449 | 0.441 | 0.278 | 0.115 | 0.465 | 0.026 |
| sub3_s3_60 (参考 (選択には不使用)) | n=4 | ts_exact 0, ts_equiv 0 | 0.579 | 0.430 | 0.316 | 0.124 | 0.375 | 0.048 |
| sub3_s3_65 (参考 (選択には不使用)) | n=4 | ts_exact 0, ts_equiv 0 | 0.669 | 0.544 | 0.381 | 0.222 | 0.384 | 0.094 |
| fixed | n=4 | ts_exact 0, ts_equiv 0 | 0.230 | 0.066 | 0.107 | 0.026 | 0.042 | - |
| musescore | n=4 | ts_exact 0, ts_equiv 0 | 0.477 | 0.131 | 0.346 | 0.064 | 0.072 | - |
| oracle | n=4 | ts_exact 0, ts_equiv 0 | 1.000 | 0.999 | 0.646 | 0.645 | 0.645 | 0.342 |
| oracle_compound | n=4 | ts_exact 4, ts_equiv 4 | 1.000 | 0.999 | 0.928 | 0.928 | 0.928 | 0.728 |

### Means: simple (10 pieces)

| subset | pieces | time signature | beat_f1 | downbeat_f1 | subbeat_acc | barpos_acc | barpos_equiv | notevalue_acc |
|---|---|---|---|---|---|---|---|---|
| cmp_off | n=10 | ts_exact 4, ts_equiv 5 | 0.636 | 0.637 | 0.550 | 0.418 | 0.488 | 0.405 |
| ours_default | n=10 | ts_exact 3, ts_equiv 4 | 0.636 | 0.637 | 0.545 | 0.413 | 0.484 | 0.398 |
| cmp_s3_55 (参考 (選択には不使用)) | n=10 | ts_exact 3, ts_equiv 4 | 0.636 | 0.637 | 0.540 | 0.408 | 0.519 | 0.405 |
| cmp_s3_65 (参考 (選択には不使用)) | n=10 | ts_exact 3, ts_equiv 4 | 0.636 | 0.637 | 0.545 | 0.413 | 0.484 | 0.398 |
| sub3_s3_55 (参考 (選択には不使用)) | n=10 | ts_exact 5, ts_equiv 6 | 0.644 | 0.584 | 0.507 | 0.363 | 0.432 | 0.377 |
| sub3_s3_60 (参考 (選択には不使用)) | n=10 | ts_exact 3, ts_equiv 4 | 0.591 | 0.581 | 0.507 | 0.351 | 0.421 | 0.353 |
| sub3_s3_65 (参考 (選択には不使用)) | n=10 | ts_exact 3, ts_equiv 4 | 0.591 | 0.581 | 0.507 | 0.351 | 0.421 | 0.353 |
| fixed | n=10 | ts_exact 3, ts_equiv 3 | 0.268 | 0.078 | 0.224 | 0.053 | 0.081 | - |
| musescore | n=10 | ts_exact 5, ts_equiv 6 | 0.487 | 0.177 | 0.335 | 0.084 | 0.144 | - |
| oracle | n=10 | ts_exact 9, ts_equiv 10 | 1.000 | 0.999 | 0.896 | 0.895 | 0.896 | 0.623 |
| oracle_compound | n=10 | ts_exact 9, ts_equiv 10 | 1.000 | 0.999 | 0.896 | 0.895 | 0.896 | 0.623 |

### Means over the pieces a variant fires on / does not fire on

| variant | subset | pieces | beat_f1 | downbeat_f1 | subbeat_acc | barpos_acc | barpos_equiv | notevalue_acc |
|---|---|---|---|---|---|---|---|---|
| cmp_s3_55 | fired | 6 | 0.683 | 0.645 | 0.488 | 0.350 | 0.459 | 0.347 |
| (cmp_off on the same pieces) | | 6 | 0.683 | 0.645 | 0.433 | 0.317 | 0.327 | 0.169 |
| cmp_s3_55 | not_fired | 8 | 0.617 | 0.584 | 0.553 | 0.395 | 0.556 | 0.427 |
| cmp_s3_60 | fired | 2 | 0.864 | 0.865 | 0.732 | 0.712 | 0.712 | 0.551 |
| (cmp_off on the same pieces) | | 2 | 0.864 | 0.865 | 0.652 | 0.635 | 0.635 | 0.388 |
| cmp_s3_60 | not_fired | 12 | 0.609 | 0.568 | 0.476 | 0.316 | 0.429 | 0.304 |
| cmp_s3_65 | fired | 1 | 0.916 | 0.936 | 0.769 | 0.761 | 0.761 | 0.501 |
| (cmp_off on the same pieces) | | 1 | 0.916 | 0.936 | 0.811 | 0.803 | 0.803 | 0.575 |
| cmp_s3_65 | not_fired | 13 | 0.625 | 0.585 | 0.478 | 0.328 | 0.432 | 0.297 |

### Per piece, chosen vs cmp_off (tier gt)

| Piece | reference | Method | S3 | fired | written | ts_exact | ts_equiv | beat F1 | downbeat F1 | sub-beat | bar-pos | bar-pos equiv | notevalue |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Beethoven__Piano_Sonatas__10-1__Hou02M | 2/4 | cmp_off | 0.382 | no | 2/4 | yes | yes | 0.780 | 0.778 | 0.775 | 0.767 | 0.767 (s=1.0, ratio=1.000) | 0.606 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | 2/4 | ours_default | 0.382 | no | 2/4 | yes | yes | 0.780 | 0.778 | 0.775 | 0.767 | 0.767 (s=1.0, ratio=1.000) | 0.606 |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | 4/4 | cmp_off | 0.519 | no | 3/4 | no | no | 0.520 | 0.768 | 0.436 | 0.236 | 0.236 | 0.721 |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | 4/4 | ours_default | 0.519 | no | 3/4 | no | no | 0.520 | 0.768 | 0.436 | 0.236 | 0.236 | 0.721 |
| Liszt__Transcendental_Etudes__10__CaoJ03M | 2/4 | cmp_off | 0.542 | no | 2/4 | yes | yes | 0.629 | 0.588 | 0.408 | 0.347 | 0.349 (s=1.0, ratio=1.000) | 0.139 |
| Liszt__Transcendental_Etudes__10__CaoJ03M | 2/4 | ours_default | 0.542 | no | 2/4 | yes | yes | 0.629 | 0.588 | 0.408 | 0.347 | 0.349 (s=1.0, ratio=1.000) | 0.139 |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | 4/4 | cmp_off | 0.506 | no | 2/4 | no | no | 0.556 | 0.374 | 0.596 | 0.316 | 0.559 (s=1.0, ratio=0.500) | 0.567 |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | 4/4 | ours_default | 0.506 | no | 2/4 | no | no | 0.556 | 0.374 | 0.596 | 0.316 | 0.559 (s=1.0, ratio=0.500) | 0.567 |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | 4/4 | cmp_off | 0.698 | no | 4/4 | yes | yes | 0.916 | 0.936 | 0.811 | 0.803 | 0.803 (s=1.0, ratio=1.000) | 0.575 |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | 4/4 | ours_default | 0.698 | yes | 12/8 | no | no | 0.916 | 0.936 | 0.769 | 0.761 | 0.761 (s=strict, ratio=3.000) | 0.501 |
| Beethoven__Piano_Sonatas__23-1__Duepree05M | 12/8 | cmp_off | 0.619 | no | 4/4 | no | no | 0.812 | 0.794 | 0.493 | 0.467 | 0.467 (s=strict, ratio=0.333) | 0.201 |
| Beethoven__Piano_Sonatas__23-1__Duepree05M | 12/8 | ours_default | 0.619 | yes | 12/8 | yes | yes | 0.812 | 0.794 | 0.695 | 0.663 | 0.663 (s=1.0, ratio=1.000) | 0.601 |
| Beethoven__Piano_Sonatas__31-1__ADIG05M | 3/4 | cmp_off | 0.307 | no | 2/4 | no | no | 0.620 | 0.328 | 0.475 | 0.171 | 0.616 (s=2.0, ratio=0.333) | 0.377 |
| Beethoven__Piano_Sonatas__31-1__ADIG05M | 3/4 | ours_default | 0.307 | no | 2/4 | no | no | 0.620 | 0.328 | 0.475 | 0.171 | 0.616 (s=2.0, ratio=0.333) | 0.377 |
| Chopin__Ballades__2__Denisova17M | 6/8 | cmp_off | 0.555 | no | 2/4 | no | no | 0.779 | 0.284 | 0.409 | 0.132 | 0.157 (s=2.0, ratio=0.333) | 0.068 |
| Chopin__Ballades__2__Denisova17M | 6/8 | ours_default | 0.555 | no | 2/4 | no | no | 0.779 | 0.284 | 0.409 | 0.132 | 0.157 (s=2.0, ratio=0.333) | 0.068 |
| Chopin__Berceuse_op_57__LeungM07M | 6/8 | cmp_off | 0.545 | no | 3/4 | no | no | 0.456 | 0.537 | 0.399 | 0.179 | 0.777 (s=2.0, ratio=0.500) | 0.018 |
| Chopin__Berceuse_op_57__LeungM07M | 6/8 | ours_default | 0.545 | no | 3/4 | no | no | 0.456 | 0.537 | 0.399 | 0.179 | 0.777 (s=2.0, ratio=0.500) | 0.018 |
| Chopin__Etudes_op_10__10__WangH02M | 12/8 | cmp_off | 0.582 | no | 2/4 | no | no | 0.630 | 0.559 | 0.223 | 0.108 | 0.133 (s=1.0, ratio=0.333) | 0.089 |
| Chopin__Etudes_op_10__10__WangH02M | 12/8 | ours_default | 0.582 | no | 2/4 | no | no | 0.630 | 0.559 | 0.223 | 0.108 | 0.133 (s=1.0, ratio=0.333) | 0.089 |
| Chopin__Scherzos__20__Kurz04M | 3/4 | cmp_off | 0.550 | no | 3/4 | yes | yes | 0.459 | 0.379 | 0.398 | 0.235 | 0.235 (s=1.0, ratio=1.000) | 0.165 |
| Chopin__Scherzos__20__Kurz04M | 3/4 | ours_default | 0.550 | no | 3/4 | yes | yes | 0.459 | 0.379 | 0.398 | 0.235 | 0.235 (s=1.0, ratio=1.000) | 0.165 |
| Chopin__Scherzos__39__Arciglione13M | 3/4 | cmp_off | 0.561 | no | 2/4 | no | no | 0.421 | 0.471 | 0.421 | 0.216 | 0.227 (s=2.0, ratio=0.333) | 0.040 |
| Chopin__Scherzos__39__Arciglione13M | 3/4 | ours_default | 0.561 | no | 2/4 | no | no | 0.421 | 0.471 | 0.421 | 0.216 | 0.227 (s=2.0, ratio=0.333) | 0.040 |
| Schubert__Impromptu_op.90_D.899__2__Denisova11M | 3/4 | cmp_off | 0.580 | no | 2/4 | no | no | 0.541 | 0.826 | 0.240 | 0.175 | 0.175 (s=strict, ratio=0.333) | 0.039 |
| Schubert__Impromptu_op.90_D.899__2__Denisova11M | 3/4 | ours_default | 0.580 | no | 2/4 | no | no | 0.541 | 0.826 | 0.240 | 0.175 | 0.175 (s=strict, ratio=0.333) | 0.039 |
| Schubert__Piano_Sonatas__894-2_no_repeat__Lee10M | 3/8 | cmp_off | 0.456 | no | 3/4 | no | yes | 0.916 | 0.918 | 0.936 | 0.911 | 0.911 (s=2.0, ratio=1.000) | 0.825 |
| Schubert__Piano_Sonatas__894-2_no_repeat__Lee10M | 3/8 | ours_default | 0.456 | no | 3/4 | no | yes | 0.916 | 0.918 | 0.936 | 0.911 | 0.911 (s=2.0, ratio=1.000) | 0.825 |

### Per piece, other methods (tier gt)

| Piece | reference | Method | S3 | fired | written | ts_exact | ts_equiv | beat F1 | downbeat F1 | sub-beat | bar-pos | bar-pos equiv | notevalue |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Beethoven__Piano_Sonatas__10-1__Hou02M | 2/4 | cmp_s3_55 | 0.382 | no | 2/4 | yes | yes | 0.780 | 0.778 | 0.775 | 0.767 | 0.767 (s=1.0, ratio=1.000) | 0.606 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | 2/4 | cmp_s3_65 | 0.382 | no | 2/4 | yes | yes | 0.780 | 0.778 | 0.775 | 0.767 | 0.767 (s=1.0, ratio=1.000) | 0.606 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | 2/4 | sub3_s3_55 | 0.382 | no | 2/4 | yes | yes | 0.780 | 0.778 | 0.775 | 0.767 | 0.767 (s=1.0, ratio=1.000) | 0.606 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | 2/4 | sub3_s3_60 | 0.382 | no | 2/4 | yes | yes | 0.780 | 0.778 | 0.775 | 0.767 | 0.767 (s=1.0, ratio=1.000) | 0.606 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | 2/4 | sub3_s3_65 | 0.382 | no | 2/4 | yes | yes | 0.780 | 0.778 | 0.775 | 0.767 | 0.767 (s=1.0, ratio=1.000) | 0.606 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | 2/4 | oracle | 0.229 | no | 2/4 | yes | yes | 1.000 | 1.000 | 0.949 | 0.949 | 0.949 (s=1.0, ratio=1.000) | 0.626 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | 2/4 | oracle_compound | 0.229 | no | 2/4 | yes | yes | 1.000 | 1.000 | 0.949 | 0.949 | 0.949 (s=1.0, ratio=1.000) | 0.626 |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | 4/4 | cmp_s3_55 | 0.519 | no | 3/4 | no | no | 0.520 | 0.768 | 0.436 | 0.236 | 0.236 | 0.721 |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | 4/4 | cmp_s3_65 | 0.519 | no | 3/4 | no | no | 0.520 | 0.768 | 0.436 | 0.236 | 0.236 | 0.721 |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | 4/4 | sub3_s3_55 | 0.519 | no | 3/4 | no | no | 0.520 | 0.768 | 0.436 | 0.236 | 0.236 | 0.721 |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | 4/4 | sub3_s3_60 | 0.519 | no | 3/4 | no | no | 0.520 | 0.768 | 0.436 | 0.236 | 0.236 | 0.721 |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | 4/4 | sub3_s3_65 | 0.519 | no | 3/4 | no | no | 0.520 | 0.768 | 0.436 | 0.236 | 0.236 | 0.721 |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | 4/4 | oracle | 0.333 | no | 4/4 | yes | yes | 1.000 | 1.000 | 0.924 | 0.924 | 0.924 (s=1.0, ratio=1.000) | 0.768 |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | 4/4 | oracle_compound | 0.333 | no | 4/4 | yes | yes | 1.000 | 1.000 | 0.924 | 0.924 | 0.924 (s=1.0, ratio=1.000) | 0.768 |
| Liszt__Transcendental_Etudes__10__CaoJ03M | 2/4 | cmp_s3_55 | 0.542 | no | 2/4 | yes | yes | 0.629 | 0.588 | 0.408 | 0.347 | 0.349 (s=1.0, ratio=1.000) | 0.139 |
| Liszt__Transcendental_Etudes__10__CaoJ03M | 2/4 | cmp_s3_65 | 0.542 | no | 2/4 | yes | yes | 0.629 | 0.588 | 0.408 | 0.347 | 0.349 (s=1.0, ratio=1.000) | 0.139 |
| Liszt__Transcendental_Etudes__10__CaoJ03M | 2/4 | sub3_s3_55 | 0.542 | no | 2/4 | yes | yes | 0.629 | 0.588 | 0.408 | 0.347 | 0.349 (s=1.0, ratio=1.000) | 0.139 |
| Liszt__Transcendental_Etudes__10__CaoJ03M | 2/4 | sub3_s3_60 | 0.542 | no | 2/4 | yes | yes | 0.629 | 0.588 | 0.408 | 0.347 | 0.349 (s=1.0, ratio=1.000) | 0.139 |
| Liszt__Transcendental_Etudes__10__CaoJ03M | 2/4 | sub3_s3_65 | 0.542 | no | 2/4 | yes | yes | 0.629 | 0.588 | 0.408 | 0.347 | 0.349 (s=1.0, ratio=1.000) | 0.139 |
| Liszt__Transcendental_Etudes__10__CaoJ03M | 2/4 | oracle | 0.611 | no | 2/4 | yes | yes | 1.000 | 0.995 | 0.691 | 0.682 | 0.691 (s=1.0, ratio=1.000) | 0.235 |
| Liszt__Transcendental_Etudes__10__CaoJ03M | 2/4 | oracle_compound | 0.611 | no | 2/4 | yes | yes | 1.000 | 0.995 | 0.691 | 0.682 | 0.691 (s=1.0, ratio=1.000) | 0.235 |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | 4/4 | cmp_s3_55 | 0.506 | no | 2/4 | no | no | 0.556 | 0.374 | 0.596 | 0.316 | 0.559 (s=1.0, ratio=0.500) | 0.567 |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | 4/4 | cmp_s3_65 | 0.506 | no | 2/4 | no | no | 0.556 | 0.374 | 0.596 | 0.316 | 0.559 (s=1.0, ratio=0.500) | 0.567 |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | 4/4 | sub3_s3_55 | 0.506 | no | 2/4 | no | no | 0.556 | 0.374 | 0.596 | 0.316 | 0.559 (s=1.0, ratio=0.500) | 0.567 |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | 4/4 | sub3_s3_60 | 0.506 | no | 2/4 | no | no | 0.556 | 0.374 | 0.596 | 0.316 | 0.559 (s=1.0, ratio=0.500) | 0.567 |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | 4/4 | sub3_s3_65 | 0.506 | no | 2/4 | no | no | 0.556 | 0.374 | 0.596 | 0.316 | 0.559 (s=1.0, ratio=0.500) | 0.567 |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | 4/4 | oracle | 0.445 | no | 4/4 | yes | yes | 1.000 | 1.000 | 0.988 | 0.988 | 0.988 (s=1.0, ratio=1.000) | 0.698 |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | 4/4 | oracle_compound | 0.445 | no | 4/4 | yes | yes | 1.000 | 1.000 | 0.988 | 0.988 | 0.988 (s=1.0, ratio=1.000) | 0.698 |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | 4/4 | cmp_s3_55 | 0.698 | yes | 12/8 | no | no | 0.916 | 0.936 | 0.769 | 0.761 | 0.761 (s=strict, ratio=3.000) | 0.501 |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | 4/4 | cmp_s3_65 | 0.698 | yes | 12/8 | no | no | 0.916 | 0.936 | 0.769 | 0.761 | 0.761 (s=strict, ratio=3.000) | 0.501 |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | 4/4 | sub3_s3_55 | 0.698 | yes | 3/4 | no | no | 0.470 | 0.381 | 0.387 | 0.132 | 0.132 | 0.049 |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | 4/4 | sub3_s3_60 | 0.698 | yes | 3/4 | no | no | 0.470 | 0.381 | 0.387 | 0.132 | 0.132 | 0.049 |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | 4/4 | sub3_s3_65 | 0.698 | yes | 3/4 | no | no | 0.470 | 0.381 | 0.387 | 0.132 | 0.132 | 0.049 |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | 4/4 | oracle | 0.810 | no | 4/4 | yes | yes | 1.000 | 1.000 | 0.909 | 0.909 | 0.909 (s=1.0, ratio=1.000) | 0.688 |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | 4/4 | oracle_compound | 0.810 | no | 4/4 | yes | yes | 1.000 | 1.000 | 0.909 | 0.909 | 0.909 (s=1.0, ratio=1.000) | 0.688 |
| Beethoven__Piano_Sonatas__23-1__Duepree05M | 12/8 | cmp_s3_55 | 0.619 | yes | 12/8 | yes | yes | 0.812 | 0.794 | 0.695 | 0.663 | 0.663 (s=1.0, ratio=1.000) | 0.601 |
| Beethoven__Piano_Sonatas__23-1__Duepree05M | 12/8 | cmp_s3_65 | 0.619 | no | 4/4 | no | no | 0.812 | 0.794 | 0.493 | 0.467 | 0.467 (s=strict, ratio=0.333) | 0.201 |
| Beethoven__Piano_Sonatas__23-1__Duepree05M | 12/8 | sub3_s3_55 | 0.619 | yes | 3/4 | no | no | 0.450 | 0.339 | 0.232 | 0.079 | 0.431 (s=2.0, ratio=0.250) | 0.018 |
| Beethoven__Piano_Sonatas__23-1__Duepree05M | 12/8 | sub3_s3_60 | 0.619 | yes | 3/4 | no | no | 0.450 | 0.339 | 0.232 | 0.079 | 0.431 (s=2.0, ratio=0.250) | 0.018 |
| Beethoven__Piano_Sonatas__23-1__Duepree05M | 12/8 | sub3_s3_65 | 0.619 | no | 4/4 | no | no | 0.812 | 0.794 | 0.493 | 0.467 | 0.467 (s=strict, ratio=0.333) | 0.201 |
| Beethoven__Piano_Sonatas__23-1__Duepree05M | 12/8 | oracle | 0.779 | no | 4/4 | no | no | 1.000 | 1.000 | 0.654 | 0.654 | 0.654 (s=strict, ratio=0.333) | 0.329 |
| Beethoven__Piano_Sonatas__23-1__Duepree05M | 12/8 | oracle_compound | 0.779 | no | 12/8 | yes | yes | 1.000 | 1.000 | 0.914 | 0.914 | 0.914 (s=1.0, ratio=1.000) | 0.716 |
| Beethoven__Piano_Sonatas__31-1__ADIG05M | 3/4 | cmp_s3_55 | 0.307 | no | 2/4 | no | no | 0.620 | 0.328 | 0.475 | 0.171 | 0.616 (s=2.0, ratio=0.333) | 0.377 |
| Beethoven__Piano_Sonatas__31-1__ADIG05M | 3/4 | cmp_s3_65 | 0.307 | no | 2/4 | no | no | 0.620 | 0.328 | 0.475 | 0.171 | 0.616 (s=2.0, ratio=0.333) | 0.377 |
| Beethoven__Piano_Sonatas__31-1__ADIG05M | 3/4 | sub3_s3_55 | 0.307 | no | 2/4 | no | no | 0.620 | 0.328 | 0.475 | 0.171 | 0.616 (s=2.0, ratio=0.333) | 0.377 |
| Beethoven__Piano_Sonatas__31-1__ADIG05M | 3/4 | sub3_s3_60 | 0.307 | no | 2/4 | no | no | 0.620 | 0.328 | 0.475 | 0.171 | 0.616 (s=2.0, ratio=0.333) | 0.377 |
| Beethoven__Piano_Sonatas__31-1__ADIG05M | 3/4 | sub3_s3_65 | 0.307 | no | 2/4 | no | no | 0.620 | 0.328 | 0.475 | 0.171 | 0.616 (s=2.0, ratio=0.333) | 0.377 |
| Beethoven__Piano_Sonatas__31-1__ADIG05M | 3/4 | oracle | 0.282 | no | 3/4 | yes | yes | 1.000 | 1.000 | 0.991 | 0.991 | 0.991 (s=1.0, ratio=1.000) | 0.856 |
| Beethoven__Piano_Sonatas__31-1__ADIG05M | 3/4 | oracle_compound | 0.282 | no | 3/4 | yes | yes | 1.000 | 1.000 | 0.991 | 0.991 | 0.991 (s=1.0, ratio=1.000) | 0.856 |
| Chopin__Ballades__2__Denisova17M | 6/8 | cmp_s3_55 | 0.555 | yes | 6/8 | yes | yes | 0.779 | 0.284 | 0.579 | 0.207 | 0.226 (s=2.0, ratio=0.500) | 0.538 |
| Chopin__Ballades__2__Denisova17M | 6/8 | cmp_s3_65 | 0.555 | no | 2/4 | no | no | 0.779 | 0.284 | 0.409 | 0.132 | 0.157 (s=2.0, ratio=0.333) | 0.068 |
| Chopin__Ballades__2__Denisova17M | 6/8 | sub3_s3_55 | 0.555 | yes | 3/4 | no | no | 0.413 | 0.514 | 0.310 | 0.153 | 0.383 (s=2.0, ratio=0.500) | 0.003 |
| Chopin__Ballades__2__Denisova17M | 6/8 | sub3_s3_60 | 0.555 | no | 2/4 | no | no | 0.779 | 0.284 | 0.409 | 0.132 | 0.157 (s=2.0, ratio=0.333) | 0.068 |
| Chopin__Ballades__2__Denisova17M | 6/8 | sub3_s3_65 | 0.555 | no | 2/4 | no | no | 0.779 | 0.284 | 0.409 | 0.132 | 0.157 (s=2.0, ratio=0.333) | 0.068 |
| Chopin__Ballades__2__Denisova17M | 6/8 | oracle | 0.709 | no | 2/4 | no | no | 1.000 | 0.998 | 0.502 | 0.501 | 0.501 (s=strict, ratio=0.333) | 0.079 |
| Chopin__Ballades__2__Denisova17M | 6/8 | oracle_compound | 0.709 | no | 6/8 | yes | yes | 1.000 | 0.998 | 0.891 | 0.890 | 0.891 (s=1.0, ratio=1.000) | 0.690 |
| Chopin__Berceuse_op_57__LeungM07M | 6/8 | cmp_s3_55 | 0.545 | no | 3/4 | no | no | 0.456 | 0.537 | 0.399 | 0.179 | 0.777 (s=2.0, ratio=0.500) | 0.018 |
| Chopin__Berceuse_op_57__LeungM07M | 6/8 | cmp_s3_65 | 0.545 | no | 3/4 | no | no | 0.456 | 0.537 | 0.399 | 0.179 | 0.777 (s=2.0, ratio=0.500) | 0.018 |
| Chopin__Berceuse_op_57__LeungM07M | 6/8 | sub3_s3_55 | 0.545 | no | 3/4 | no | no | 0.456 | 0.537 | 0.399 | 0.179 | 0.777 (s=2.0, ratio=0.500) | 0.018 |
| Chopin__Berceuse_op_57__LeungM07M | 6/8 | sub3_s3_60 | 0.545 | no | 3/4 | no | no | 0.456 | 0.537 | 0.399 | 0.179 | 0.777 (s=2.0, ratio=0.500) | 0.018 |
| Chopin__Berceuse_op_57__LeungM07M | 6/8 | sub3_s3_65 | 0.545 | no | 3/4 | no | no | 0.456 | 0.537 | 0.399 | 0.179 | 0.777 (s=2.0, ratio=0.500) | 0.018 |
| Chopin__Berceuse_op_57__LeungM07M | 6/8 | oracle | 0.658 | no | 2/4 | no | no | 1.000 | 1.000 | 0.580 | 0.580 | 0.580 (s=strict, ratio=0.333) | 0.238 |
| Chopin__Berceuse_op_57__LeungM07M | 6/8 | oracle_compound | 0.658 | no | 6/8 | yes | yes | 1.000 | 1.000 | 0.988 | 0.988 | 0.988 (s=1.0, ratio=1.000) | 0.694 |
| Chopin__Etudes_op_10__10__WangH02M | 12/8 | cmp_s3_55 | 0.582 | yes | 6/8 | no | no | 0.630 | 0.559 | 0.282 | 0.132 | 0.351 (s=0.5, ratio=1.000) | 0.285 |
| Chopin__Etudes_op_10__10__WangH02M | 12/8 | cmp_s3_65 | 0.582 | no | 2/4 | no | no | 0.630 | 0.559 | 0.223 | 0.108 | 0.133 (s=1.0, ratio=0.333) | 0.089 |
| Chopin__Etudes_op_10__10__WangH02M | 12/8 | sub3_s3_55 | 0.582 | yes | 3/4 | no | no | 0.477 | 0.371 | 0.170 | 0.049 | 0.267 (s=1.0, ratio=0.500) | 0.066 |
| Chopin__Etudes_op_10__10__WangH02M | 12/8 | sub3_s3_60 | 0.582 | no | 2/4 | no | no | 0.630 | 0.559 | 0.223 | 0.108 | 0.133 (s=1.0, ratio=0.333) | 0.089 |
| Chopin__Etudes_op_10__10__WangH02M | 12/8 | sub3_s3_65 | 0.582 | no | 2/4 | no | no | 0.630 | 0.559 | 0.223 | 0.108 | 0.133 (s=1.0, ratio=0.333) | 0.089 |
| Chopin__Etudes_op_10__10__WangH02M | 12/8 | oracle | 0.834 | no | 4/4 | no | no | 1.000 | 1.000 | 0.846 | 0.846 | 0.846 (s=strict, ratio=0.333) | 0.723 |
| Chopin__Etudes_op_10__10__WangH02M | 12/8 | oracle_compound | 0.834 | no | 12/8 | yes | yes | 1.000 | 1.000 | 0.918 | 0.918 | 0.918 (s=1.0, ratio=1.000) | 0.812 |
| Chopin__Scherzos__20__Kurz04M | 3/4 | cmp_s3_55 | 0.550 | no | 3/4 | yes | yes | 0.459 | 0.379 | 0.398 | 0.235 | 0.235 (s=1.0, ratio=1.000) | 0.165 |
| Chopin__Scherzos__20__Kurz04M | 3/4 | cmp_s3_65 | 0.550 | no | 3/4 | yes | yes | 0.459 | 0.379 | 0.398 | 0.235 | 0.235 (s=1.0, ratio=1.000) | 0.165 |
| Chopin__Scherzos__20__Kurz04M | 3/4 | sub3_s3_55 | 0.550 | no | 3/4 | yes | yes | 0.459 | 0.379 | 0.398 | 0.235 | 0.235 (s=1.0, ratio=1.000) | 0.165 |
| Chopin__Scherzos__20__Kurz04M | 3/4 | sub3_s3_60 | 0.550 | no | 3/4 | yes | yes | 0.459 | 0.379 | 0.398 | 0.235 | 0.235 (s=1.0, ratio=1.000) | 0.165 |
| Chopin__Scherzos__20__Kurz04M | 3/4 | sub3_s3_65 | 0.550 | no | 3/4 | yes | yes | 0.459 | 0.379 | 0.398 | 0.235 | 0.235 (s=1.0, ratio=1.000) | 0.165 |
| Chopin__Scherzos__20__Kurz04M | 3/4 | oracle | 0.584 | no | 3/4 | yes | yes | 1.000 | 1.000 | 0.887 | 0.886 | 0.886 (s=1.0, ratio=1.000) | 0.538 |
| Chopin__Scherzos__20__Kurz04M | 3/4 | oracle_compound | 0.584 | no | 3/4 | yes | yes | 1.000 | 1.000 | 0.887 | 0.886 | 0.886 (s=1.0, ratio=1.000) | 0.538 |
| Chopin__Scherzos__39__Arciglione13M | 3/4 | cmp_s3_55 | 0.561 | yes | 6/8 | no | no | 0.421 | 0.471 | 0.367 | 0.195 | 0.509 (s=0.5, ratio=2.000) | 0.025 |
| Chopin__Scherzos__39__Arciglione13M | 3/4 | cmp_s3_65 | 0.561 | no | 2/4 | no | no | 0.421 | 0.471 | 0.421 | 0.216 | 0.227 (s=2.0, ratio=0.333) | 0.040 |
| Chopin__Scherzos__39__Arciglione13M | 3/4 | sub3_s3_55 | 0.561 | yes | 3/4 | yes | yes | 0.769 | 0.647 | 0.418 | 0.345 | 0.345 (s=1.0, ratio=1.000) | 0.253 |
| Chopin__Scherzos__39__Arciglione13M | 3/4 | sub3_s3_60 | 0.561 | no | 2/4 | no | no | 0.421 | 0.471 | 0.421 | 0.216 | 0.227 (s=2.0, ratio=0.333) | 0.040 |
| Chopin__Scherzos__39__Arciglione13M | 3/4 | sub3_s3_65 | 0.561 | no | 2/4 | no | no | 0.421 | 0.471 | 0.421 | 0.216 | 0.227 (s=2.0, ratio=0.333) | 0.040 |
| Chopin__Scherzos__39__Arciglione13M | 3/4 | oracle | 0.625 | no | 3/4 | yes | yes | 1.000 | 1.000 | 0.875 | 0.875 | 0.875 (s=1.0, ratio=1.000) | 0.547 |
| Chopin__Scherzos__39__Arciglione13M | 3/4 | oracle_compound | 0.625 | no | 3/4 | yes | yes | 1.000 | 1.000 | 0.875 | 0.875 | 0.875 (s=1.0, ratio=1.000) | 0.547 |
| Schubert__Impromptu_op.90_D.899__2__Denisova11M | 3/4 | cmp_s3_55 | 0.580 | yes | 6/8 | no | no | 0.541 | 0.826 | 0.235 | 0.141 | 0.245 (s=0.5, ratio=2.000) | 0.129 |
| Schubert__Impromptu_op.90_D.899__2__Denisova11M | 3/4 | cmp_s3_65 | 0.580 | no | 2/4 | no | no | 0.541 | 0.826 | 0.240 | 0.175 | 0.175 (s=strict, ratio=0.333) | 0.039 |
| Schubert__Impromptu_op.90_D.899__2__Denisova11M | 3/4 | sub3_s3_55 | 0.580 | yes | 3/4 | yes | yes | 0.720 | 0.674 | 0.242 | 0.171 | 0.171 (s=1.0, ratio=1.000) | 0.064 |
| Schubert__Impromptu_op.90_D.899__2__Denisova11M | 3/4 | sub3_s3_60 | 0.580 | no | 2/4 | no | no | 0.541 | 0.826 | 0.240 | 0.175 | 0.175 (s=strict, ratio=0.333) | 0.039 |
| Schubert__Impromptu_op.90_D.899__2__Denisova11M | 3/4 | sub3_s3_65 | 0.580 | no | 2/4 | no | no | 0.541 | 0.826 | 0.240 | 0.175 | 0.175 (s=strict, ratio=0.333) | 0.039 |
| Schubert__Impromptu_op.90_D.899__2__Denisova11M | 3/4 | oracle | 0.685 | no | 3/4 | yes | yes | 1.000 | 1.000 | 0.752 | 0.752 | 0.752 (s=1.0, ratio=1.000) | 0.416 |
| Schubert__Impromptu_op.90_D.899__2__Denisova11M | 3/4 | oracle_compound | 0.685 | no | 3/4 | yes | yes | 1.000 | 1.000 | 0.752 | 0.752 | 0.752 (s=1.0, ratio=1.000) | 0.416 |
| Schubert__Piano_Sonatas__894-2_no_repeat__Lee10M | 3/8 | cmp_s3_55 | 0.456 | no | 3/4 | no | yes | 0.916 | 0.918 | 0.936 | 0.911 | 0.911 (s=2.0, ratio=1.000) | 0.825 |
| Schubert__Piano_Sonatas__894-2_no_repeat__Lee10M | 3/8 | cmp_s3_65 | 0.456 | no | 3/4 | no | yes | 0.916 | 0.918 | 0.936 | 0.911 | 0.911 (s=2.0, ratio=1.000) | 0.825 |
| Schubert__Piano_Sonatas__894-2_no_repeat__Lee10M | 3/8 | sub3_s3_55 | 0.456 | no | 3/4 | no | yes | 0.916 | 0.918 | 0.936 | 0.911 | 0.911 (s=2.0, ratio=1.000) | 0.825 |
| Schubert__Piano_Sonatas__894-2_no_repeat__Lee10M | 3/8 | sub3_s3_60 | 0.456 | no | 3/4 | no | yes | 0.916 | 0.918 | 0.936 | 0.911 | 0.911 (s=2.0, ratio=1.000) | 0.825 |
| Schubert__Piano_Sonatas__894-2_no_repeat__Lee10M | 3/8 | sub3_s3_65 | 0.456 | no | 3/4 | no | yes | 0.916 | 0.918 | 0.936 | 0.911 | 0.911 (s=2.0, ratio=1.000) | 0.825 |
| Schubert__Piano_Sonatas__894-2_no_repeat__Lee10M | 3/8 | oracle | 0.405 | no | 3/4 | no | yes | 1.000 | 1.000 | 0.995 | 0.995 | 0.995 (s=2.0, ratio=1.000) | 0.862 |
| Schubert__Piano_Sonatas__894-2_no_repeat__Lee10M | 3/8 | oracle_compound | 0.405 | no | 3/4 | no | yes | 1.000 | 1.000 | 0.995 | 0.995 | 0.995 (s=2.0, ratio=1.000) | 0.862 |

## Tier transkun

### Means: all 14 (14 pieces)

| subset | pieces | time signature | beat_f1 | downbeat_f1 | subbeat_acc | barpos_acc | barpos_equiv | notevalue_acc |
|---|---|---|---|---|---|---|---|---|
| cmp_off | n=14 | ts_exact 4, ts_equiv 5 | 0.645 | 0.610 | 0.501 | 0.362 | 0.459 | 0.317 |
| ours_default | n=14 | ts_exact 4, ts_equiv 5 | 0.645 | 0.610 | 0.513 | 0.373 | 0.470 | 0.341 |
| cmp_s3_55 (参考 (選択には不使用)) | n=14 | ts_exact 4, ts_equiv 5 | 0.645 | 0.610 | 0.521 | 0.374 | 0.522 | 0.391 |
| cmp_s3_65 (参考 (選択には不使用)) | n=14 | ts_exact 3, ts_equiv 4 | 0.645 | 0.610 | 0.499 | 0.359 | 0.456 | 0.312 |
| sub3_s3_55 (参考 (選択には不使用)) | n=14 | ts_exact 5, ts_equiv 6 | 0.601 | 0.550 | 0.443 | 0.292 | 0.451 | 0.279 |
| sub3_s3_60 (参考 (選択には不使用)) | n=14 | ts_exact 3, ts_equiv 4 | 0.588 | 0.538 | 0.453 | 0.286 | 0.409 | 0.266 |
| sub3_s3_65 (参考 (選択には不使用)) | n=14 | ts_exact 3, ts_equiv 4 | 0.613 | 0.570 | 0.472 | 0.314 | 0.411 | 0.280 |
| fixed | n=14 | ts_exact 3, ts_equiv 3 | 0.257 | 0.074 | 0.189 | 0.045 | 0.069 | - |
| musescore | n=14 | ts_exact 7, ts_equiv 7 | 0.502 | 0.228 | 0.367 | 0.116 | 0.176 | - |
| oracle | n=14 | ts_exact 9, ts_equiv 10 | 1.000 | 0.999 | 0.825 | 0.824 | 0.825 | 0.545 |
| oracle_compound | n=14 | ts_exact 13, ts_equiv 14 | 1.000 | 0.999 | 0.907 | 0.906 | 0.907 | 0.657 |

### Means: asap5 (5 pieces)

| subset | pieces | time signature | beat_f1 | downbeat_f1 | subbeat_acc | barpos_acc | barpos_equiv | notevalue_acc |
|---|---|---|---|---|---|---|---|---|
| cmp_off | n=5 | ts_exact 3, ts_equiv 3 | 0.680 | 0.689 | 0.604 | 0.493 | 0.542 | 0.525 |
| ours_default | n=5 | ts_exact 2, ts_equiv 2 | 0.680 | 0.689 | 0.597 | 0.485 | 0.535 | 0.511 |
| cmp_s3_55 (参考 (選択には不使用)) | n=5 | ts_exact 2, ts_equiv 2 | 0.680 | 0.689 | 0.597 | 0.485 | 0.535 | 0.511 |
| cmp_s3_65 (参考 (選択には不使用)) | n=5 | ts_exact 2, ts_equiv 2 | 0.680 | 0.689 | 0.597 | 0.485 | 0.535 | 0.511 |
| sub3_s3_55 (参考 (選択には不使用)) | n=5 | ts_exact 2, ts_equiv 2 | 0.591 | 0.578 | 0.521 | 0.360 | 0.409 | 0.420 |
| sub3_s3_60 (参考 (選択には不使用)) | n=5 | ts_exact 2, ts_equiv 2 | 0.591 | 0.578 | 0.521 | 0.360 | 0.409 | 0.420 |
| sub3_s3_65 (参考 (選択には不使用)) | n=5 | ts_exact 2, ts_equiv 2 | 0.591 | 0.578 | 0.521 | 0.360 | 0.409 | 0.420 |
| fixed | n=5 | ts_exact 3, ts_equiv 3 | 0.242 | 0.088 | 0.217 | 0.053 | 0.109 | - |
| musescore | n=5 | ts_exact 3, ts_equiv 3 | 0.484 | 0.205 | 0.358 | 0.126 | 0.168 | - |
| oracle | n=5 | ts_exact 5, ts_equiv 5 | 1.000 | 0.999 | 0.893 | 0.891 | 0.893 | 0.607 |
| oracle_compound | n=5 | ts_exact 5, ts_equiv 5 | 1.000 | 0.999 | 0.893 | 0.891 | 0.893 | 0.607 |

### Means: asap_test2 (9 pieces)

| subset | pieces | time signature | beat_f1 | downbeat_f1 | subbeat_acc | barpos_acc | barpos_equiv | notevalue_acc |
|---|---|---|---|---|---|---|---|---|
| cmp_off | n=9 | ts_exact 1, ts_equiv 2 | 0.626 | 0.566 | 0.444 | 0.289 | 0.412 | 0.202 |
| ours_default | n=9 | ts_exact 2, ts_equiv 3 | 0.626 | 0.566 | 0.466 | 0.310 | 0.433 | 0.247 |
| cmp_s3_55 (参考 (選択には不使用)) | n=9 | ts_exact 2, ts_equiv 3 | 0.626 | 0.566 | 0.479 | 0.312 | 0.515 | 0.325 |
| cmp_s3_65 (参考 (選択には不使用)) | n=9 | ts_exact 1, ts_equiv 2 | 0.626 | 0.566 | 0.444 | 0.289 | 0.412 | 0.202 |
| sub3_s3_55 (参考 (選択には不使用)) | n=9 | ts_exact 3, ts_equiv 4 | 0.607 | 0.535 | 0.400 | 0.254 | 0.474 | 0.200 |
| sub3_s3_60 (参考 (選択には不使用)) | n=9 | ts_exact 1, ts_equiv 2 | 0.586 | 0.516 | 0.416 | 0.245 | 0.408 | 0.181 |
| sub3_s3_65 (参考 (選択には不使用)) | n=9 | ts_exact 1, ts_equiv 2 | 0.626 | 0.566 | 0.444 | 0.289 | 0.412 | 0.202 |
| fixed | n=9 | ts_exact 0, ts_equiv 0 | 0.265 | 0.067 | 0.173 | 0.040 | 0.047 | - |
| musescore | n=9 | ts_exact 4, ts_equiv 4 | 0.512 | 0.241 | 0.371 | 0.110 | 0.181 | - |
| oracle | n=9 | ts_exact 4, ts_equiv 5 | 1.000 | 1.000 | 0.788 | 0.787 | 0.787 | 0.511 |
| oracle_compound | n=9 | ts_exact 8, ts_equiv 9 | 1.000 | 1.000 | 0.914 | 0.914 | 0.914 | 0.686 |

### Means: annotated compound (4 pieces)

| subset | pieces | time signature | beat_f1 | downbeat_f1 | subbeat_acc | barpos_acc | barpos_equiv | notevalue_acc |
|---|---|---|---|---|---|---|---|---|
| cmp_off | n=4 | ts_exact 0, ts_equiv 0 | 0.669 | 0.544 | 0.383 | 0.222 | 0.385 | 0.094 |
| ours_default | n=4 | ts_exact 1, ts_equiv 1 | 0.669 | 0.544 | 0.433 | 0.270 | 0.433 | 0.194 |
| cmp_s3_55 (参考 (選択には不使用)) | n=4 | ts_exact 2, ts_equiv 2 | 0.669 | 0.544 | 0.488 | 0.294 | 0.504 | 0.361 |
| cmp_s3_65 (参考 (選択には不使用)) | n=4 | ts_exact 0, ts_equiv 0 | 0.669 | 0.544 | 0.383 | 0.222 | 0.385 | 0.094 |
| sub3_s3_55 (参考 (選択には不使用)) | n=4 | ts_exact 0, ts_equiv 0 | 0.449 | 0.441 | 0.280 | 0.115 | 0.466 | 0.023 |
| sub3_s3_60 (参考 (選択には不使用)) | n=4 | ts_exact 0, ts_equiv 0 | 0.579 | 0.430 | 0.318 | 0.124 | 0.376 | 0.046 |
| sub3_s3_65 (参考 (選択には不使用)) | n=4 | ts_exact 0, ts_equiv 0 | 0.669 | 0.544 | 0.383 | 0.222 | 0.385 | 0.094 |
| fixed | n=4 | ts_exact 0, ts_equiv 0 | 0.230 | 0.066 | 0.106 | 0.025 | 0.041 | - |
| musescore | n=4 | ts_exact 0, ts_equiv 0 | 0.468 | 0.186 | 0.353 | 0.105 | 0.156 | - |
| oracle | n=4 | ts_exact 0, ts_equiv 0 | 1.000 | 0.999 | 0.644 | 0.644 | 0.644 | 0.339 |
| oracle_compound | n=4 | ts_exact 4, ts_equiv 4 | 1.000 | 0.999 | 0.929 | 0.928 | 0.929 | 0.731 |

### Means: simple (10 pieces)

| subset | pieces | time signature | beat_f1 | downbeat_f1 | subbeat_acc | barpos_acc | barpos_equiv | notevalue_acc |
|---|---|---|---|---|---|---|---|---|
| cmp_off | n=10 | ts_exact 4, ts_equiv 5 | 0.636 | 0.637 | 0.549 | 0.417 | 0.488 | 0.407 |
| ours_default | n=10 | ts_exact 3, ts_equiv 4 | 0.636 | 0.637 | 0.545 | 0.414 | 0.484 | 0.400 |
| cmp_s3_55 (参考 (選択には不使用)) | n=10 | ts_exact 2, ts_equiv 3 | 0.636 | 0.637 | 0.534 | 0.406 | 0.529 | 0.403 |
| cmp_s3_65 (参考 (選択には不使用)) | n=10 | ts_exact 3, ts_equiv 4 | 0.636 | 0.637 | 0.545 | 0.414 | 0.484 | 0.400 |
| sub3_s3_55 (参考 (選択には不使用)) | n=10 | ts_exact 5, ts_equiv 6 | 0.662 | 0.594 | 0.509 | 0.363 | 0.445 | 0.381 |
| sub3_s3_60 (参考 (選択には不使用)) | n=10 | ts_exact 3, ts_equiv 4 | 0.591 | 0.581 | 0.507 | 0.351 | 0.422 | 0.354 |
| sub3_s3_65 (参考 (選択には不使用)) | n=10 | ts_exact 3, ts_equiv 4 | 0.591 | 0.581 | 0.507 | 0.351 | 0.422 | 0.354 |
| fixed | n=10 | ts_exact 3, ts_equiv 3 | 0.268 | 0.078 | 0.222 | 0.053 | 0.081 | - |
| musescore | n=10 | ts_exact 7, ts_equiv 7 | 0.516 | 0.245 | 0.372 | 0.120 | 0.184 | - |
| oracle | n=10 | ts_exact 9, ts_equiv 10 | 1.000 | 0.999 | 0.898 | 0.897 | 0.898 | 0.628 |
| oracle_compound | n=10 | ts_exact 9, ts_equiv 10 | 1.000 | 0.999 | 0.898 | 0.897 | 0.898 | 0.628 |

### Means over the pieces a variant fires on / does not fire on

| variant | subset | pieces | beat_f1 | downbeat_f1 | subbeat_acc | barpos_acc | barpos_equiv | notevalue_acc |
|---|---|---|---|---|---|---|---|---|
| cmp_s3_55 | fired | 7 | 0.651 | 0.607 | 0.468 | 0.331 | 0.442 | 0.317 |
| (cmp_off on the same pieces) | | 7 | 0.651 | 0.607 | 0.429 | 0.306 | 0.315 | 0.170 |
| cmp_s3_55 | not_fired | 7 | 0.640 | 0.613 | 0.574 | 0.417 | 0.602 | 0.465 |
| cmp_s3_60 | fired | 2 | 0.864 | 0.865 | 0.733 | 0.713 | 0.713 | 0.557 |
| (cmp_off on the same pieces) | | 2 | 0.864 | 0.865 | 0.653 | 0.636 | 0.636 | 0.391 |
| cmp_s3_60 | not_fired | 12 | 0.609 | 0.568 | 0.476 | 0.316 | 0.429 | 0.305 |
| cmp_s3_65 | fired | 1 | 0.916 | 0.936 | 0.772 | 0.764 | 0.764 | 0.504 |
| (cmp_off on the same pieces) | | 1 | 0.916 | 0.936 | 0.808 | 0.801 | 0.801 | 0.573 |
| cmp_s3_65 | not_fired | 13 | 0.625 | 0.585 | 0.478 | 0.328 | 0.432 | 0.298 |

### Per piece, chosen vs cmp_off (tier transkun)

| Piece | reference | Method | S3 | fired | written | ts_exact | ts_equiv | beat F1 | downbeat F1 | sub-beat | bar-pos | bar-pos equiv | notevalue |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Beethoven__Piano_Sonatas__10-1__Hou02M | 2/4 | cmp_off | 0.380 | no | 2/4 | yes | yes | 0.780 | 0.778 | 0.775 | 0.767 | 0.767 (s=1.0, ratio=1.000) | 0.606 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | 2/4 | ours_default | 0.380 | no | 2/4 | yes | yes | 0.780 | 0.778 | 0.775 | 0.767 | 0.767 (s=1.0, ratio=1.000) | 0.606 |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | 4/4 | cmp_off | 0.516 | no | 3/4 | no | no | 0.520 | 0.768 | 0.434 | 0.235 | 0.235 | 0.728 |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | 4/4 | ours_default | 0.516 | no | 3/4 | no | no | 0.520 | 0.768 | 0.434 | 0.235 | 0.235 | 0.728 |
| Liszt__Transcendental_Etudes__10__CaoJ03M | 2/4 | cmp_off | 0.549 | no | 2/4 | yes | yes | 0.629 | 0.588 | 0.408 | 0.346 | 0.348 (s=1.0, ratio=1.000) | 0.138 |
| Liszt__Transcendental_Etudes__10__CaoJ03M | 2/4 | ours_default | 0.549 | no | 2/4 | yes | yes | 0.629 | 0.588 | 0.408 | 0.346 | 0.348 (s=1.0, ratio=1.000) | 0.138 |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | 4/4 | cmp_off | 0.505 | no | 2/4 | no | no | 0.556 | 0.374 | 0.595 | 0.315 | 0.559 (s=1.0, ratio=0.500) | 0.580 |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | 4/4 | ours_default | 0.505 | no | 2/4 | no | no | 0.556 | 0.374 | 0.595 | 0.315 | 0.559 (s=1.0, ratio=0.500) | 0.580 |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | 4/4 | cmp_off | 0.701 | no | 4/4 | yes | yes | 0.916 | 0.936 | 0.808 | 0.801 | 0.801 (s=1.0, ratio=1.000) | 0.573 |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | 4/4 | ours_default | 0.701 | yes | 12/8 | no | no | 0.916 | 0.936 | 0.772 | 0.764 | 0.764 (s=strict, ratio=3.000) | 0.504 |
| Beethoven__Piano_Sonatas__23-1__Duepree05M | 12/8 | cmp_off | 0.619 | no | 4/4 | no | no | 0.812 | 0.794 | 0.498 | 0.472 | 0.472 (s=strict, ratio=0.333) | 0.209 |
| Beethoven__Piano_Sonatas__23-1__Duepree05M | 12/8 | ours_default | 0.619 | yes | 12/8 | yes | yes | 0.812 | 0.794 | 0.694 | 0.663 | 0.663 (s=1.0, ratio=1.000) | 0.609 |
| Beethoven__Piano_Sonatas__31-1__ADIG05M | 3/4 | cmp_off | 0.302 | no | 2/4 | no | no | 0.620 | 0.328 | 0.471 | 0.170 | 0.615 (s=2.0, ratio=0.333) | 0.364 |
| Beethoven__Piano_Sonatas__31-1__ADIG05M | 3/4 | ours_default | 0.302 | no | 2/4 | no | no | 0.620 | 0.328 | 0.471 | 0.170 | 0.615 (s=2.0, ratio=0.333) | 0.364 |
| Chopin__Ballades__2__Denisova17M | 6/8 | cmp_off | 0.563 | no | 2/4 | no | no | 0.779 | 0.284 | 0.419 | 0.134 | 0.159 (s=2.0, ratio=0.333) | 0.073 |
| Chopin__Ballades__2__Denisova17M | 6/8 | ours_default | 0.563 | no | 2/4 | no | no | 0.779 | 0.284 | 0.419 | 0.134 | 0.159 (s=2.0, ratio=0.333) | 0.073 |
| Chopin__Berceuse_op_57__LeungM07M | 6/8 | cmp_off | 0.545 | no | 3/4 | no | no | 0.456 | 0.537 | 0.398 | 0.178 | 0.777 (s=2.0, ratio=0.500) | 0.015 |
| Chopin__Berceuse_op_57__LeungM07M | 6/8 | ours_default | 0.545 | no | 3/4 | no | no | 0.456 | 0.537 | 0.398 | 0.178 | 0.777 (s=2.0, ratio=0.500) | 0.015 |
| Chopin__Etudes_op_10__10__WangH02M | 12/8 | cmp_off | 0.586 | no | 2/4 | no | no | 0.630 | 0.559 | 0.219 | 0.105 | 0.132 (s=1.0, ratio=0.333) | 0.080 |
| Chopin__Etudes_op_10__10__WangH02M | 12/8 | ours_default | 0.586 | no | 2/4 | no | no | 0.630 | 0.559 | 0.219 | 0.105 | 0.132 (s=1.0, ratio=0.333) | 0.080 |
| Chopin__Scherzos__20__Kurz04M | 3/4 | cmp_off | 0.552 | no | 3/4 | yes | yes | 0.459 | 0.379 | 0.399 | 0.237 | 0.237 (s=1.0, ratio=1.000) | 0.169 |
| Chopin__Scherzos__20__Kurz04M | 3/4 | ours_default | 0.552 | no | 3/4 | yes | yes | 0.459 | 0.379 | 0.399 | 0.237 | 0.237 (s=1.0, ratio=1.000) | 0.169 |
| Chopin__Scherzos__39__Arciglione13M | 3/4 | cmp_off | 0.573 | no | 2/4 | no | no | 0.421 | 0.471 | 0.422 | 0.217 | 0.232 (s=2.0, ratio=0.333) | 0.043 |
| Chopin__Scherzos__39__Arciglione13M | 3/4 | ours_default | 0.573 | no | 2/4 | no | no | 0.421 | 0.471 | 0.422 | 0.217 | 0.232 (s=2.0, ratio=0.333) | 0.043 |
| Schubert__Impromptu_op.90_D.899__2__Denisova11M | 3/4 | cmp_off | 0.575 | no | 2/4 | no | no | 0.541 | 0.826 | 0.237 | 0.175 | 0.175 (s=strict, ratio=0.333) | 0.041 |
| Schubert__Impromptu_op.90_D.899__2__Denisova11M | 3/4 | ours_default | 0.575 | no | 2/4 | no | no | 0.541 | 0.826 | 0.237 | 0.175 | 0.175 (s=strict, ratio=0.333) | 0.041 |
| Schubert__Piano_Sonatas__894-2_no_repeat__Lee10M | 3/8 | cmp_off | 0.438 | no | 3/4 | no | yes | 0.916 | 0.918 | 0.936 | 0.910 | 0.910 (s=2.0, ratio=1.000) | 0.825 |
| Schubert__Piano_Sonatas__894-2_no_repeat__Lee10M | 3/8 | ours_default | 0.438 | no | 3/4 | no | yes | 0.916 | 0.918 | 0.936 | 0.910 | 0.910 (s=2.0, ratio=1.000) | 0.825 |

### Per piece, other methods (tier transkun)

| Piece | reference | Method | S3 | fired | written | ts_exact | ts_equiv | beat F1 | downbeat F1 | sub-beat | bar-pos | bar-pos equiv | notevalue |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Beethoven__Piano_Sonatas__10-1__Hou02M | 2/4 | cmp_s3_55 | 0.380 | no | 2/4 | yes | yes | 0.780 | 0.778 | 0.775 | 0.767 | 0.767 (s=1.0, ratio=1.000) | 0.606 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | 2/4 | cmp_s3_65 | 0.380 | no | 2/4 | yes | yes | 0.780 | 0.778 | 0.775 | 0.767 | 0.767 (s=1.0, ratio=1.000) | 0.606 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | 2/4 | sub3_s3_55 | 0.380 | no | 2/4 | yes | yes | 0.780 | 0.778 | 0.775 | 0.767 | 0.767 (s=1.0, ratio=1.000) | 0.606 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | 2/4 | sub3_s3_60 | 0.380 | no | 2/4 | yes | yes | 0.780 | 0.778 | 0.775 | 0.767 | 0.767 (s=1.0, ratio=1.000) | 0.606 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | 2/4 | sub3_s3_65 | 0.380 | no | 2/4 | yes | yes | 0.780 | 0.778 | 0.775 | 0.767 | 0.767 (s=1.0, ratio=1.000) | 0.606 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | 2/4 | oracle | 0.228 | no | 2/4 | yes | yes | 1.000 | 1.000 | 0.950 | 0.950 | 0.950 (s=1.0, ratio=1.000) | 0.627 |
| Beethoven__Piano_Sonatas__10-1__Hou02M | 2/4 | oracle_compound | 0.228 | no | 2/4 | yes | yes | 1.000 | 1.000 | 0.950 | 0.950 | 0.950 (s=1.0, ratio=1.000) | 0.627 |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | 4/4 | cmp_s3_55 | 0.516 | no | 3/4 | no | no | 0.520 | 0.768 | 0.434 | 0.235 | 0.235 | 0.728 |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | 4/4 | cmp_s3_65 | 0.516 | no | 3/4 | no | no | 0.520 | 0.768 | 0.434 | 0.235 | 0.235 | 0.728 |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | 4/4 | sub3_s3_55 | 0.516 | no | 3/4 | no | no | 0.520 | 0.768 | 0.434 | 0.235 | 0.235 | 0.728 |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | 4/4 | sub3_s3_60 | 0.516 | no | 3/4 | no | no | 0.520 | 0.768 | 0.434 | 0.235 | 0.235 | 0.728 |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | 4/4 | sub3_s3_65 | 0.516 | no | 3/4 | no | no | 0.520 | 0.768 | 0.434 | 0.235 | 0.235 | 0.728 |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | 4/4 | oracle | 0.351 | no | 4/4 | yes | yes | 1.000 | 1.000 | 0.925 | 0.925 | 0.925 (s=1.0, ratio=1.000) | 0.773 |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | 4/4 | oracle_compound | 0.351 | no | 4/4 | yes | yes | 1.000 | 1.000 | 0.925 | 0.925 | 0.925 (s=1.0, ratio=1.000) | 0.773 |
| Liszt__Transcendental_Etudes__10__CaoJ03M | 2/4 | cmp_s3_55 | 0.549 | no | 2/4 | yes | yes | 0.629 | 0.588 | 0.408 | 0.346 | 0.348 (s=1.0, ratio=1.000) | 0.138 |
| Liszt__Transcendental_Etudes__10__CaoJ03M | 2/4 | cmp_s3_65 | 0.549 | no | 2/4 | yes | yes | 0.629 | 0.588 | 0.408 | 0.346 | 0.348 (s=1.0, ratio=1.000) | 0.138 |
| Liszt__Transcendental_Etudes__10__CaoJ03M | 2/4 | sub3_s3_55 | 0.549 | no | 2/4 | yes | yes | 0.629 | 0.588 | 0.408 | 0.346 | 0.348 (s=1.0, ratio=1.000) | 0.138 |
| Liszt__Transcendental_Etudes__10__CaoJ03M | 2/4 | sub3_s3_60 | 0.549 | no | 2/4 | yes | yes | 0.629 | 0.588 | 0.408 | 0.346 | 0.348 (s=1.0, ratio=1.000) | 0.138 |
| Liszt__Transcendental_Etudes__10__CaoJ03M | 2/4 | sub3_s3_65 | 0.549 | no | 2/4 | yes | yes | 0.629 | 0.588 | 0.408 | 0.346 | 0.348 (s=1.0, ratio=1.000) | 0.138 |
| Liszt__Transcendental_Etudes__10__CaoJ03M | 2/4 | oracle | 0.604 | no | 2/4 | yes | yes | 1.000 | 0.995 | 0.693 | 0.685 | 0.693 (s=1.0, ratio=1.000) | 0.245 |
| Liszt__Transcendental_Etudes__10__CaoJ03M | 2/4 | oracle_compound | 0.604 | no | 2/4 | yes | yes | 1.000 | 0.995 | 0.693 | 0.685 | 0.693 (s=1.0, ratio=1.000) | 0.245 |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | 4/4 | cmp_s3_55 | 0.505 | no | 2/4 | no | no | 0.556 | 0.374 | 0.595 | 0.315 | 0.559 (s=1.0, ratio=0.500) | 0.580 |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | 4/4 | cmp_s3_65 | 0.505 | no | 2/4 | no | no | 0.556 | 0.374 | 0.595 | 0.315 | 0.559 (s=1.0, ratio=0.500) | 0.580 |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | 4/4 | sub3_s3_55 | 0.505 | no | 2/4 | no | no | 0.556 | 0.374 | 0.595 | 0.315 | 0.559 (s=1.0, ratio=0.500) | 0.580 |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | 4/4 | sub3_s3_60 | 0.505 | no | 2/4 | no | no | 0.556 | 0.374 | 0.595 | 0.315 | 0.559 (s=1.0, ratio=0.500) | 0.580 |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | 4/4 | sub3_s3_65 | 0.505 | no | 2/4 | no | no | 0.556 | 0.374 | 0.595 | 0.315 | 0.559 (s=1.0, ratio=0.500) | 0.580 |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | 4/4 | oracle | 0.435 | no | 4/4 | yes | yes | 1.000 | 1.000 | 0.988 | 0.988 | 0.988 (s=1.0, ratio=1.000) | 0.700 |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | 4/4 | oracle_compound | 0.435 | no | 4/4 | yes | yes | 1.000 | 1.000 | 0.988 | 0.988 | 0.988 (s=1.0, ratio=1.000) | 0.700 |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | 4/4 | cmp_s3_55 | 0.701 | yes | 12/8 | no | no | 0.916 | 0.936 | 0.772 | 0.764 | 0.764 (s=strict, ratio=3.000) | 0.504 |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | 4/4 | cmp_s3_65 | 0.701 | yes | 12/8 | no | no | 0.916 | 0.936 | 0.772 | 0.764 | 0.764 (s=strict, ratio=3.000) | 0.504 |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | 4/4 | sub3_s3_55 | 0.701 | yes | 3/4 | no | no | 0.470 | 0.381 | 0.391 | 0.138 | 0.138 | 0.048 |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | 4/4 | sub3_s3_60 | 0.701 | yes | 3/4 | no | no | 0.470 | 0.381 | 0.391 | 0.138 | 0.138 | 0.048 |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | 4/4 | sub3_s3_65 | 0.701 | yes | 3/4 | no | no | 0.470 | 0.381 | 0.391 | 0.138 | 0.138 | 0.048 |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | 4/4 | oracle | 0.801 | no | 4/4 | yes | yes | 1.000 | 1.000 | 0.908 | 0.908 | 0.908 (s=1.0, ratio=1.000) | 0.690 |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | 4/4 | oracle_compound | 0.801 | no | 4/4 | yes | yes | 1.000 | 1.000 | 0.908 | 0.908 | 0.908 (s=1.0, ratio=1.000) | 0.690 |
| Beethoven__Piano_Sonatas__23-1__Duepree05M | 12/8 | cmp_s3_55 | 0.619 | yes | 12/8 | yes | yes | 0.812 | 0.794 | 0.694 | 0.663 | 0.663 (s=1.0, ratio=1.000) | 0.609 |
| Beethoven__Piano_Sonatas__23-1__Duepree05M | 12/8 | cmp_s3_65 | 0.619 | no | 4/4 | no | no | 0.812 | 0.794 | 0.498 | 0.472 | 0.472 (s=strict, ratio=0.333) | 0.209 |
| Beethoven__Piano_Sonatas__23-1__Duepree05M | 12/8 | sub3_s3_55 | 0.619 | yes | 3/4 | no | no | 0.450 | 0.339 | 0.238 | 0.080 | 0.436 (s=2.0, ratio=0.250) | 0.016 |
| Beethoven__Piano_Sonatas__23-1__Duepree05M | 12/8 | sub3_s3_60 | 0.619 | yes | 3/4 | no | no | 0.450 | 0.339 | 0.238 | 0.080 | 0.436 (s=2.0, ratio=0.250) | 0.016 |
| Beethoven__Piano_Sonatas__23-1__Duepree05M | 12/8 | sub3_s3_65 | 0.619 | no | 4/4 | no | no | 0.812 | 0.794 | 0.498 | 0.472 | 0.472 (s=strict, ratio=0.333) | 0.209 |
| Beethoven__Piano_Sonatas__23-1__Duepree05M | 12/8 | oracle | 0.773 | no | 4/4 | no | no | 1.000 | 1.000 | 0.652 | 0.652 | 0.652 (s=strict, ratio=0.333) | 0.332 |
| Beethoven__Piano_Sonatas__23-1__Duepree05M | 12/8 | oracle_compound | 0.773 | no | 12/8 | yes | yes | 1.000 | 1.000 | 0.915 | 0.915 | 0.915 (s=1.0, ratio=1.000) | 0.719 |
| Beethoven__Piano_Sonatas__31-1__ADIG05M | 3/4 | cmp_s3_55 | 0.302 | no | 2/4 | no | no | 0.620 | 0.328 | 0.471 | 0.170 | 0.615 (s=2.0, ratio=0.333) | 0.364 |
| Beethoven__Piano_Sonatas__31-1__ADIG05M | 3/4 | cmp_s3_65 | 0.302 | no | 2/4 | no | no | 0.620 | 0.328 | 0.471 | 0.170 | 0.615 (s=2.0, ratio=0.333) | 0.364 |
| Beethoven__Piano_Sonatas__31-1__ADIG05M | 3/4 | sub3_s3_55 | 0.302 | no | 2/4 | no | no | 0.620 | 0.328 | 0.471 | 0.170 | 0.615 (s=2.0, ratio=0.333) | 0.364 |
| Beethoven__Piano_Sonatas__31-1__ADIG05M | 3/4 | sub3_s3_60 | 0.302 | no | 2/4 | no | no | 0.620 | 0.328 | 0.471 | 0.170 | 0.615 (s=2.0, ratio=0.333) | 0.364 |
| Beethoven__Piano_Sonatas__31-1__ADIG05M | 3/4 | sub3_s3_65 | 0.302 | no | 2/4 | no | no | 0.620 | 0.328 | 0.471 | 0.170 | 0.615 (s=2.0, ratio=0.333) | 0.364 |
| Beethoven__Piano_Sonatas__31-1__ADIG05M | 3/4 | oracle | 0.285 | no | 3/4 | yes | yes | 1.000 | 1.000 | 0.991 | 0.991 | 0.991 (s=1.0, ratio=1.000) | 0.849 |
| Beethoven__Piano_Sonatas__31-1__ADIG05M | 3/4 | oracle_compound | 0.285 | no | 3/4 | yes | yes | 1.000 | 1.000 | 0.991 | 0.991 | 0.991 (s=1.0, ratio=1.000) | 0.849 |
| Chopin__Ballades__2__Denisova17M | 6/8 | cmp_s3_55 | 0.563 | yes | 6/8 | yes | yes | 0.779 | 0.284 | 0.585 | 0.204 | 0.228 (s=2.0, ratio=0.500) | 0.533 |
| Chopin__Ballades__2__Denisova17M | 6/8 | cmp_s3_65 | 0.563 | no | 2/4 | no | no | 0.779 | 0.284 | 0.419 | 0.134 | 0.159 (s=2.0, ratio=0.333) | 0.073 |
| Chopin__Ballades__2__Denisova17M | 6/8 | sub3_s3_55 | 0.563 | yes | 3/4 | no | no | 0.413 | 0.514 | 0.320 | 0.157 | 0.391 (s=2.0, ratio=0.500) | 0.003 |
| Chopin__Ballades__2__Denisova17M | 6/8 | sub3_s3_60 | 0.563 | no | 2/4 | no | no | 0.779 | 0.284 | 0.419 | 0.134 | 0.159 (s=2.0, ratio=0.333) | 0.073 |
| Chopin__Ballades__2__Denisova17M | 6/8 | sub3_s3_65 | 0.563 | no | 2/4 | no | no | 0.779 | 0.284 | 0.419 | 0.134 | 0.159 (s=2.0, ratio=0.333) | 0.073 |
| Chopin__Ballades__2__Denisova17M | 6/8 | oracle | 0.714 | no | 2/4 | no | no | 1.000 | 0.998 | 0.506 | 0.505 | 0.505 (s=strict, ratio=0.333) | 0.082 |
| Chopin__Ballades__2__Denisova17M | 6/8 | oracle_compound | 0.714 | no | 6/8 | yes | yes | 1.000 | 0.998 | 0.893 | 0.891 | 0.893 (s=1.0, ratio=1.000) | 0.702 |
| Chopin__Berceuse_op_57__LeungM07M | 6/8 | cmp_s3_55 | 0.545 | no | 3/4 | no | no | 0.456 | 0.537 | 0.398 | 0.178 | 0.777 (s=2.0, ratio=0.500) | 0.015 |
| Chopin__Berceuse_op_57__LeungM07M | 6/8 | cmp_s3_65 | 0.545 | no | 3/4 | no | no | 0.456 | 0.537 | 0.398 | 0.178 | 0.777 (s=2.0, ratio=0.500) | 0.015 |
| Chopin__Berceuse_op_57__LeungM07M | 6/8 | sub3_s3_55 | 0.545 | no | 3/4 | no | no | 0.456 | 0.537 | 0.398 | 0.178 | 0.777 (s=2.0, ratio=0.500) | 0.015 |
| Chopin__Berceuse_op_57__LeungM07M | 6/8 | sub3_s3_60 | 0.545 | no | 3/4 | no | no | 0.456 | 0.537 | 0.398 | 0.178 | 0.777 (s=2.0, ratio=0.500) | 0.015 |
| Chopin__Berceuse_op_57__LeungM07M | 6/8 | sub3_s3_65 | 0.545 | no | 3/4 | no | no | 0.456 | 0.537 | 0.398 | 0.178 | 0.777 (s=2.0, ratio=0.500) | 0.015 |
| Chopin__Berceuse_op_57__LeungM07M | 6/8 | oracle | 0.665 | no | 2/4 | no | no | 1.000 | 1.000 | 0.578 | 0.578 | 0.578 (s=strict, ratio=0.333) | 0.235 |
| Chopin__Berceuse_op_57__LeungM07M | 6/8 | oracle_compound | 0.665 | no | 6/8 | yes | yes | 1.000 | 1.000 | 0.988 | 0.988 | 0.988 (s=1.0, ratio=1.000) | 0.693 |
| Chopin__Etudes_op_10__10__WangH02M | 12/8 | cmp_s3_55 | 0.586 | yes | 6/8 | no | no | 0.630 | 0.559 | 0.275 | 0.129 | 0.347 (s=0.5, ratio=1.000) | 0.286 |
| Chopin__Etudes_op_10__10__WangH02M | 12/8 | cmp_s3_65 | 0.586 | no | 2/4 | no | no | 0.630 | 0.559 | 0.219 | 0.105 | 0.132 (s=1.0, ratio=0.333) | 0.080 |
| Chopin__Etudes_op_10__10__WangH02M | 12/8 | sub3_s3_55 | 0.586 | yes | 3/4 | no | no | 0.477 | 0.371 | 0.165 | 0.047 | 0.261 (s=1.0, ratio=0.500) | 0.059 |
| Chopin__Etudes_op_10__10__WangH02M | 12/8 | sub3_s3_60 | 0.586 | no | 2/4 | no | no | 0.630 | 0.559 | 0.219 | 0.105 | 0.132 (s=1.0, ratio=0.333) | 0.080 |
| Chopin__Etudes_op_10__10__WangH02M | 12/8 | sub3_s3_65 | 0.586 | no | 2/4 | no | no | 0.630 | 0.559 | 0.219 | 0.105 | 0.132 (s=1.0, ratio=0.333) | 0.080 |
| Chopin__Etudes_op_10__10__WangH02M | 12/8 | oracle | 0.835 | no | 4/4 | no | no | 1.000 | 1.000 | 0.839 | 0.839 | 0.839 (s=strict, ratio=0.333) | 0.707 |
| Chopin__Etudes_op_10__10__WangH02M | 12/8 | oracle_compound | 0.835 | no | 12/8 | yes | yes | 1.000 | 1.000 | 0.919 | 0.919 | 0.919 (s=1.0, ratio=1.000) | 0.812 |
| Chopin__Scherzos__20__Kurz04M | 3/4 | cmp_s3_55 | 0.552 | yes | 9/8 | no | no | 0.459 | 0.379 | 0.341 | 0.212 | 0.333 (s=0.5, ratio=3.000) | 0.132 |
| Chopin__Scherzos__20__Kurz04M | 3/4 | cmp_s3_65 | 0.552 | no | 3/4 | yes | yes | 0.459 | 0.379 | 0.399 | 0.237 | 0.237 (s=1.0, ratio=1.000) | 0.169 |
| Chopin__Scherzos__20__Kurz04M | 3/4 | sub3_s3_55 | 0.552 | yes | 3/4 | yes | yes | 0.640 | 0.485 | 0.400 | 0.221 | 0.348 (s=0.5, ratio=2.000) | 0.196 |
| Chopin__Scherzos__20__Kurz04M | 3/4 | sub3_s3_60 | 0.552 | no | 3/4 | yes | yes | 0.459 | 0.379 | 0.399 | 0.237 | 0.237 (s=1.0, ratio=1.000) | 0.169 |
| Chopin__Scherzos__20__Kurz04M | 3/4 | sub3_s3_65 | 0.552 | no | 3/4 | yes | yes | 0.459 | 0.379 | 0.399 | 0.237 | 0.237 (s=1.0, ratio=1.000) | 0.169 |
| Chopin__Scherzos__20__Kurz04M | 3/4 | oracle | 0.611 | no | 3/4 | yes | yes | 1.000 | 1.000 | 0.895 | 0.894 | 0.894 (s=1.0, ratio=1.000) | 0.573 |
| Chopin__Scherzos__20__Kurz04M | 3/4 | oracle_compound | 0.611 | no | 3/4 | yes | yes | 1.000 | 1.000 | 0.895 | 0.894 | 0.894 (s=1.0, ratio=1.000) | 0.573 |
| Chopin__Scherzos__39__Arciglione13M | 3/4 | cmp_s3_55 | 0.573 | yes | 6/8 | no | no | 0.421 | 0.471 | 0.371 | 0.199 | 0.515 (s=0.5, ratio=2.000) | 0.028 |
| Chopin__Scherzos__39__Arciglione13M | 3/4 | cmp_s3_65 | 0.573 | no | 2/4 | no | no | 0.421 | 0.471 | 0.422 | 0.217 | 0.232 (s=2.0, ratio=0.333) | 0.043 |
| Chopin__Scherzos__39__Arciglione13M | 3/4 | sub3_s3_55 | 0.573 | yes | 3/4 | yes | yes | 0.769 | 0.647 | 0.432 | 0.358 | 0.358 (s=1.0, ratio=1.000) | 0.259 |
| Chopin__Scherzos__39__Arciglione13M | 3/4 | sub3_s3_60 | 0.573 | no | 2/4 | no | no | 0.421 | 0.471 | 0.422 | 0.217 | 0.232 (s=2.0, ratio=0.333) | 0.043 |
| Chopin__Scherzos__39__Arciglione13M | 3/4 | sub3_s3_65 | 0.573 | no | 2/4 | no | no | 0.421 | 0.471 | 0.422 | 0.217 | 0.232 (s=2.0, ratio=0.333) | 0.043 |
| Chopin__Scherzos__39__Arciglione13M | 3/4 | oracle | 0.649 | no | 3/4 | yes | yes | 1.000 | 1.000 | 0.883 | 0.883 | 0.883 (s=1.0, ratio=1.000) | 0.557 |
| Chopin__Scherzos__39__Arciglione13M | 3/4 | oracle_compound | 0.649 | no | 3/4 | yes | yes | 1.000 | 1.000 | 0.883 | 0.883 | 0.883 (s=1.0, ratio=1.000) | 0.557 |
| Schubert__Impromptu_op.90_D.899__2__Denisova11M | 3/4 | cmp_s3_55 | 0.575 | yes | 6/8 | no | no | 0.541 | 0.826 | 0.239 | 0.144 | 0.246 (s=0.5, ratio=2.000) | 0.130 |
| Schubert__Impromptu_op.90_D.899__2__Denisova11M | 3/4 | cmp_s3_65 | 0.575 | no | 2/4 | no | no | 0.541 | 0.826 | 0.237 | 0.175 | 0.175 (s=strict, ratio=0.333) | 0.041 |
| Schubert__Impromptu_op.90_D.899__2__Denisova11M | 3/4 | sub3_s3_55 | 0.575 | yes | 3/4 | yes | yes | 0.720 | 0.674 | 0.244 | 0.170 | 0.170 (s=1.0, ratio=1.000) | 0.064 |
| Schubert__Impromptu_op.90_D.899__2__Denisova11M | 3/4 | sub3_s3_60 | 0.575 | no | 2/4 | no | no | 0.541 | 0.826 | 0.237 | 0.175 | 0.175 (s=strict, ratio=0.333) | 0.041 |
| Schubert__Impromptu_op.90_D.899__2__Denisova11M | 3/4 | sub3_s3_65 | 0.575 | no | 2/4 | no | no | 0.541 | 0.826 | 0.237 | 0.175 | 0.175 (s=strict, ratio=0.333) | 0.041 |
| Schubert__Impromptu_op.90_D.899__2__Denisova11M | 3/4 | oracle | 0.702 | no | 3/4 | yes | yes | 1.000 | 1.000 | 0.751 | 0.751 | 0.751 (s=1.0, ratio=1.000) | 0.405 |
| Schubert__Impromptu_op.90_D.899__2__Denisova11M | 3/4 | oracle_compound | 0.702 | no | 3/4 | yes | yes | 1.000 | 1.000 | 0.751 | 0.751 | 0.751 (s=1.0, ratio=1.000) | 0.405 |
| Schubert__Piano_Sonatas__894-2_no_repeat__Lee10M | 3/8 | cmp_s3_55 | 0.438 | no | 3/4 | no | yes | 0.916 | 0.918 | 0.936 | 0.910 | 0.910 (s=2.0, ratio=1.000) | 0.825 |
| Schubert__Piano_Sonatas__894-2_no_repeat__Lee10M | 3/8 | cmp_s3_65 | 0.438 | no | 3/4 | no | yes | 0.916 | 0.918 | 0.936 | 0.910 | 0.910 (s=2.0, ratio=1.000) | 0.825 |
| Schubert__Piano_Sonatas__894-2_no_repeat__Lee10M | 3/8 | sub3_s3_55 | 0.438 | no | 3/4 | no | yes | 0.916 | 0.918 | 0.936 | 0.910 | 0.910 (s=2.0, ratio=1.000) | 0.825 |
| Schubert__Piano_Sonatas__894-2_no_repeat__Lee10M | 3/8 | sub3_s3_60 | 0.438 | no | 3/4 | no | yes | 0.916 | 0.918 | 0.936 | 0.910 | 0.910 (s=2.0, ratio=1.000) | 0.825 |
| Schubert__Piano_Sonatas__894-2_no_repeat__Lee10M | 3/8 | sub3_s3_65 | 0.438 | no | 3/4 | no | yes | 0.916 | 0.918 | 0.936 | 0.910 | 0.910 (s=2.0, ratio=1.000) | 0.825 |
| Schubert__Piano_Sonatas__894-2_no_repeat__Lee10M | 3/8 | oracle | 0.408 | no | 3/4 | no | yes | 1.000 | 1.000 | 0.994 | 0.994 | 0.994 (s=2.0, ratio=1.000) | 0.861 |
| Schubert__Piano_Sonatas__894-2_no_repeat__Lee10M | 3/8 | oracle_compound | 0.408 | no | 3/4 | no | yes | 1.000 | 1.000 | 0.994 | 0.994 | 0.994 (s=2.0, ratio=1.000) | 0.861 |

## Pieces on which the chosen default fired (tier gt)

| piece | reference | S3 | written |
|---|---|---|---|
| Schubert__Piano_Sonatas__664-1__BuiJL06M | 4/4 | 0.698 | 12/8 |
| Beethoven__Piano_Sonatas__23-1__Duepree05M | 12/8 | 0.619 | 12/8 |

## S3 of every test piece (default beats)

| piece | reference | S3 |
|---|---|---|
| Beethoven__Piano_Sonatas__10-1__Hou02M | 2/4 | 0.382 |
| Chopin__Etudes_op_10__12__Bult-ItoS04M | 4/4 | 0.519 |
| Liszt__Transcendental_Etudes__10__CaoJ03M | 2/4 | 0.542 |
| Rachmaninoff__Preludes_op_23__6__Nikiforov14M | 4/4 | 0.506 |
| Schubert__Piano_Sonatas__664-1__BuiJL06M | 4/4 | 0.698 |
| Beethoven__Piano_Sonatas__23-1__Duepree05M | 12/8 | 0.619 |
| Beethoven__Piano_Sonatas__31-1__ADIG05M | 3/4 | 0.307 |
| Chopin__Ballades__2__Denisova17M | 6/8 | 0.555 |
| Chopin__Berceuse_op_57__LeungM07M | 6/8 | 0.545 |
| Chopin__Etudes_op_10__10__WangH02M | 12/8 | 0.582 |
| Chopin__Scherzos__20__Kurz04M | 3/4 | 0.550 |
| Chopin__Scherzos__39__Arciglione13M | 3/4 | 0.561 |
| Schubert__Impromptu_op.90_D.899__2__Denisova11M | 3/4 | 0.580 |
| Schubert__Piano_Sonatas__894-2_no_repeat__Lee10M | 3/8 | 0.456 |

## Checks (0 problems) and MuseScore loads per dataset, tier and method

| tier | dataset | method | 0 check problems | MuseScore loads | outputs |
|---|---|---|---|---|---|
| gt | asap5 | fixed | 5 | 5 | 5 |
| gt | asap5 | musescore | 5 | 5 | 5 |
| gt | asap5 | oracle_compound | 5 | 5 | 5 |
| gt | asap5 | cmp_off | 5 | 5 | 5 |
| gt | asap5 | ours_default | 5 | 5 | 5 |
| gt | asap5 | cmp_s3_55 | 5 | 5 | 5 |
| gt | asap5 | cmp_s3_60 | 5 | 5 | 5 |
| gt | asap5 | cmp_s3_65 | 5 | 5 | 5 |
| gt | asap5 | sub3_s3_55 | 5 | 5 | 5 |
| gt | asap5 | sub3_s3_60 | 5 | 5 | 5 |
| gt | asap5 | sub3_s3_65 | 5 | 5 | 5 |
| gt | asap5 | oracle | 5 | 5 | 5 |
| gt | asap_test2 | fixed | 9 | 9 | 9 |
| gt | asap_test2 | musescore | 9 | 9 | 9 |
| gt | asap_test2 | oracle_compound | 9 | 9 | 9 |
| gt | asap_test2 | cmp_off | 9 | 9 | 9 |
| gt | asap_test2 | ours_default | 9 | 9 | 9 |
| gt | asap_test2 | cmp_s3_55 | 9 | 9 | 9 |
| gt | asap_test2 | cmp_s3_60 | 9 | 9 | 9 |
| gt | asap_test2 | cmp_s3_65 | 9 | 9 | 9 |
| gt | asap_test2 | sub3_s3_55 | 9 | 9 | 9 |
| gt | asap_test2 | sub3_s3_60 | 9 | 9 | 9 |
| gt | asap_test2 | sub3_s3_65 | 9 | 9 | 9 |
| gt | asap_test2 | oracle | 9 | 9 | 9 |
| transkun | asap5 | fixed | 5 | 5 | 5 |
| transkun | asap5 | musescore | 5 | 5 | 5 |
| transkun | asap5 | oracle_compound | 5 | 5 | 5 |
| transkun | asap5 | cmp_off | 5 | 5 | 5 |
| transkun | asap5 | ours_default | 5 | 5 | 5 |
| transkun | asap5 | cmp_s3_55 | 5 | 5 | 5 |
| transkun | asap5 | cmp_s3_60 | 5 | 5 | 5 |
| transkun | asap5 | cmp_s3_65 | 5 | 5 | 5 |
| transkun | asap5 | sub3_s3_55 | 5 | 5 | 5 |
| transkun | asap5 | sub3_s3_60 | 5 | 5 | 5 |
| transkun | asap5 | sub3_s3_65 | 5 | 5 | 5 |
| transkun | asap5 | oracle | 5 | 5 | 5 |
| transkun | asap_test2 | fixed | 9 | 9 | 9 |
| transkun | asap_test2 | musescore | 9 | 9 | 9 |
| transkun | asap_test2 | oracle_compound | 9 | 9 | 9 |
| transkun | asap_test2 | cmp_off | 9 | 9 | 9 |
| transkun | asap_test2 | ours_default | 9 | 9 | 9 |
| transkun | asap_test2 | cmp_s3_55 | 9 | 9 | 9 |
| transkun | asap_test2 | cmp_s3_60 | 9 | 9 | 9 |
| transkun | asap_test2 | cmp_s3_65 | 9 | 9 | 9 |
| transkun | asap_test2 | sub3_s3_55 | 9 | 9 | 9 |
| transkun | asap_test2 | sub3_s3_60 | 9 | 9 | 9 |
| transkun | asap_test2 | sub3_s3_65 | 9 | 9 | 9 |
| transkun | asap_test2 | oracle | 9 | 9 | 9 |

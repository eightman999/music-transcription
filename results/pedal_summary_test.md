# 9a: sustain pedal, test sets (one run after the choice was committed)

Test = asap5, asap_test2 (14 pieces), scope all, both tiers. Chosen on the development sets: `pd_key_single`. These test sets were already used once for earlier choices (stages 5, 6 and 7c); the rule and the choice were fixed before this run and are not revised. Rows other than `pd_key_single` and the chosen variant are labelled 参考 (選択には不使用).

## Tier gt: means over all 14 pieces

| variant | notevalue_acc | notevalue_acc_long | link P | link R | link F1 | voice 2 share | rests/100 | ties/100 | subbeat | barpos | checks ok | MuseScore ok |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| pd_key_single | 0.340 | 0.238 | 0.599 | 0.665 | 0.626 | 0.000 | 3.67 | 10.00 | 0.513 | 0.373 | 14/14 | 14/14 |
| pd_key_sustain3 (参考 (選択には不使用)) | 0.318 | 0.263 | 0.576 | 0.618 | 0.591 | 0.101 | 10.81 | 15.42 | 0.513 | 0.373 | 14/14 | 14/14 |
| pd_key_sustain6 (参考 (選択には不使用)) | 0.329 | 0.255 | 0.594 | 0.645 | 0.613 | 0.062 | 8.05 | 13.46 | 0.513 | 0.373 | 14/14 | 14/14 |
| pd_pedal_single (参考 (選択には不使用)) | 0.338 | 0.246 | 0.601 | 0.667 | 0.628 | 0.000 | 1.69 | 11.57 | 0.513 | 0.373 | 14/14 | 14/14 |
| pd_pedal_sustain3 (参考 (選択には不使用)) | 0.248 | 0.254 | 0.431 | 0.448 | 0.436 | 0.472 | 7.73 | 33.37 | 0.513 | 0.373 | 14/14 | 14/14 |
| pd_pedal_sustain6 (参考 (選択には不使用)) | 0.274 | 0.269 | 0.476 | 0.499 | 0.484 | 0.412 | 7.64 | 29.78 | 0.513 | 0.373 | 14/14 | 14/14 |
| pd_pedal_outer_single (参考 (選択には不使用)) | 0.337 | 0.246 | 0.600 | 0.666 | 0.627 | 0.000 | 1.71 | 11.54 | 0.513 | 0.373 | 14/14 | 14/14 |
| pd_pedal_outer_sustain3 (参考 (選択には不使用)) | 0.254 | 0.259 | 0.458 | 0.468 | 0.460 | 0.461 | 7.66 | 30.11 | 0.513 | 0.373 | 14/14 | 14/14 |
| pd_pedal_outer_sustain6 (参考 (選択には不使用)) | 0.278 | 0.271 | 0.498 | 0.516 | 0.503 | 0.400 | 7.51 | 26.80 | 0.513 | 0.373 | 14/14 | 14/14 |
| ours_default (参考 (選択には不使用)) | 0.340 | 0.238 | 0.599 | 0.665 | 0.626 | 0.000 | 3.67 | 10.00 | 0.513 | 0.373 | 14/14 | 14/14 |

### asap5 (5 pieces)

| variant | notevalue_acc | notevalue_acc_long | link P | link R | link F1 | voice 2 share | rests/100 | ties/100 | subbeat | barpos | checks ok | MuseScore ok |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| pd_key_single | 0.507 | 0.256 | 0.573 | 0.622 | 0.595 | 0.000 | 3.45 | 11.56 | 0.597 | 0.485 | 5/5 | 5/5 |

### asap_test2 (9 pieces)

| variant | notevalue_acc | notevalue_acc_long | link P | link R | link F1 | voice 2 share | rests/100 | ties/100 | subbeat | barpos | checks ok | MuseScore ok |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| pd_key_single | 0.247 | 0.229 | 0.613 | 0.689 | 0.643 | 0.000 | 3.74 | 9.43 | 0.466 | 0.310 | 9/9 | 9/9 |

### Per piece notevalue_acc, tier gt

| piece | pd_key_single |
|---|---|
| asap5/Beethoven__Piano_Sonatas__10-1__Hou02M | 0.606 |
| asap5/Chopin__Etudes_op_10__12__Bult-ItoS04M | 0.721 |
| asap5/Liszt__Transcendental_Etudes__10__CaoJ03M | 0.139 |
| asap5/Rachmaninoff__Preludes_op_23__6__Nikiforov14 | 0.567 |
| asap5/Schubert__Piano_Sonatas__664-1__BuiJL06M | 0.501 |
| asap_test2/Beethoven__Piano_Sonatas__23-1__Duepree05M | 0.601 |
| asap_test2/Beethoven__Piano_Sonatas__31-1__ADIG05M | 0.377 |
| asap_test2/Chopin__Ballades__2__Denisova17M | 0.068 |
| asap_test2/Chopin__Berceuse_op_57__LeungM07M | 0.018 |
| asap_test2/Chopin__Etudes_op_10__10__WangH02M | 0.089 |
| asap_test2/Chopin__Scherzos__20__Kurz04M | 0.165 |
| asap_test2/Chopin__Scherzos__39__Arciglione13M | 0.040 |
| asap_test2/Schubert__Impromptu_op.90_D.899__2__Denisova | 0.039 |
| asap_test2/Schubert__Piano_Sonatas__894-2_no_repeat__Le | 0.825 |

### 参考 (選択には不使用): per piece notevalue_acc of all variants

| piece | pd_key_single | pd_key_sustain3 | pd_key_sustain6 | pd_pedal_single | pd_pedal_sustain3 | pd_pedal_sustain6 | pd_pedal_outer_single | pd_pedal_outer_sustain3 | pd_pedal_outer_sustain6 | ours_default |
|---|---|---|---|---|---|---|---|---|---|---|
| asap5/Beethoven__Piano_Sonatas__10-1__Hou02M | 0.606 | 0.469 | 0.535 | 0.603 | 0.448 | 0.521 | 0.603 | 0.453 | 0.522 | 0.606 |
| asap5/Chopin__Etudes_op_10__12__Bult-ItoS04M | 0.721 | 0.714 | 0.722 | 0.721 | 0.504 | 0.589 | 0.716 | 0.509 | 0.589 | 0.721 |
| asap5/Liszt__Transcendental_Etudes__10__CaoJ03M | 0.139 | 0.140 | 0.139 | 0.142 | 0.107 | 0.117 | 0.140 | 0.127 | 0.129 | 0.139 |
| asap5/Rachmaninoff__Preludes_op_23__6__Nikiforov14 | 0.567 | 0.562 | 0.572 | 0.564 | 0.375 | 0.391 | 0.564 | 0.379 | 0.401 | 0.567 |
| asap5/Schubert__Piano_Sonatas__664-1__BuiJL06M | 0.501 | 0.496 | 0.497 | 0.505 | 0.390 | 0.407 | 0.505 | 0.401 | 0.418 | 0.501 |
| asap_test2/Beethoven__Piano_Sonatas__23-1__Duepree05M | 0.601 | 0.589 | 0.597 | 0.601 | 0.437 | 0.528 | 0.601 | 0.443 | 0.531 | 0.601 |
| asap_test2/Beethoven__Piano_Sonatas__31-1__ADIG05M | 0.377 | 0.373 | 0.379 | 0.355 | 0.279 | 0.309 | 0.355 | 0.279 | 0.308 | 0.377 |
| asap_test2/Chopin__Ballades__2__Denisova17M | 0.068 | 0.078 | 0.075 | 0.067 | 0.049 | 0.055 | 0.067 | 0.058 | 0.066 | 0.068 |
| asap_test2/Chopin__Berceuse_op_57__LeungM07M | 0.018 | 0.010 | 0.011 | 0.014 | 0.003 | 0.003 | 0.014 | 0.003 | 0.003 | 0.018 |
| asap_test2/Chopin__Etudes_op_10__10__WangH02M | 0.089 | 0.090 | 0.090 | 0.089 | 0.063 | 0.064 | 0.089 | 0.063 | 0.063 | 0.089 |
| asap_test2/Chopin__Scherzos__20__Kurz04M | 0.165 | 0.132 | 0.150 | 0.166 | 0.123 | 0.100 | 0.166 | 0.114 | 0.094 | 0.165 |
| asap_test2/Chopin__Scherzos__39__Arciglione13M | 0.040 | 0.044 | 0.042 | 0.040 | 0.091 | 0.067 | 0.040 | 0.075 | 0.059 | 0.040 |
| asap_test2/Schubert__Impromptu_op.90_D.899__2__Denisova | 0.039 | 0.046 | 0.043 | 0.039 | 0.066 | 0.062 | 0.039 | 0.061 | 0.060 | 0.039 |
| asap_test2/Schubert__Piano_Sonatas__894-2_no_repeat__Le | 0.825 | 0.706 | 0.760 | 0.825 | 0.540 | 0.627 | 0.825 | 0.587 | 0.653 | 0.825 |

## Tier transkun: means over all 14 pieces

| variant | notevalue_acc | notevalue_acc_long | link P | link R | link F1 | voice 2 share | rests/100 | ties/100 | subbeat | barpos | checks ok | MuseScore ok |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| pd_key_single | 0.341 | 0.244 | 0.606 | 0.676 | 0.635 | 0.000 | 3.71 | 10.21 | 0.513 | 0.373 | 14/14 | 14/14 |
| pd_key_sustain3 (参考 (選択には不使用)) | 0.322 | 0.255 | 0.591 | 0.639 | 0.610 | 0.088 | 10.10 | 14.87 | 0.513 | 0.373 | 14/14 | 14/14 |
| pd_key_sustain6 (参考 (選択には不使用)) | 0.331 | 0.262 | 0.602 | 0.658 | 0.624 | 0.054 | 7.72 | 13.27 | 0.513 | 0.373 | 14/14 | 14/14 |
| pd_pedal_single (参考 (選択には不使用)) | 0.341 | 0.254 | 0.607 | 0.678 | 0.636 | 0.000 | 1.70 | 11.83 | 0.514 | 0.373 | 14/14 | 14/14 |
| pd_pedal_sustain3 (参考 (選択には不使用)) | 0.251 | 0.258 | 0.431 | 0.452 | 0.438 | 0.477 | 7.85 | 34.30 | 0.514 | 0.373 | 14/14 | 14/14 |
| pd_pedal_sustain6 (参考 (選択には不使用)) | 0.275 | 0.272 | 0.475 | 0.500 | 0.483 | 0.421 | 7.77 | 30.65 | 0.514 | 0.373 | 14/14 | 14/14 |
| pd_pedal_outer_single (参考 (選択には不使用)) | 0.340 | 0.254 | 0.607 | 0.677 | 0.635 | 0.000 | 1.77 | 11.76 | 0.513 | 0.373 | 14/14 | 14/14 |
| pd_pedal_outer_sustain3 (参考 (選択には不使用)) | 0.258 | 0.258 | 0.462 | 0.472 | 0.464 | 0.468 | 7.89 | 30.66 | 0.513 | 0.373 | 14/14 | 14/14 |
| pd_pedal_outer_sustain6 (参考 (選択には不使用)) | 0.281 | 0.271 | 0.498 | 0.516 | 0.504 | 0.410 | 7.72 | 27.49 | 0.513 | 0.373 | 14/14 | 14/14 |
| ours_default (参考 (選択には不使用)) | 0.341 | 0.244 | 0.606 | 0.676 | 0.635 | 0.000 | 3.71 | 10.21 | 0.513 | 0.373 | 14/14 | 14/14 |

### asap5 (5 pieces)

| variant | notevalue_acc | notevalue_acc_long | link P | link R | link F1 | voice 2 share | rests/100 | ties/100 | subbeat | barpos | checks ok | MuseScore ok |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| pd_key_single | 0.511 | 0.265 | 0.581 | 0.638 | 0.606 | 0.000 | 3.71 | 11.57 | 0.597 | 0.485 | 5/5 | 5/5 |

### asap_test2 (9 pieces)

| variant | notevalue_acc | notevalue_acc_long | link P | link R | link F1 | voice 2 share | rests/100 | ties/100 | subbeat | barpos | checks ok | MuseScore ok |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| pd_key_single | 0.247 | 0.232 | 0.620 | 0.698 | 0.651 | 0.000 | 3.70 | 9.71 | 0.466 | 0.310 | 9/9 | 9/9 |

### Per piece notevalue_acc, tier transkun

| piece | pd_key_single |
|---|---|
| asap5/Beethoven__Piano_Sonatas__10-1__Hou02M | 0.606 |
| asap5/Chopin__Etudes_op_10__12__Bult-ItoS04M | 0.728 |
| asap5/Liszt__Transcendental_Etudes__10__CaoJ03M | 0.138 |
| asap5/Rachmaninoff__Preludes_op_23__6__Nikiforov14 | 0.580 |
| asap5/Schubert__Piano_Sonatas__664-1__BuiJL06M | 0.504 |
| asap_test2/Beethoven__Piano_Sonatas__23-1__Duepree05M | 0.609 |
| asap_test2/Beethoven__Piano_Sonatas__31-1__ADIG05M | 0.364 |
| asap_test2/Chopin__Ballades__2__Denisova17M | 0.073 |
| asap_test2/Chopin__Berceuse_op_57__LeungM07M | 0.015 |
| asap_test2/Chopin__Etudes_op_10__10__WangH02M | 0.080 |
| asap_test2/Chopin__Scherzos__20__Kurz04M | 0.169 |
| asap_test2/Chopin__Scherzos__39__Arciglione13M | 0.043 |
| asap_test2/Schubert__Impromptu_op.90_D.899__2__Denisova | 0.041 |
| asap_test2/Schubert__Piano_Sonatas__894-2_no_repeat__Le | 0.825 |

### 参考 (選択には不使用): per piece notevalue_acc of all variants

| piece | pd_key_single | pd_key_sustain3 | pd_key_sustain6 | pd_pedal_single | pd_pedal_sustain3 | pd_pedal_sustain6 | pd_pedal_outer_single | pd_pedal_outer_sustain3 | pd_pedal_outer_sustain6 | ours_default |
|---|---|---|---|---|---|---|---|---|---|---|
| asap5/Beethoven__Piano_Sonatas__10-1__Hou02M | 0.606 | 0.483 | 0.534 | 0.604 | 0.457 | 0.514 | 0.604 | 0.462 | 0.516 | 0.606 |
| asap5/Chopin__Etudes_op_10__12__Bult-ItoS04M | 0.728 | 0.727 | 0.730 | 0.731 | 0.509 | 0.596 | 0.725 | 0.512 | 0.594 | 0.728 |
| asap5/Liszt__Transcendental_Etudes__10__CaoJ03M | 0.138 | 0.138 | 0.138 | 0.141 | 0.110 | 0.117 | 0.140 | 0.126 | 0.129 | 0.138 |
| asap5/Rachmaninoff__Preludes_op_23__6__Nikiforov14 | 0.580 | 0.578 | 0.593 | 0.575 | 0.374 | 0.392 | 0.575 | 0.380 | 0.412 | 0.580 |
| asap5/Schubert__Piano_Sonatas__664-1__BuiJL06M | 0.504 | 0.494 | 0.497 | 0.515 | 0.400 | 0.414 | 0.515 | 0.418 | 0.433 | 0.504 |
| asap_test2/Beethoven__Piano_Sonatas__23-1__Duepree05M | 0.609 | 0.607 | 0.611 | 0.608 | 0.437 | 0.530 | 0.608 | 0.442 | 0.537 | 0.609 |
| asap_test2/Beethoven__Piano_Sonatas__31-1__ADIG05M | 0.364 | 0.350 | 0.349 | 0.354 | 0.278 | 0.313 | 0.354 | 0.275 | 0.311 | 0.364 |
| asap_test2/Chopin__Ballades__2__Denisova17M | 0.073 | 0.080 | 0.076 | 0.072 | 0.051 | 0.059 | 0.072 | 0.061 | 0.063 | 0.073 |
| asap_test2/Chopin__Berceuse_op_57__LeungM07M | 0.015 | 0.006 | 0.013 | 0.015 | 0.003 | 0.003 | 0.015 | 0.005 | 0.005 | 0.015 |
| asap_test2/Chopin__Etudes_op_10__10__WangH02M | 0.080 | 0.080 | 0.080 | 0.080 | 0.054 | 0.055 | 0.080 | 0.052 | 0.054 | 0.080 |
| asap_test2/Chopin__Scherzos__20__Kurz04M | 0.169 | 0.149 | 0.159 | 0.168 | 0.131 | 0.103 | 0.169 | 0.125 | 0.096 | 0.169 |
| asap_test2/Chopin__Scherzos__39__Arciglione13M | 0.043 | 0.044 | 0.042 | 0.043 | 0.093 | 0.068 | 0.043 | 0.080 | 0.061 | 0.043 |
| asap_test2/Schubert__Impromptu_op.90_D.899__2__Denisova | 0.041 | 0.050 | 0.045 | 0.040 | 0.068 | 0.064 | 0.040 | 0.068 | 0.064 | 0.041 |
| asap_test2/Schubert__Piano_Sonatas__894-2_no_repeat__Le | 0.825 | 0.728 | 0.769 | 0.825 | 0.544 | 0.620 | 0.825 | 0.604 | 0.655 | 0.825 |


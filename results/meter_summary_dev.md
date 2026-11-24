# Stage 7c: automatic compound decision, development sets (asap_dev + asap_dev2, tier gt, scope all)

20 pieces is a small sample, and the thresholds 0.55 / 0.60 / 0.65 sit in a gap of the diagnosis table (0.50 to 0.57) that was read from these same pieces. `asap_dev2` is a MAESTRO train/validation recording set (`detector_leak`): the transkun tier is optimistic there (the choice uses tier gt only; transkun is used for the check / load condition). Variants: default hybrid beats; `cmp_off` = the default before this stage, `cmp_s3_<thr>` = compound=auto at that threshold; `sub3_*` (reference only, not in the choice) subdivide the beat instead; `oracle` / `oracle_compound` annotated beats. bar-pos equiv = relaxed bar position (`metrics.barpos_equiv`; s = scale, ratio = estimate bar / scaled reference bar).

## Decision

**chosen: `cmp_s3_60`** (compound=auto, threshold 0.6)

| variant | mean barpos_acc | gain vs cmp_off | mean subbeat_acc | fires on | cond 1 (> 0.01) | cond 2 (subbeat) | cond 3 (identical when not fired: different/compared) | cond 4 (checks + MuseScore: ok/outputs) | passes |
|---|---|---|---|---|---|---|---|---|---|
| cmp_off | 0.403 | - | 0.575 | 0 | | | | | |
| cmp_s3_55 | 0.433 | +0.0296 | 0.627 | 11 | pass | pass (+0.0515) | pass (0/9) | pass (40/40) | yes |
| cmp_s3_60 | 0.431 | +0.0273 | 0.620 | 10 | pass | pass (+0.0450) | pass (0/10) | pass (40/40) | yes |
| cmp_s3_65 | 0.421 | +0.0180 | 0.611 | 5 | pass | pass (+0.0361) | pass (0/15) | pass (40/40) | yes |

Ranking by mean barpos_acc: cmp_s3_55 0.433, cmp_s3_60 0.431, cmp_s3_65 0.421, cmp_off 0.403.

## Pieces improved / worsened by more than 0.02 in barpos_acc against cmp_off

| variant | improved | worsened |
|---|---|---|
| cmp_s3_55 | 6 | 1 |
| cmp_s3_60 | 5 | 1 |
| cmp_s3_65 | 4 | 0 |

## Means (tier gt)

### Means: all 20 (20 pieces)

| subset | pieces | time signature | beat_f1 | downbeat_f1 | subbeat_acc | barpos_acc | barpos_equiv | notevalue_acc |
|---|---|---|---|---|---|---|---|---|
| cmp_off | n=20 | ts_exact 8, ts_equiv 8 | 0.693 | 0.564 | 0.575 | 0.403 | 0.432 | 0.379 |
| cmp_s3_55 | n=20 | ts_exact 10, ts_equiv 10 | 0.693 | 0.564 | 0.627 | 0.433 | 0.542 | 0.469 |
| cmp_s3_60 | n=20 | ts_exact 10, ts_equiv 10 | 0.693 | 0.564 | 0.620 | 0.431 | 0.552 | 0.463 |
| cmp_s3_65 | n=20 | ts_exact 10, ts_equiv 10 | 0.693 | 0.564 | 0.611 | 0.421 | 0.510 | 0.450 |
| sub3_s3_55 (参考) | n=20 | ts_exact 12, ts_equiv 12 | 0.616 | 0.546 | 0.525 | 0.380 | 0.495 | 0.340 |
| sub3_s3_60 (参考) | n=20 | ts_exact 12, ts_equiv 12 | 0.626 | 0.558 | 0.528 | 0.381 | 0.502 | 0.340 |
| sub3_s3_65 (参考) | n=20 | ts_exact 9, ts_equiv 9 | 0.642 | 0.547 | 0.544 | 0.377 | 0.486 | 0.355 |
| oracle (参考) | n=20 | ts_exact 13, ts_equiv 14 | 1.000 | 1.000 | 0.831 | 0.831 | 0.831 | 0.548 |
| oracle_compound (参考) | n=20 | ts_exact 19, ts_equiv 20 | 1.000 | 1.000 | 0.935 | 0.934 | 0.935 | 0.663 |

### Means: asap_dev (10 pieces)

| subset | pieces | time signature | beat_f1 | downbeat_f1 | subbeat_acc | barpos_acc | barpos_equiv | notevalue_acc |
|---|---|---|---|---|---|---|---|---|
| cmp_off | n=10 | ts_exact 6, ts_equiv 6 | 0.742 | 0.627 | 0.676 | 0.527 | 0.553 | 0.529 |
| cmp_s3_55 | n=10 | ts_exact 7, ts_equiv 7 | 0.742 | 0.627 | 0.677 | 0.528 | 0.598 | 0.543 |
| cmp_s3_60 | n=10 | ts_exact 7, ts_equiv 7 | 0.742 | 0.627 | 0.677 | 0.528 | 0.598 | 0.543 |
| cmp_s3_65 | n=10 | ts_exact 7, ts_equiv 7 | 0.742 | 0.627 | 0.677 | 0.528 | 0.598 | 0.543 |
| sub3_s3_55 (参考) | n=10 | ts_exact 7, ts_equiv 7 | 0.755 | 0.643 | 0.687 | 0.544 | 0.585 | 0.544 |
| sub3_s3_60 (参考) | n=10 | ts_exact 7, ts_equiv 7 | 0.755 | 0.643 | 0.687 | 0.544 | 0.585 | 0.544 |
| sub3_s3_65 (参考) | n=10 | ts_exact 7, ts_equiv 7 | 0.755 | 0.643 | 0.687 | 0.544 | 0.585 | 0.544 |
| oracle (参考) | n=10 | ts_exact 8, ts_equiv 9 | 1.000 | 1.000 | 0.939 | 0.939 | 0.939 | 0.693 |
| oracle_compound (参考) | n=10 | ts_exact 9, ts_equiv 10 | 1.000 | 1.000 | 0.953 | 0.953 | 0.953 | 0.708 |

### Means: asap_dev2 (10 pieces)

| subset | pieces | time signature | beat_f1 | downbeat_f1 | subbeat_acc | barpos_acc | barpos_equiv | notevalue_acc |
|---|---|---|---|---|---|---|---|---|
| cmp_off | n=10 | ts_exact 2, ts_equiv 2 | 0.643 | 0.500 | 0.474 | 0.280 | 0.311 | 0.229 |
| cmp_s3_55 | n=10 | ts_exact 3, ts_equiv 3 | 0.643 | 0.500 | 0.576 | 0.338 | 0.486 | 0.395 |
| cmp_s3_60 | n=10 | ts_exact 3, ts_equiv 3 | 0.643 | 0.500 | 0.563 | 0.334 | 0.507 | 0.384 |
| cmp_s3_65 | n=10 | ts_exact 3, ts_equiv 3 | 0.643 | 0.500 | 0.545 | 0.315 | 0.423 | 0.356 |
| sub3_s3_55 (参考) | n=10 | ts_exact 5, ts_equiv 5 | 0.477 | 0.449 | 0.363 | 0.215 | 0.406 | 0.137 |
| sub3_s3_60 (参考) | n=10 | ts_exact 5, ts_equiv 5 | 0.497 | 0.474 | 0.368 | 0.218 | 0.419 | 0.137 |
| sub3_s3_65 (参考) | n=10 | ts_exact 2, ts_equiv 2 | 0.530 | 0.452 | 0.402 | 0.209 | 0.387 | 0.166 |
| oracle (参考) | n=10 | ts_exact 5, ts_equiv 5 | 1.000 | 1.000 | 0.723 | 0.722 | 0.723 | 0.404 |
| oracle_compound (参考) | n=10 | ts_exact 10, ts_equiv 10 | 1.000 | 1.000 | 0.916 | 0.915 | 0.916 | 0.618 |

### Means: annotated compound (6 pieces)

| subset | pieces | time signature | beat_f1 | downbeat_f1 | subbeat_acc | barpos_acc | barpos_equiv | notevalue_acc |
|---|---|---|---|---|---|---|---|---|
| cmp_off | n=6 | ts_exact 0, ts_equiv 0 | 0.665 | 0.535 | 0.429 | 0.278 | 0.321 | 0.174 |
| cmp_s3_55 | n=6 | ts_exact 3, ts_equiv 3 | 0.665 | 0.535 | 0.614 | 0.384 | 0.513 | 0.503 |
| cmp_s3_60 | n=6 | ts_exact 3, ts_equiv 3 | 0.665 | 0.535 | 0.592 | 0.377 | 0.549 | 0.484 |
| cmp_s3_65 | n=6 | ts_exact 2, ts_equiv 2 | 0.665 | 0.535 | 0.552 | 0.340 | 0.512 | 0.412 |
| sub3_s3_55 (参考) | n=6 | ts_exact 0, ts_equiv 0 | 0.368 | 0.377 | 0.260 | 0.107 | 0.438 | 0.013 |
| sub3_s3_60 (参考) | n=6 | ts_exact 0, ts_equiv 0 | 0.402 | 0.418 | 0.269 | 0.111 | 0.460 | 0.013 |
| sub3_s3_65 (参考) | n=6 | ts_exact 0, ts_equiv 0 | 0.449 | 0.445 | 0.289 | 0.141 | 0.452 | 0.027 |
| oracle (参考) | n=6 | ts_exact 0, ts_equiv 0 | 1.000 | 1.000 | 0.614 | 0.614 | 0.614 | 0.279 |
| oracle_compound (参考) | n=6 | ts_exact 6, ts_equiv 6 | 1.000 | 1.000 | 0.960 | 0.960 | 0.960 | 0.661 |

### Means: simple (14 pieces)

| subset | pieces | time signature | beat_f1 | downbeat_f1 | subbeat_acc | barpos_acc | barpos_equiv | notevalue_acc |
|---|---|---|---|---|---|---|---|---|
| cmp_off | n=14 | ts_exact 8, ts_equiv 8 | 0.704 | 0.576 | 0.638 | 0.457 | 0.480 | 0.468 |
| cmp_s3_55 | n=14 | ts_exact 7, ts_equiv 7 | 0.704 | 0.576 | 0.632 | 0.454 | 0.554 | 0.454 |
| cmp_s3_60 | n=14 | ts_exact 7, ts_equiv 7 | 0.704 | 0.576 | 0.632 | 0.454 | 0.554 | 0.454 |
| cmp_s3_65 | n=14 | ts_exact 8, ts_equiv 8 | 0.704 | 0.576 | 0.637 | 0.456 | 0.509 | 0.466 |
| sub3_s3_55 (参考) | n=14 | ts_exact 12, ts_equiv 12 | 0.722 | 0.618 | 0.638 | 0.497 | 0.519 | 0.481 |
| sub3_s3_60 (参考) | n=14 | ts_exact 12, ts_equiv 12 | 0.722 | 0.618 | 0.638 | 0.497 | 0.519 | 0.481 |
| sub3_s3_65 (参考) | n=14 | ts_exact 9, ts_equiv 9 | 0.725 | 0.591 | 0.654 | 0.477 | 0.500 | 0.496 |
| oracle (参考) | n=14 | ts_exact 13, ts_equiv 14 | 1.000 | 1.000 | 0.924 | 0.923 | 0.924 | 0.664 |
| oracle_compound (参考) | n=14 | ts_exact 13, ts_equiv 14 | 1.000 | 1.000 | 0.924 | 0.923 | 0.924 | 0.664 |

### Means over the pieces a variant fires on / does not fire on

| variant | subset | pieces | beat_f1 | downbeat_f1 | subbeat_acc | barpos_acc | barpos_equiv | notevalue_acc |
|---|---|---|---|---|---|---|---|---|
| cmp_s3_55 | fired | 11 | 0.599 | 0.470 | 0.528 | 0.294 | 0.468 | 0.356 |
| (cmp_off on the same pieces) | | 11 | 0.599 | 0.470 | 0.434 | 0.240 | 0.269 | 0.193 |
| cmp_s3_55 | not_fired | 9 | 0.807 | 0.679 | 0.748 | 0.603 | 0.632 | 0.607 |
| cmp_s3_60 | fired | 10 | 0.615 | 0.463 | 0.546 | 0.307 | 0.499 | 0.380 |
| (cmp_off on the same pieces) | | 10 | 0.615 | 0.463 | 0.456 | 0.253 | 0.258 | 0.212 |
| cmp_s3_60 | not_fired | 10 | 0.770 | 0.665 | 0.694 | 0.554 | 0.606 | 0.546 |
| cmp_s3_65 | fired | 5 | 0.669 | 0.505 | 0.620 | 0.361 | 0.601 | 0.482 |
| (cmp_off on the same pieces) | | 5 | 0.669 | 0.505 | 0.475 | 0.289 | 0.290 | 0.201 |
| cmp_s3_65 | not_fired | 15 | 0.701 | 0.583 | 0.608 | 0.442 | 0.480 | 0.439 |

## Per piece, the four cmp variants (tier gt)

| Piece | reference | Method | S3 | fired | written | ts_exact | ts_equiv | beat F1 | downbeat F1 | sub-beat | bar-pos | bar-pos equiv | notevalue |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | 3/8 | cmp_off | 0.342 | no | 2/4 | no | no | 0.863 | 0.346 | 0.860 | 0.292 | 0.292 | 0.616 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | 3/8 | cmp_s3_55 | 0.342 | no | 2/4 | no | no | 0.863 | 0.346 | 0.860 | 0.292 | 0.292 | 0.616 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | 3/8 | cmp_s3_60 | 0.342 | no | 2/4 | no | no | 0.863 | 0.346 | 0.860 | 0.292 | 0.292 | 0.616 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | 3/8 | cmp_s3_65 | 0.342 | no | 2/4 | no | no | 0.863 | 0.346 | 0.860 | 0.292 | 0.292 | 0.616 |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | 2/4 | cmp_off | 0.295 | no | 2/4 | yes | yes | 0.943 | 0.944 | 0.901 | 0.896 | 0.896 (s=1.0, ratio=1.000) | 0.690 |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | 2/4 | cmp_s3_55 | 0.295 | no | 2/4 | yes | yes | 0.943 | 0.944 | 0.901 | 0.896 | 0.896 (s=1.0, ratio=1.000) | 0.690 |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | 2/4 | cmp_s3_60 | 0.295 | no | 2/4 | yes | yes | 0.943 | 0.944 | 0.901 | 0.896 | 0.896 (s=1.0, ratio=1.000) | 0.690 |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | 2/4 | cmp_s3_65 | 0.295 | no | 2/4 | yes | yes | 0.943 | 0.944 | 0.901 | 0.896 | 0.896 (s=1.0, ratio=1.000) | 0.690 |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | 3/4 | cmp_off | 0.314 | no | 3/4 | yes | yes | 0.906 | 0.898 | 0.886 | 0.867 | 0.867 (s=1.0, ratio=1.000) | 0.716 |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | 3/4 | cmp_s3_55 | 0.314 | no | 3/4 | yes | yes | 0.906 | 0.898 | 0.886 | 0.867 | 0.867 (s=1.0, ratio=1.000) | 0.716 |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | 3/4 | cmp_s3_60 | 0.314 | no | 3/4 | yes | yes | 0.906 | 0.898 | 0.886 | 0.867 | 0.867 (s=1.0, ratio=1.000) | 0.716 |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | 3/4 | cmp_s3_65 | 0.314 | no | 3/4 | yes | yes | 0.906 | 0.898 | 0.886 | 0.867 | 0.867 (s=1.0, ratio=1.000) | 0.716 |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | 3/4 | cmp_off | 0.686 | no | 2/4 | no | no | 0.463 | 0.488 | 0.370 | 0.197 | 0.203 (s=2.0, ratio=0.333) | 0.054 |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | 3/4 | cmp_s3_55 | 0.686 | yes | 6/8 | no | no | 0.463 | 0.488 | 0.352 | 0.185 | 0.612 (s=0.5, ratio=2.000) | 0.029 |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | 3/4 | cmp_s3_60 | 0.686 | yes | 6/8 | no | no | 0.463 | 0.488 | 0.352 | 0.185 | 0.612 (s=0.5, ratio=2.000) | 0.029 |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | 3/4 | cmp_s3_65 | 0.686 | yes | 6/8 | no | no | 0.463 | 0.488 | 0.352 | 0.185 | 0.612 (s=0.5, ratio=2.000) | 0.029 |
| Chopin__Polonaises__53__Chon08M | 3/4 | cmp_off | 0.349 | no | 3/4 | yes | yes | 0.831 | 0.786 | 0.837 | 0.801 | 0.801 (s=1.0, ratio=1.000) | 0.716 |
| Chopin__Polonaises__53__Chon08M | 3/4 | cmp_s3_55 | 0.349 | no | 3/4 | yes | yes | 0.831 | 0.786 | 0.837 | 0.801 | 0.801 (s=1.0, ratio=1.000) | 0.716 |
| Chopin__Polonaises__53__Chon08M | 3/4 | cmp_s3_60 | 0.349 | no | 3/4 | yes | yes | 0.831 | 0.786 | 0.837 | 0.801 | 0.801 (s=1.0, ratio=1.000) | 0.716 |
| Chopin__Polonaises__53__Chon08M | 3/4 | cmp_s3_65 | 0.349 | no | 3/4 | yes | yes | 0.831 | 0.786 | 0.837 | 0.801 | 0.801 (s=1.0, ratio=1.000) | 0.716 |
| Liszt__Concert_Etude_S145__1__Kleisen06M | 4/4 | cmp_off | 0.500 | no | 2/4 | no | no | 0.643 | 0.373 | 0.472 | 0.209 | 0.404 (s=1.0, ratio=0.500) | 0.216 |
| Liszt__Concert_Etude_S145__1__Kleisen06M | 4/4 | cmp_s3_55 | 0.500 | no | 2/4 | no | no | 0.643 | 0.373 | 0.472 | 0.209 | 0.404 (s=1.0, ratio=0.500) | 0.216 |
| Liszt__Concert_Etude_S145__1__Kleisen06M | 4/4 | cmp_s3_60 | 0.500 | no | 2/4 | no | no | 0.643 | 0.373 | 0.472 | 0.209 | 0.404 (s=1.0, ratio=0.500) | 0.216 |
| Liszt__Concert_Etude_S145__1__Kleisen06M | 4/4 | cmp_s3_65 | 0.500 | no | 2/4 | no | no | 0.643 | 0.373 | 0.472 | 0.209 | 0.404 (s=1.0, ratio=0.500) | 0.216 |
| Liszt__Transcendental_Etudes__3__Huang14M | 6/8 | cmp_off | 0.685 | no | 2/4 | no | no | 0.443 | 0.335 | 0.347 | 0.213 | 0.213 (s=strict, ratio=0.333) | 0.264 |
| Liszt__Transcendental_Etudes__3__Huang14M | 6/8 | cmp_s3_55 | 0.685 | yes | 6/8 | yes | yes | 0.443 | 0.335 | 0.379 | 0.235 | 0.246 (s=2.0, ratio=0.500) | 0.424 |
| Liszt__Transcendental_Etudes__3__Huang14M | 6/8 | cmp_s3_60 | 0.685 | yes | 6/8 | yes | yes | 0.443 | 0.335 | 0.379 | 0.235 | 0.246 (s=2.0, ratio=0.500) | 0.424 |
| Liszt__Transcendental_Etudes__3__Huang14M | 6/8 | cmp_s3_65 | 0.685 | yes | 6/8 | yes | yes | 0.443 | 0.335 | 0.379 | 0.235 | 0.246 (s=2.0, ratio=0.500) | 0.424 |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | 3/4 | cmp_off | 0.346 | no | 3/4 | yes | yes | 0.774 | 0.669 | 0.540 | 0.371 | 0.438 (s=0.5, ratio=2.000) | 0.449 |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | 3/4 | cmp_s3_55 | 0.346 | no | 3/4 | yes | yes | 0.774 | 0.669 | 0.540 | 0.371 | 0.438 (s=0.5, ratio=2.000) | 0.449 |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | 3/4 | cmp_s3_60 | 0.346 | no | 3/4 | yes | yes | 0.774 | 0.669 | 0.540 | 0.371 | 0.438 (s=0.5, ratio=2.000) | 0.449 |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | 3/4 | cmp_s3_65 | 0.346 | no | 3/4 | yes | yes | 0.774 | 0.669 | 0.540 | 0.371 | 0.438 (s=0.5, ratio=2.000) | 0.449 |
| Schumann__Toccata__DupreeF13M | 2/4 | cmp_off | 0.304 | no | 2/4 | yes | yes | 0.782 | 0.740 | 0.776 | 0.755 | 0.755 (s=1.0, ratio=1.000) | 0.778 |
| Schumann__Toccata__DupreeF13M | 2/4 | cmp_s3_55 | 0.304 | no | 2/4 | yes | yes | 0.782 | 0.740 | 0.776 | 0.755 | 0.755 (s=1.0, ratio=1.000) | 0.778 |
| Schumann__Toccata__DupreeF13M | 2/4 | cmp_s3_60 | 0.304 | no | 2/4 | yes | yes | 0.782 | 0.740 | 0.776 | 0.755 | 0.755 (s=1.0, ratio=1.000) | 0.778 |
| Schumann__Toccata__DupreeF13M | 2/4 | cmp_s3_65 | 0.304 | no | 2/4 | yes | yes | 0.782 | 0.740 | 0.776 | 0.755 | 0.755 (s=1.0, ratio=1.000) | 0.778 |
| Schumann__Toccata_repeat__WangY07M | 2/4 | cmp_off | 0.300 | no | 2/4 | yes | yes | 0.776 | 0.693 | 0.768 | 0.667 | 0.667 (s=1.0, ratio=1.000) | 0.792 |
| Schumann__Toccata_repeat__WangY07M | 2/4 | cmp_s3_55 | 0.300 | no | 2/4 | yes | yes | 0.776 | 0.693 | 0.768 | 0.667 | 0.667 (s=1.0, ratio=1.000) | 0.792 |
| Schumann__Toccata_repeat__WangY07M | 2/4 | cmp_s3_60 | 0.300 | no | 2/4 | yes | yes | 0.776 | 0.693 | 0.768 | 0.667 | 0.667 (s=1.0, ratio=1.000) | 0.792 |
| Schumann__Toccata_repeat__WangY07M | 2/4 | cmp_s3_65 | 0.300 | no | 2/4 | yes | yes | 0.776 | 0.693 | 0.768 | 0.667 | 0.667 (s=1.0, ratio=1.000) | 0.792 |
| Bach__Prelude__bwv_874__BianF01M | 12/8 | cmp_off | 0.884 | no | 2/4 | no | no | 0.996 | 0.671 | 0.545 | 0.275 | 0.275 (s=strict, ratio=0.333) | 0.232 |
| Bach__Prelude__bwv_874__BianF01M | 12/8 | cmp_s3_55 | 0.884 | yes | 6/8 | no | no | 0.996 | 0.671 | 0.967 | 0.479 | 0.967 (s=1.0, ratio=0.500) | 0.766 |
| Bach__Prelude__bwv_874__BianF01M | 12/8 | cmp_s3_60 | 0.884 | yes | 6/8 | no | no | 0.996 | 0.671 | 0.967 | 0.479 | 0.967 (s=1.0, ratio=0.500) | 0.766 |
| Bach__Prelude__bwv_874__BianF01M | 12/8 | cmp_s3_65 | 0.884 | yes | 6/8 | no | no | 0.996 | 0.671 | 0.967 | 0.479 | 0.967 (s=1.0, ratio=0.500) | 0.766 |
| Beethoven__Piano_Sonatas__27-1__Ko05M | 3/4 | cmp_off | 0.416 | no | 3/4 | yes | yes | 0.748 | 0.661 | 0.687 | 0.570 | 0.570 (s=1.0, ratio=1.000) | 0.488 |
| Beethoven__Piano_Sonatas__27-1__Ko05M | 3/4 | cmp_s3_55 | 0.416 | no | 3/4 | yes | yes | 0.748 | 0.661 | 0.687 | 0.570 | 0.570 (s=1.0, ratio=1.000) | 0.488 |
| Beethoven__Piano_Sonatas__27-1__Ko05M | 3/4 | cmp_s3_60 | 0.416 | no | 3/4 | yes | yes | 0.748 | 0.661 | 0.687 | 0.570 | 0.570 (s=1.0, ratio=1.000) | 0.488 |
| Beethoven__Piano_Sonatas__27-1__Ko05M | 3/4 | cmp_s3_65 | 0.416 | no | 3/4 | yes | yes | 0.748 | 0.661 | 0.687 | 0.570 | 0.570 (s=1.0, ratio=1.000) | 0.488 |
| Beethoven__Piano_Sonatas__4-1__Chon03M | 6/8 | cmp_off | 0.698 | no | 2/4 | no | no | 0.861 | 0.714 | 0.615 | 0.547 | 0.547 (s=strict, ratio=0.333) | 0.362 |
| Beethoven__Piano_Sonatas__4-1__Chon03M | 6/8 | cmp_s3_55 | 0.698 | yes | 6/8 | yes | yes | 0.861 | 0.714 | 0.767 | 0.640 | 0.640 (s=1.0, ratio=1.000) | 0.665 |
| Beethoven__Piano_Sonatas__4-1__Chon03M | 6/8 | cmp_s3_60 | 0.698 | yes | 6/8 | yes | yes | 0.861 | 0.714 | 0.767 | 0.640 | 0.640 (s=1.0, ratio=1.000) | 0.665 |
| Beethoven__Piano_Sonatas__4-1__Chon03M | 6/8 | cmp_s3_65 | 0.698 | yes | 6/8 | yes | yes | 0.861 | 0.714 | 0.767 | 0.640 | 0.640 (s=1.0, ratio=1.000) | 0.665 |
| Chopin__Ballades__3__Ko11M | 6/8 | cmp_off | 0.601 | no | 2/4 | no | no | 0.675 | 0.633 | 0.348 | 0.305 | 0.305 (s=strict, ratio=0.333) | 0.091 |
| Chopin__Ballades__3__Ko11M | 6/8 | cmp_s3_55 | 0.601 | yes | 6/8 | yes | yes | 0.675 | 0.633 | 0.590 | 0.525 | 0.525 (s=1.0, ratio=1.000) | 0.526 |
| Chopin__Ballades__3__Ko11M | 6/8 | cmp_s3_60 | 0.601 | yes | 6/8 | yes | yes | 0.675 | 0.633 | 0.590 | 0.525 | 0.525 (s=1.0, ratio=1.000) | 0.526 |
| Chopin__Ballades__3__Ko11M | 6/8 | cmp_s3_65 | 0.601 | no | 2/4 | no | no | 0.675 | 0.633 | 0.348 | 0.305 | 0.305 (s=strict, ratio=0.333) | 0.091 |
| Chopin__Barcarolle__LeeSH05M | 12/8 | cmp_off | 0.659 | no | 2/4 | no | no | 0.583 | 0.318 | 0.501 | 0.213 | 0.213 (s=strict, ratio=0.333) | 0.091 |
| Chopin__Barcarolle__LeeSH05M | 12/8 | cmp_s3_55 | 0.659 | yes | 6/8 | no | no | 0.583 | 0.318 | 0.635 | 0.265 | 0.542 (s=1.0, ratio=0.500) | 0.524 |
| Chopin__Barcarolle__LeeSH05M | 12/8 | cmp_s3_60 | 0.659 | yes | 6/8 | no | no | 0.583 | 0.318 | 0.635 | 0.265 | 0.542 (s=1.0, ratio=0.500) | 0.524 |
| Chopin__Barcarolle__LeeSH05M | 12/8 | cmp_s3_65 | 0.659 | yes | 6/8 | no | no | 0.583 | 0.318 | 0.635 | 0.265 | 0.542 (s=1.0, ratio=0.500) | 0.524 |
| Chopin__Etudes_op_25__5__Levitsky10M | 3/4 | cmp_off | 0.629 | no | 3/4 | yes | yes | 0.479 | 0.385 | 0.309 | 0.153 | 0.153 (s=1.0, ratio=1.000) | 0.260 |
| Chopin__Etudes_op_25__5__Levitsky10M | 3/4 | cmp_s3_55 | 0.629 | yes | 9/8 | no | no | 0.479 | 0.385 | 0.280 | 0.149 | 0.340 (s=0.5, ratio=3.000) | 0.089 |
| Chopin__Etudes_op_25__5__Levitsky10M | 3/4 | cmp_s3_60 | 0.629 | yes | 9/8 | no | no | 0.479 | 0.385 | 0.280 | 0.149 | 0.340 (s=0.5, ratio=3.000) | 0.089 |
| Chopin__Etudes_op_25__5__Levitsky10M | 3/4 | cmp_s3_65 | 0.629 | no | 3/4 | yes | yes | 0.479 | 0.385 | 0.309 | 0.153 | 0.153 (s=1.0, ratio=1.000) | 0.260 |
| Chopin__Scherzos__31__HuNY08M | 3/4 | cmp_off | 0.631 | no | 2/4 | no | no | 0.447 | 0.514 | 0.416 | 0.203 | 0.203 (s=strict, ratio=0.333) | 0.049 |
| Chopin__Scherzos__31__HuNY08M | 3/4 | cmp_s3_55 | 0.631 | yes | 6/8 | no | no | 0.447 | 0.514 | 0.374 | 0.178 | 0.675 (s=0.5, ratio=2.000) | 0.030 |
| Chopin__Scherzos__31__HuNY08M | 3/4 | cmp_s3_60 | 0.631 | yes | 6/8 | no | no | 0.447 | 0.514 | 0.374 | 0.178 | 0.675 (s=0.5, ratio=2.000) | 0.030 |
| Chopin__Scherzos__31__HuNY08M | 3/4 | cmp_s3_65 | 0.631 | no | 2/4 | no | no | 0.447 | 0.514 | 0.416 | 0.203 | 0.203 (s=strict, ratio=0.333) | 0.049 |
| Liszt__Gran_Etudes_de_Paganini__2_La_campanella__BuiJL03M | 6/8 | cmp_off | 0.569 | no | 3/4 | no | no | 0.434 | 0.538 | 0.216 | 0.115 | 0.374 (s=2.0, ratio=0.500) | 0.002 |
| Liszt__Gran_Etudes_de_Paganini__2_La_campanella__BuiJL03M | 6/8 | cmp_s3_55 | 0.569 | yes | 9/8 | no | no | 0.434 | 0.538 | 0.346 | 0.159 | 0.159 (s=strict, ratio=3.000) | 0.110 |
| Liszt__Gran_Etudes_de_Paganini__2_La_campanella__BuiJL03M | 6/8 | cmp_s3_60 | 0.569 | no | 3/4 | no | no | 0.434 | 0.538 | 0.216 | 0.115 | 0.374 (s=2.0, ratio=0.500) | 0.002 |
| Liszt__Gran_Etudes_de_Paganini__2_La_campanella__BuiJL03M | 6/8 | cmp_s3_65 | 0.569 | no | 3/4 | no | no | 0.434 | 0.538 | 0.216 | 0.115 | 0.374 (s=2.0, ratio=0.500) | 0.002 |
| Rachmaninoff__Preludes_op_23__4__ChenGuang12M | 3/4 | cmp_off | 0.605 | no | 2/4 | no | no | 0.470 | 0.230 | 0.443 | 0.161 | 0.213 (s=2.0, ratio=0.333) | 0.210 |
| Rachmaninoff__Preludes_op_23__4__ChenGuang12M | 3/4 | cmp_s3_55 | 0.605 | yes | 6/8 | no | no | 0.470 | 0.230 | 0.474 | 0.170 | 0.191 (s=0.5, ratio=2.000) | 0.299 |
| Rachmaninoff__Preludes_op_23__4__ChenGuang12M | 3/4 | cmp_s3_60 | 0.605 | yes | 6/8 | no | no | 0.470 | 0.230 | 0.474 | 0.170 | 0.191 (s=0.5, ratio=2.000) | 0.299 |
| Rachmaninoff__Preludes_op_23__4__ChenGuang12M | 3/4 | cmp_s3_65 | 0.605 | no | 2/4 | no | no | 0.470 | 0.230 | 0.443 | 0.161 | 0.213 (s=2.0, ratio=0.333) | 0.210 |
| Schubert__Moment_Musical_no_1__MunA10M | 3/4 | cmp_off | 0.620 | no | 2/4 | no | no | 0.738 | 0.342 | 0.663 | 0.260 | 0.260 (s=strict, ratio=0.333) | 0.509 |
| Schubert__Moment_Musical_no_1__MunA10M | 3/4 | cmp_s3_55 | 0.620 | yes | 6/8 | no | no | 0.738 | 0.342 | 0.640 | 0.247 | 0.247 (s=strict, ratio=2.000) | 0.452 |
| Schubert__Moment_Musical_no_1__MunA10M | 3/4 | cmp_s3_60 | 0.620 | yes | 6/8 | no | no | 0.738 | 0.342 | 0.640 | 0.247 | 0.247 (s=strict, ratio=2.000) | 0.452 |
| Schubert__Moment_Musical_no_1__MunA10M | 3/4 | cmp_s3_65 | 0.620 | no | 2/4 | no | no | 0.738 | 0.342 | 0.663 | 0.260 | 0.260 (s=strict, ratio=0.333) | 0.509 |

## Reference rows per piece (not used in the choice)

| Piece | reference | Method | S3 | fired | written | ts_exact | ts_equiv | beat F1 | downbeat F1 | sub-beat | bar-pos | bar-pos equiv | notevalue |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | 3/8 | sub3_s3_55 | 0.342 | no | 2/4 | no | no | 0.863 | 0.346 | 0.860 | 0.292 | 0.292 | 0.616 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | 3/8 | sub3_s3_60 | 0.342 | no | 2/4 | no | no | 0.863 | 0.346 | 0.860 | 0.292 | 0.292 | 0.616 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | 3/8 | sub3_s3_65 | 0.342 | no | 2/4 | no | no | 0.863 | 0.346 | 0.860 | 0.292 | 0.292 | 0.616 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | 3/8 | oracle | 0.306 | no | 3/4 | no | yes | 1.000 | 1.000 | 0.977 | 0.977 | 0.977 (s=2.0, ratio=1.000) | 0.650 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | 3/8 | oracle_compound | 0.306 | no | 3/4 | no | yes | 1.000 | 1.000 | 0.977 | 0.977 | 0.977 (s=2.0, ratio=1.000) | 0.650 |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | 2/4 | sub3_s3_55 | 0.295 | no | 2/4 | yes | yes | 0.943 | 0.944 | 0.901 | 0.896 | 0.896 (s=1.0, ratio=1.000) | 0.690 |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | 2/4 | sub3_s3_60 | 0.295 | no | 2/4 | yes | yes | 0.943 | 0.944 | 0.901 | 0.896 | 0.896 (s=1.0, ratio=1.000) | 0.690 |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | 2/4 | sub3_s3_65 | 0.295 | no | 2/4 | yes | yes | 0.943 | 0.944 | 0.901 | 0.896 | 0.896 (s=1.0, ratio=1.000) | 0.690 |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | 2/4 | oracle | 0.178 | no | 2/4 | yes | yes | 1.000 | 1.000 | 0.978 | 0.978 | 0.978 (s=1.0, ratio=1.000) | 0.700 |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | 2/4 | oracle_compound | 0.178 | no | 2/4 | yes | yes | 1.000 | 1.000 | 0.978 | 0.978 | 0.978 (s=1.0, ratio=1.000) | 0.700 |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | 3/4 | sub3_s3_55 | 0.314 | no | 3/4 | yes | yes | 0.906 | 0.898 | 0.886 | 0.867 | 0.867 (s=1.0, ratio=1.000) | 0.716 |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | 3/4 | sub3_s3_60 | 0.314 | no | 3/4 | yes | yes | 0.906 | 0.898 | 0.886 | 0.867 | 0.867 (s=1.0, ratio=1.000) | 0.716 |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | 3/4 | sub3_s3_65 | 0.314 | no | 3/4 | yes | yes | 0.906 | 0.898 | 0.886 | 0.867 | 0.867 (s=1.0, ratio=1.000) | 0.716 |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | 3/4 | oracle | 0.207 | no | 3/4 | yes | yes | 1.000 | 1.000 | 0.972 | 0.972 | 0.972 (s=1.0, ratio=1.000) | 0.773 |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | 3/4 | oracle_compound | 0.207 | no | 3/4 | yes | yes | 1.000 | 1.000 | 0.972 | 0.972 | 0.972 (s=1.0, ratio=1.000) | 0.773 |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | 3/4 | sub3_s3_55 | 0.686 | yes | 3/4 | yes | yes | 0.752 | 0.691 | 0.593 | 0.480 | 0.480 (s=1.0, ratio=1.000) | 0.452 |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | 3/4 | sub3_s3_60 | 0.686 | yes | 3/4 | yes | yes | 0.752 | 0.691 | 0.593 | 0.480 | 0.480 (s=1.0, ratio=1.000) | 0.452 |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | 3/4 | sub3_s3_65 | 0.686 | yes | 3/4 | yes | yes | 0.752 | 0.691 | 0.593 | 0.480 | 0.480 (s=1.0, ratio=1.000) | 0.452 |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | 3/4 | oracle | 0.512 | no | 3/4 | yes | yes | 1.000 | 1.000 | 0.967 | 0.967 | 0.967 (s=1.0, ratio=1.000) | 0.748 |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | 3/4 | oracle_compound | 0.512 | no | 3/4 | yes | yes | 1.000 | 1.000 | 0.967 | 0.967 | 0.967 (s=1.0, ratio=1.000) | 0.748 |
| Chopin__Polonaises__53__Chon08M | 3/4 | sub3_s3_55 | 0.349 | no | 3/4 | yes | yes | 0.831 | 0.786 | 0.837 | 0.801 | 0.801 (s=1.0, ratio=1.000) | 0.716 |
| Chopin__Polonaises__53__Chon08M | 3/4 | sub3_s3_60 | 0.349 | no | 3/4 | yes | yes | 0.831 | 0.786 | 0.837 | 0.801 | 0.801 (s=1.0, ratio=1.000) | 0.716 |
| Chopin__Polonaises__53__Chon08M | 3/4 | sub3_s3_65 | 0.349 | no | 3/4 | yes | yes | 0.831 | 0.786 | 0.837 | 0.801 | 0.801 (s=1.0, ratio=1.000) | 0.716 |
| Chopin__Polonaises__53__Chon08M | 3/4 | oracle | 0.257 | no | 3/4 | yes | yes | 1.000 | 1.000 | 0.961 | 0.961 | 0.961 (s=1.0, ratio=1.000) | 0.774 |
| Chopin__Polonaises__53__Chon08M | 3/4 | oracle_compound | 0.257 | no | 3/4 | yes | yes | 1.000 | 1.000 | 0.961 | 0.961 | 0.961 (s=1.0, ratio=1.000) | 0.774 |
| Liszt__Concert_Etude_S145__1__Kleisen06M | 4/4 | sub3_s3_55 | 0.500 | no | 2/4 | no | no | 0.643 | 0.373 | 0.472 | 0.209 | 0.404 (s=1.0, ratio=0.500) | 0.216 |
| Liszt__Concert_Etude_S145__1__Kleisen06M | 4/4 | sub3_s3_60 | 0.500 | no | 2/4 | no | no | 0.643 | 0.373 | 0.472 | 0.209 | 0.404 (s=1.0, ratio=0.500) | 0.216 |
| Liszt__Concert_Etude_S145__1__Kleisen06M | 4/4 | sub3_s3_65 | 0.500 | no | 2/4 | no | no | 0.643 | 0.373 | 0.472 | 0.209 | 0.404 (s=1.0, ratio=0.500) | 0.216 |
| Liszt__Concert_Etude_S145__1__Kleisen06M | 4/4 | oracle | 0.512 | no | 4/4 | yes | yes | 1.000 | 1.000 | 0.739 | 0.739 | 0.739 (s=1.0, ratio=1.000) | 0.294 |
| Liszt__Concert_Etude_S145__1__Kleisen06M | 4/4 | oracle_compound | 0.512 | no | 4/4 | yes | yes | 1.000 | 1.000 | 0.739 | 0.739 | 0.739 (s=1.0, ratio=1.000) | 0.294 |
| Liszt__Transcendental_Etudes__3__Huang14M | 6/8 | sub3_s3_55 | 0.685 | yes | 3/4 | no | no | 0.276 | 0.285 | 0.234 | 0.107 | 0.247 (s=2.0, ratio=0.500) | 0.013 |
| Liszt__Transcendental_Etudes__3__Huang14M | 6/8 | sub3_s3_60 | 0.685 | yes | 3/4 | no | no | 0.276 | 0.285 | 0.234 | 0.107 | 0.247 (s=2.0, ratio=0.500) | 0.013 |
| Liszt__Transcendental_Etudes__3__Huang14M | 6/8 | sub3_s3_65 | 0.685 | yes | 3/4 | no | no | 0.276 | 0.285 | 0.234 | 0.107 | 0.247 (s=2.0, ratio=0.500) | 0.013 |
| Liszt__Transcendental_Etudes__3__Huang14M | 6/8 | oracle | 0.771 | no | 2/4 | no | no | 1.000 | 1.000 | 0.847 | 0.847 | 0.847 (s=strict, ratio=0.333) | 0.584 |
| Liszt__Transcendental_Etudes__3__Huang14M | 6/8 | oracle_compound | 0.771 | no | 6/8 | yes | yes | 1.000 | 1.000 | 0.989 | 0.989 | 0.989 (s=1.0, ratio=1.000) | 0.738 |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | 3/4 | sub3_s3_55 | 0.346 | no | 3/4 | yes | yes | 0.774 | 0.669 | 0.540 | 0.371 | 0.438 (s=0.5, ratio=2.000) | 0.449 |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | 3/4 | sub3_s3_60 | 0.346 | no | 3/4 | yes | yes | 0.774 | 0.669 | 0.540 | 0.371 | 0.438 (s=0.5, ratio=2.000) | 0.449 |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | 3/4 | sub3_s3_65 | 0.346 | no | 3/4 | yes | yes | 0.774 | 0.669 | 0.540 | 0.371 | 0.438 (s=0.5, ratio=2.000) | 0.449 |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | 3/4 | oracle | 0.218 | no | 3/4 | yes | yes | 1.000 | 1.000 | 0.976 | 0.976 | 0.976 (s=1.0, ratio=1.000) | 0.792 |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | 3/4 | oracle_compound | 0.218 | no | 3/4 | yes | yes | 1.000 | 1.000 | 0.976 | 0.976 | 0.976 (s=1.0, ratio=1.000) | 0.792 |
| Schumann__Toccata__DupreeF13M | 2/4 | sub3_s3_55 | 0.304 | no | 2/4 | yes | yes | 0.782 | 0.740 | 0.776 | 0.755 | 0.755 (s=1.0, ratio=1.000) | 0.778 |
| Schumann__Toccata__DupreeF13M | 2/4 | sub3_s3_60 | 0.304 | no | 2/4 | yes | yes | 0.782 | 0.740 | 0.776 | 0.755 | 0.755 (s=1.0, ratio=1.000) | 0.778 |
| Schumann__Toccata__DupreeF13M | 2/4 | sub3_s3_65 | 0.304 | no | 2/4 | yes | yes | 0.782 | 0.740 | 0.776 | 0.755 | 0.755 (s=1.0, ratio=1.000) | 0.778 |
| Schumann__Toccata__DupreeF13M | 2/4 | oracle | 0.157 | no | 2/4 | yes | yes | 1.000 | 1.000 | 0.989 | 0.989 | 0.989 (s=1.0, ratio=1.000) | 0.805 |
| Schumann__Toccata__DupreeF13M | 2/4 | oracle_compound | 0.157 | no | 2/4 | yes | yes | 1.000 | 1.000 | 0.989 | 0.989 | 0.989 (s=1.0, ratio=1.000) | 0.805 |
| Schumann__Toccata_repeat__WangY07M | 2/4 | sub3_s3_55 | 0.300 | no | 2/4 | yes | yes | 0.776 | 0.693 | 0.768 | 0.667 | 0.667 (s=1.0, ratio=1.000) | 0.792 |
| Schumann__Toccata_repeat__WangY07M | 2/4 | sub3_s3_60 | 0.300 | no | 2/4 | yes | yes | 0.776 | 0.693 | 0.768 | 0.667 | 0.667 (s=1.0, ratio=1.000) | 0.792 |
| Schumann__Toccata_repeat__WangY07M | 2/4 | sub3_s3_65 | 0.300 | no | 2/4 | yes | yes | 0.776 | 0.693 | 0.768 | 0.667 | 0.667 (s=1.0, ratio=1.000) | 0.792 |
| Schumann__Toccata_repeat__WangY07M | 2/4 | oracle | 0.162 | no | 2/4 | yes | yes | 1.000 | 1.000 | 0.987 | 0.987 | 0.987 (s=1.0, ratio=1.000) | 0.808 |
| Schumann__Toccata_repeat__WangY07M | 2/4 | oracle_compound | 0.162 | no | 2/4 | yes | yes | 1.000 | 1.000 | 0.987 | 0.987 | 0.987 (s=1.0, ratio=1.000) | 0.808 |
| Bach__Prelude__bwv_874__BianF01M | 12/8 | sub3_s3_55 | 0.884 | yes | 3/4 | no | no | 0.500 | 0.404 | 0.388 | 0.089 | 0.834 (s=2.0, ratio=0.250) | 0.028 |
| Bach__Prelude__bwv_874__BianF01M | 12/8 | sub3_s3_60 | 0.884 | yes | 3/4 | no | no | 0.500 | 0.404 | 0.388 | 0.089 | 0.834 (s=2.0, ratio=0.250) | 0.028 |
| Bach__Prelude__bwv_874__BianF01M | 12/8 | sub3_s3_65 | 0.884 | yes | 3/4 | no | no | 0.500 | 0.404 | 0.388 | 0.089 | 0.834 (s=2.0, ratio=0.250) | 0.028 |
| Bach__Prelude__bwv_874__BianF01M | 12/8 | oracle | 0.923 | no | 4/4 | no | no | 1.000 | 1.000 | 0.548 | 0.548 | 0.548 (s=strict, ratio=0.333) | 0.234 |
| Bach__Prelude__bwv_874__BianF01M | 12/8 | oracle_compound | 0.923 | no | 12/8 | yes | yes | 1.000 | 1.000 | 0.982 | 0.982 | 0.982 (s=1.0, ratio=1.000) | 0.773 |
| Beethoven__Piano_Sonatas__27-1__Ko05M | 3/4 | sub3_s3_55 | 0.416 | no | 3/4 | yes | yes | 0.748 | 0.661 | 0.687 | 0.570 | 0.570 (s=1.0, ratio=1.000) | 0.488 |
| Beethoven__Piano_Sonatas__27-1__Ko05M | 3/4 | sub3_s3_60 | 0.416 | no | 3/4 | yes | yes | 0.748 | 0.661 | 0.687 | 0.570 | 0.570 (s=1.0, ratio=1.000) | 0.488 |
| Beethoven__Piano_Sonatas__27-1__Ko05M | 3/4 | sub3_s3_65 | 0.416 | no | 3/4 | yes | yes | 0.748 | 0.661 | 0.687 | 0.570 | 0.570 (s=1.0, ratio=1.000) | 0.488 |
| Beethoven__Piano_Sonatas__27-1__Ko05M | 3/4 | oracle | 0.420 | no | 3/4 | yes | yes | 1.000 | 1.000 | 0.963 | 0.963 | 0.963 (s=1.0, ratio=1.000) | 0.684 |
| Beethoven__Piano_Sonatas__27-1__Ko05M | 3/4 | oracle_compound | 0.420 | no | 3/4 | yes | yes | 1.000 | 1.000 | 0.963 | 0.963 | 0.963 (s=1.0, ratio=1.000) | 0.684 |
| Beethoven__Piano_Sonatas__4-1__Chon03M | 6/8 | sub3_s3_55 | 0.698 | yes | 3/4 | no | no | 0.482 | 0.594 | 0.311 | 0.179 | 0.534 (s=2.0, ratio=0.500) | 0.012 |
| Beethoven__Piano_Sonatas__4-1__Chon03M | 6/8 | sub3_s3_60 | 0.698 | yes | 3/4 | no | no | 0.482 | 0.594 | 0.311 | 0.179 | 0.534 (s=2.0, ratio=0.500) | 0.012 |
| Beethoven__Piano_Sonatas__4-1__Chon03M | 6/8 | sub3_s3_65 | 0.698 | yes | 3/4 | no | no | 0.482 | 0.594 | 0.311 | 0.179 | 0.534 (s=2.0, ratio=0.500) | 0.012 |
| Beethoven__Piano_Sonatas__4-1__Chon03M | 6/8 | oracle | 0.796 | no | 2/4 | no | no | 1.000 | 1.000 | 0.764 | 0.764 | 0.764 (s=strict, ratio=0.333) | 0.497 |
| Beethoven__Piano_Sonatas__4-1__Chon03M | 6/8 | oracle_compound | 0.796 | no | 6/8 | yes | yes | 1.000 | 1.000 | 0.946 | 0.946 | 0.946 (s=1.0, ratio=1.000) | 0.728 |
| Chopin__Ballades__3__Ko11M | 6/8 | sub3_s3_55 | 0.601 | yes | 3/4 | no | no | 0.394 | 0.471 | 0.230 | 0.125 | 0.352 (s=2.0, ratio=0.500) | 0.009 |
| Chopin__Ballades__3__Ko11M | 6/8 | sub3_s3_60 | 0.601 | yes | 3/4 | no | no | 0.394 | 0.471 | 0.230 | 0.125 | 0.352 (s=2.0, ratio=0.500) | 0.009 |
| Chopin__Ballades__3__Ko11M | 6/8 | sub3_s3_65 | 0.601 | no | 2/4 | no | no | 0.675 | 0.633 | 0.348 | 0.305 | 0.305 (s=strict, ratio=0.333) | 0.091 |
| Chopin__Ballades__3__Ko11M | 6/8 | oracle | 0.757 | no | 2/4 | no | no | 1.000 | 1.000 | 0.506 | 0.506 | 0.506 (s=strict, ratio=0.333) | 0.157 |
| Chopin__Ballades__3__Ko11M | 6/8 | oracle_compound | 0.757 | no | 6/8 | yes | yes | 1.000 | 1.000 | 0.924 | 0.924 | 0.924 (s=1.0, ratio=1.000) | 0.658 |
| Chopin__Barcarolle__LeeSH05M | 12/8 | sub3_s3_55 | 0.659 | yes | 3/4 | no | no | 0.325 | 0.218 | 0.235 | 0.052 | 0.420 (s=2.0, ratio=0.250) | 0.013 |
| Chopin__Barcarolle__LeeSH05M | 12/8 | sub3_s3_60 | 0.659 | yes | 3/4 | no | no | 0.325 | 0.218 | 0.235 | 0.052 | 0.420 (s=2.0, ratio=0.250) | 0.013 |
| Chopin__Barcarolle__LeeSH05M | 12/8 | sub3_s3_65 | 0.659 | yes | 3/4 | no | no | 0.325 | 0.218 | 0.235 | 0.052 | 0.420 (s=2.0, ratio=0.250) | 0.013 |
| Chopin__Barcarolle__LeeSH05M | 12/8 | oracle | 0.693 | no | 4/4 | no | no | 1.000 | 1.000 | 0.664 | 0.664 | 0.664 (s=strict, ratio=0.333) | 0.187 |
| Chopin__Barcarolle__LeeSH05M | 12/8 | oracle_compound | 0.693 | no | 12/8 | yes | yes | 1.000 | 1.000 | 0.954 | 0.954 | 0.954 (s=1.0, ratio=1.000) | 0.650 |
| Chopin__Etudes_op_25__5__Levitsky10M | 3/4 | sub3_s3_55 | 0.629 | yes | 3/4 | yes | yes | 0.553 | 0.499 | 0.412 | 0.307 | 0.308 (s=1.0, ratio=1.000) | 0.356 |
| Chopin__Etudes_op_25__5__Levitsky10M | 3/4 | sub3_s3_60 | 0.629 | yes | 3/4 | yes | yes | 0.553 | 0.499 | 0.412 | 0.307 | 0.308 (s=1.0, ratio=1.000) | 0.356 |
| Chopin__Etudes_op_25__5__Levitsky10M | 3/4 | sub3_s3_65 | 0.629 | no | 3/4 | yes | yes | 0.479 | 0.385 | 0.309 | 0.153 | 0.153 (s=1.0, ratio=1.000) | 0.260 |
| Chopin__Etudes_op_25__5__Levitsky10M | 3/4 | oracle | 0.571 | no | 3/4 | yes | yes | 1.000 | 1.000 | 0.860 | 0.853 | 0.860 (s=1.0, ratio=1.000) | 0.682 |
| Chopin__Etudes_op_25__5__Levitsky10M | 3/4 | oracle_compound | 0.571 | no | 3/4 | yes | yes | 1.000 | 1.000 | 0.860 | 0.853 | 0.860 (s=1.0, ratio=1.000) | 0.682 |
| Chopin__Scherzos__31__HuNY08M | 3/4 | sub3_s3_55 | 0.631 | yes | 3/4 | yes | yes | 0.805 | 0.753 | 0.499 | 0.469 | 0.469 (s=1.0, ratio=1.000) | 0.333 |
| Chopin__Scherzos__31__HuNY08M | 3/4 | sub3_s3_60 | 0.631 | yes | 3/4 | yes | yes | 0.805 | 0.753 | 0.499 | 0.469 | 0.469 (s=1.0, ratio=1.000) | 0.333 |
| Chopin__Scherzos__31__HuNY08M | 3/4 | sub3_s3_65 | 0.631 | no | 2/4 | no | no | 0.447 | 0.514 | 0.416 | 0.203 | 0.203 (s=strict, ratio=0.333) | 0.049 |
| Chopin__Scherzos__31__HuNY08M | 3/4 | oracle | 0.571 | no | 3/4 | yes | yes | 1.000 | 1.000 | 0.867 | 0.866 | 0.866 (s=1.0, ratio=1.000) | 0.559 |
| Chopin__Scherzos__31__HuNY08M | 3/4 | oracle_compound | 0.571 | no | 3/4 | yes | yes | 1.000 | 1.000 | 0.867 | 0.866 | 0.866 (s=1.0, ratio=1.000) | 0.559 |
| Liszt__Gran_Etudes_de_Paganini__2_La_campanella__BuiJL03M | 6/8 | sub3_s3_55 | 0.569 | yes | 3/4 | no | no | 0.230 | 0.290 | 0.161 | 0.090 | 0.241 (s=2.0, ratio=0.500) | 0.002 |
| Liszt__Gran_Etudes_de_Paganini__2_La_campanella__BuiJL03M | 6/8 | sub3_s3_60 | 0.569 | no | 3/4 | no | no | 0.434 | 0.538 | 0.216 | 0.115 | 0.374 (s=2.0, ratio=0.500) | 0.002 |
| Liszt__Gran_Etudes_de_Paganini__2_La_campanella__BuiJL03M | 6/8 | sub3_s3_65 | 0.569 | no | 3/4 | no | no | 0.434 | 0.538 | 0.216 | 0.115 | 0.374 (s=2.0, ratio=0.500) | 0.002 |
| Liszt__Gran_Etudes_de_Paganini__2_La_campanella__BuiJL03M | 6/8 | oracle | 0.711 | no | 2/4 | no | no | 1.000 | 1.000 | 0.357 | 0.357 | 0.357 (s=strict, ratio=0.333) | 0.014 |
| Liszt__Gran_Etudes_de_Paganini__2_La_campanella__BuiJL03M | 6/8 | oracle_compound | 0.711 | no | 6/8 | yes | yes | 1.000 | 1.000 | 0.964 | 0.964 | 0.964 (s=1.0, ratio=1.000) | 0.421 |
| Rachmaninoff__Preludes_op_23__4__ChenGuang12M | 3/4 | sub3_s3_55 | 0.605 | yes | 3/4 | yes | yes | 0.293 | 0.219 | 0.302 | 0.127 | 0.169 (s=0.5, ratio=2.000) | 0.066 |
| Rachmaninoff__Preludes_op_23__4__ChenGuang12M | 3/4 | sub3_s3_60 | 0.605 | yes | 3/4 | yes | yes | 0.293 | 0.219 | 0.302 | 0.127 | 0.169 (s=0.5, ratio=2.000) | 0.066 |
| Rachmaninoff__Preludes_op_23__4__ChenGuang12M | 3/4 | sub3_s3_65 | 0.605 | no | 2/4 | no | no | 0.470 | 0.230 | 0.443 | 0.161 | 0.213 (s=2.0, ratio=0.333) | 0.210 |
| Rachmaninoff__Preludes_op_23__4__ChenGuang12M | 3/4 | oracle | 0.621 | no | 3/4 | yes | yes | 1.000 | 1.000 | 0.796 | 0.796 | 0.796 (s=1.0, ratio=1.000) | 0.316 |
| Rachmaninoff__Preludes_op_23__4__ChenGuang12M | 3/4 | oracle_compound | 0.621 | no | 3/4 | yes | yes | 1.000 | 1.000 | 0.796 | 0.796 | 0.796 (s=1.0, ratio=1.000) | 0.316 |
| Schubert__Moment_Musical_no_1__MunA10M | 3/4 | sub3_s3_55 | 0.620 | yes | 3/4 | yes | yes | 0.439 | 0.381 | 0.402 | 0.144 | 0.157 (s=2.0, ratio=0.500) | 0.058 |
| Schubert__Moment_Musical_no_1__MunA10M | 3/4 | sub3_s3_60 | 0.620 | yes | 3/4 | yes | yes | 0.439 | 0.381 | 0.402 | 0.144 | 0.157 (s=2.0, ratio=0.500) | 0.058 |
| Schubert__Moment_Musical_no_1__MunA10M | 3/4 | sub3_s3_65 | 0.620 | no | 2/4 | no | no | 0.738 | 0.342 | 0.663 | 0.260 | 0.260 (s=strict, ratio=0.333) | 0.509 |
| Schubert__Moment_Musical_no_1__MunA10M | 3/4 | oracle | 0.692 | no | 3/4 | yes | yes | 1.000 | 1.000 | 0.902 | 0.902 | 0.902 (s=1.0, ratio=1.000) | 0.714 |
| Schubert__Moment_Musical_no_1__MunA10M | 3/4 | oracle_compound | 0.692 | no | 3/4 | yes | yes | 1.000 | 1.000 | 0.902 | 0.902 | 0.902 (s=1.0, ratio=1.000) | 0.714 |

## Checks and MuseScore loads (both tiers)

| variant | tier | dataset | outputs with 0 check problems | MuseScore loads | outputs |
|---|---|---|---|---|---|
| cmp_off | gt | asap_dev | 10 | 10 | 10 |
| cmp_off | gt | asap_dev2 | 10 | 10 | 10 |
| cmp_off | transkun | asap_dev | 10 | 10 | 10 |
| cmp_off | transkun | asap_dev2 | 10 | 10 | 10 |
| cmp_s3_55 | gt | asap_dev | 10 | 10 | 10 |
| cmp_s3_55 | gt | asap_dev2 | 10 | 10 | 10 |
| cmp_s3_55 | transkun | asap_dev | 10 | 10 | 10 |
| cmp_s3_55 | transkun | asap_dev2 | 10 | 10 | 10 |
| cmp_s3_60 | gt | asap_dev | 10 | 10 | 10 |
| cmp_s3_60 | gt | asap_dev2 | 10 | 10 | 10 |
| cmp_s3_60 | transkun | asap_dev | 10 | 10 | 10 |
| cmp_s3_60 | transkun | asap_dev2 | 10 | 10 | 10 |
| cmp_s3_65 | gt | asap_dev | 10 | 10 | 10 |
| cmp_s3_65 | gt | asap_dev2 | 10 | 10 | 10 |
| cmp_s3_65 | transkun | asap_dev | 10 | 10 | 10 |
| cmp_s3_65 | transkun | asap_dev2 | 10 | 10 | 10 |
| sub3_s3_55 | gt | asap_dev | 10 | 10 | 10 |
| sub3_s3_55 | gt | asap_dev2 | 10 | 10 | 10 |
| sub3_s3_55 | transkun | asap_dev | 10 | 10 | 10 |
| sub3_s3_55 | transkun | asap_dev2 | 10 | 10 | 10 |
| sub3_s3_60 | gt | asap_dev | 10 | 10 | 10 |
| sub3_s3_60 | gt | asap_dev2 | 10 | 10 | 10 |
| sub3_s3_60 | transkun | asap_dev | 10 | 10 | 10 |
| sub3_s3_60 | transkun | asap_dev2 | 10 | 10 | 10 |
| sub3_s3_65 | gt | asap_dev | 10 | 10 | 10 |
| sub3_s3_65 | gt | asap_dev2 | 10 | 10 | 10 |
| sub3_s3_65 | transkun | asap_dev | 10 | 10 | 10 |
| sub3_s3_65 | transkun | asap_dev2 | 10 | 10 | 10 |

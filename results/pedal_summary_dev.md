# 9a: sustain pedal, note ends from the sounding length (development sets)

Development = asap_dev, asap_dev2 (20 pieces), tier gt, scope all. Variants `pd_<offsets>_<voices>`; `pd_key_single` is the previous default (`ours_default` apart from the stored `pedal` key). 20 pieces is a small sample; the transkun tier of `asap_dev2` is optimistic (`detector_leak`: the detector saw those recordings in training), so it is shown for reading only and was not used for the choice.

## Means over the 20 pieces (tier gt)

| variant | notevalue_acc | notevalue_acc_long | link P | link R | link F1 | voice 2 share | rests/100 | ties/100 | subbeat | barpos | checks ok | MuseScore ok |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| pd_key_single | 0.463 | 0.228 | 0.656 | 0.697 | 0.672 | 0.000 | 3.93 | 11.84 | 0.620 | 0.431 | 20/20 | 20/20 |
| pd_key_sustain3 | 0.451 | 0.257 | 0.655 | 0.674 | 0.661 | 0.090 | 9.83 | 16.65 | 0.620 | 0.431 | 20/20 | 20/20 |
| pd_key_sustain6 | 0.459 | 0.245 | 0.661 | 0.688 | 0.670 | 0.059 | 7.71 | 14.99 | 0.620 | 0.431 | 20/20 | 20/20 |
| pd_pedal_single | 0.464 | 0.233 | 0.655 | 0.696 | 0.672 | 0.000 | 2.41 | 13.21 | 0.621 | 0.432 | 20/20 | 20/20 |
| pd_pedal_sustain3 | 0.377 | 0.261 | 0.537 | 0.537 | 0.534 | 0.383 | 8.45 | 33.68 | 0.621 | 0.432 | 20/20 | 20/20 |
| pd_pedal_sustain6 | 0.407 | 0.267 | 0.579 | 0.585 | 0.579 | 0.323 | 8.13 | 29.67 | 0.621 | 0.432 | 20/20 | 20/20 |
| pd_pedal_outer_single | 0.464 | 0.233 | 0.655 | 0.696 | 0.672 | 0.000 | 2.44 | 13.17 | 0.620 | 0.431 | 20/20 | 20/20 |
| pd_pedal_outer_sustain3 | 0.390 | 0.255 | 0.559 | 0.551 | 0.552 | 0.373 | 8.36 | 30.55 | 0.620 | 0.431 | 20/20 | 20/20 |
| pd_pedal_outer_sustain6 | 0.414 | 0.257 | 0.593 | 0.595 | 0.591 | 0.311 | 8.05 | 27.09 | 0.620 | 0.431 | 20/20 | 20/20 |

Reference score (pooled): rests per 100 notes 9.83, tie starts per 100 notes 3.80.

## Pieces improved / worsened by more than 0.02 in notevalue_acc against pd_key_single

| variant | improved | worsened | of |
|---|---|---|---|
| pd_key_single | 0 | 0 | 20 |
| pd_key_sustain3 | 0 | 6 | 20 |
| pd_key_sustain6 | 0 | 0 | 20 |
| pd_pedal_single | 0 | 0 | 20 |
| pd_pedal_sustain3 | 2 | 15 | 20 |
| pd_pedal_sustain6 | 2 | 15 | 20 |
| pd_pedal_outer_single | 0 | 0 | 20 |
| pd_pedal_outer_sustain3 | 2 | 14 | 20 |
| pd_pedal_outer_sustain6 | 2 | 15 | 20 |

## Per piece notevalue_acc (tier gt)

| piece | key_single | key_sustain3 | key_sustain6 | pedal_single | pedal_sustain3 | pedal_sustain6 | pedal_outer_single | pedal_outer_sustain3 | pedal_outer_sustain6 |
|---|---|---|---|---|---|---|---|---|---|
| asap_dev/Beethoven__Piano_Sonatas__12-1__Kleisen05M | 0.616 | 0.579 | 0.603 | 0.614 | 0.492 | 0.536 | 0.614 | 0.498 | 0.539 |
| asap_dev/Beethoven__Piano_Sonatas__16-1__BuiJL02M | 0.690 | 0.677 | 0.692 | 0.696 | 0.608 | 0.651 | 0.696 | 0.612 | 0.652 |
| asap_dev/Beethoven__Piano_Sonatas__18-1__LeungR02M | 0.716 | 0.695 | 0.704 | 0.725 | 0.687 | 0.714 | 0.725 | 0.697 | 0.712 |
| asap_dev/Beethoven__Piano_Sonatas__5-1__Colafelice02M | 0.029 | 0.032 | 0.032 | 0.033 | 0.071 | 0.053 | 0.033 | 0.071 | 0.053 |
| asap_dev/Chopin__Polonaises__53__Chon08M | 0.716 | 0.703 | 0.715 | 0.727 | 0.542 | 0.580 | 0.721 | 0.584 | 0.625 |
| asap_dev/Liszt__Concert_Etude_S145__1__Kleisen06M | 0.216 | 0.191 | 0.199 | 0.215 | 0.159 | 0.154 | 0.215 | 0.169 | 0.164 |
| asap_dev/Liszt__Transcendental_Etudes__3__Huang14M | 0.424 | 0.406 | 0.413 | 0.421 | 0.340 | 0.383 | 0.421 | 0.357 | 0.390 |
| asap_dev/Schubert__Impromptu_op.90_D.899__4_no_repeat | 0.449 | 0.450 | 0.445 | 0.448 | 0.429 | 0.400 | 0.448 | 0.429 | 0.399 |
| asap_dev/Schumann__Toccata__DupreeF13M | 0.778 | 0.767 | 0.775 | 0.778 | 0.596 | 0.698 | 0.778 | 0.633 | 0.710 |
| asap_dev/Schumann__Toccata_repeat__WangY07M | 0.792 | 0.772 | 0.791 | 0.792 | 0.525 | 0.679 | 0.792 | 0.571 | 0.693 |
| asap_dev2/Bach__Prelude__bwv_874__BianF01M | 0.766 | 0.766 | 0.766 | 0.766 | 0.761 | 0.766 | 0.766 | 0.763 | 0.766 |
| asap_dev2/Beethoven__Piano_Sonatas__27-1__Ko05M | 0.488 | 0.476 | 0.486 | 0.492 | 0.386 | 0.413 | 0.492 | 0.397 | 0.426 |
| asap_dev2/Beethoven__Piano_Sonatas__4-1__Chon03M | 0.665 | 0.650 | 0.655 | 0.665 | 0.567 | 0.599 | 0.665 | 0.578 | 0.602 |
| asap_dev2/Chopin__Ballades__3__Ko11M | 0.526 | 0.525 | 0.527 | 0.522 | 0.353 | 0.391 | 0.522 | 0.383 | 0.415 |
| asap_dev2/Chopin__Barcarolle__LeeSH05M | 0.524 | 0.516 | 0.523 | 0.524 | 0.331 | 0.398 | 0.524 | 0.348 | 0.402 |
| asap_dev2/Chopin__Etudes_op_25__5__Levitsky10M | 0.089 | 0.085 | 0.087 | 0.089 | 0.085 | 0.069 | 0.089 | 0.089 | 0.069 |
| asap_dev2/Chopin__Scherzos__31__HuNY08M | 0.030 | 0.034 | 0.032 | 0.030 | 0.083 | 0.062 | 0.030 | 0.077 | 0.059 |
| asap_dev2/Liszt__Gran_Etudes_de_Paganini__2_La_campane | 0.002 | 0.001 | 0.002 | 0.002 | 0.002 | 0.003 | 0.002 | 0.003 | 0.003 |
| asap_dev2/Rachmaninoff__Preludes_op_23__4__ChenGuang12 | 0.299 | 0.277 | 0.293 | 0.295 | 0.225 | 0.240 | 0.295 | 0.228 | 0.242 |
| asap_dev2/Schubert__Moment_Musical_no_1__MunA10M | 0.452 | 0.419 | 0.442 | 0.451 | 0.293 | 0.347 | 0.451 | 0.307 | 0.366 |

## Choice rule

Rank by mean notevalue_acc; the best replaces pd_key_single only when (1) its mean notevalue_acc exceeds the baseline's by more than 0.01, (2) its mean voice_link_f1 is not more than 0.01 below the baseline's, (3) its mean subbeat_acc and barpos_acc equal the baseline's, (4) all its outputs on both sets and both tiers have 0 check problems and load in MuseScore. Within 0.005 of the best: key over pedal_outer over pedal, then single over sustain6 over sustain3.

| variant | mean notevalue_acc | 1: gain | 2: link F1 diff | 3: subbeat diff / barpos diff (pieces differing) | 4: outputs ok |
|---|---|---|---|---|---|
| pd_pedal_single | 0.464 | +0.0007 (fail) | -0.0006 (pass) | +0.0005 / +0.0007 (11 / 9) (fail) | 40/40 (pass) |
| pd_pedal_outer_single | 0.464 | +0.0005 (fail) | -0.0005 (pass) | +0.0002 / +0.0004 (10 / 8) (fail) | 40/40 (pass) |
| pd_key_single | 0.463 | +0.0000 (fail) | +0.0000 (pass) | +0.0000 / +0.0000 (0 / 0) (pass) | 40/40 (pass) |
| pd_key_sustain6 | 0.459 | -0.0043 (fail) | -0.0021 (pass) | +0.0000 / +0.0000 (0 / 0) (pass) | 40/40 (pass) |
| pd_key_sustain3 | 0.451 | -0.0124 (fail) | -0.0114 (fail) | +0.0000 / +0.0000 (0 / 0) (pass) | 40/40 (pass) |
| pd_pedal_outer_sustain6 | 0.414 | -0.0490 (fail) | -0.0815 (fail) | +0.0002 / +0.0004 (10 / 8) (fail) | 40/40 (pass) |
| pd_pedal_sustain6 | 0.407 | -0.0567 (fail) | -0.0935 (fail) | +0.0005 / +0.0007 (11 / 9) (fail) | 40/40 (pass) |
| pd_pedal_outer_sustain3 | 0.390 | -0.0736 (fail) | -0.1199 (fail) | +0.0002 / +0.0004 (10 / 8) (fail) | 40/40 (pass) |
| pd_pedal_sustain3 | 0.377 | -0.0866 (fail) | -0.1381 (fail) | +0.0005 / +0.0007 (11 / 9) (fail) | 40/40 (pass) |

Condition 3 note: the onsets (tick, pitch) of every variant equal those of pd_key_single; the sub-beat / bar-position values of the pedal variants differ only because two input notes of one pitch that quantise to the same tick collapse into one score note and the quantiser keeps the longer one, so a different `src` (a different reference label) survives when the lengths change. The rule was applied as written.

Trace of the rule:

- pd_key_single (within 0.005 of the best: pd_key_single, pd_key_sustain6, pd_pedal_single, pd_pedal_outer_single): kept (nothing replaces pd_key_single)

**Chosen: `pd_key_single`** (nothing replaces the previous default)

## Tier transkun (reading only, not used for the choice)

| variant | notevalue_acc | notevalue_acc_long | link P | link R | link F1 | voice 2 share | rests/100 | ties/100 | subbeat | barpos | checks ok | MuseScore ok |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| pd_key_single | 0.468 | 0.239 | 0.657 | 0.705 | 0.677 | 0.000 | 4.14 | 12.03 | 0.622 | 0.433 | 20/20 | 20/20 |
| pd_key_sustain3 | 0.460 | 0.268 | 0.661 | 0.689 | 0.671 | 0.075 | 9.34 | 16.06 | 0.622 | 0.433 | 20/20 | 20/20 |
| pd_key_sustain6 | 0.466 | 0.256 | 0.663 | 0.698 | 0.677 | 0.053 | 7.59 | 14.84 | 0.622 | 0.433 | 20/20 | 20/20 |
| pd_pedal_single | 0.469 | 0.245 | 0.657 | 0.705 | 0.676 | 0.000 | 2.43 | 13.59 | 0.623 | 0.434 | 20/20 | 20/20 |
| pd_pedal_sustain3 | 0.372 | 0.258 | 0.529 | 0.534 | 0.529 | 0.404 | 8.50 | 35.13 | 0.623 | 0.434 | 20/20 | 20/20 |
| pd_pedal_sustain6 | 0.406 | 0.265 | 0.574 | 0.585 | 0.577 | 0.348 | 8.20 | 31.31 | 0.623 | 0.434 | 20/20 | 20/20 |
| pd_pedal_outer_single | 0.469 | 0.245 | 0.657 | 0.705 | 0.676 | 0.000 | 2.50 | 13.51 | 0.623 | 0.433 | 20/20 | 20/20 |
| pd_pedal_outer_sustain3 | 0.388 | 0.265 | 0.554 | 0.550 | 0.549 | 0.392 | 8.39 | 31.52 | 0.623 | 0.433 | 20/20 | 20/20 |
| pd_pedal_outer_sustain6 | 0.415 | 0.266 | 0.589 | 0.596 | 0.590 | 0.334 | 8.16 | 28.39 | 0.623 | 0.433 | 20/20 | 20/20 |


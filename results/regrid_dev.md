# regrid: development reference run (stage 8a)

`beat_fix="regrid"` against today's default (`cmp_s3_60`: hybrid beats, compound auto at S3 >= 0.6), tier `gt`, scope `all`, on `data/asap_dev` and `data/asap_dev2` only (no test set).
**This only shows whether the option is harmless on rubato classical playing. No choice is made from it; `regrid` stays an explicit option and the defaults are unchanged.**

Source JSON: `results/regrid_runs/score_asap_dev_gt.json`, `results/regrid_runs/score_asap_dev2_gt.json` (produced by `scripts/eval_score.py --methods cmp_s3_60,regrid_s3_60 --scope all`). `gaps` = number of regridded gaps; `changed` = beats of the deduped tracker output with no regridded beat within 1 ms plus regridded beats with no tracker beat within 1 ms; `chk` = check problems (MusicXML checker), `ms` = MuseScore loads the MusicXML.

## asap_dev

| piece | gaps | changed | beat_f1 cmp / regrid | downbeat_f1 cmp / regrid | subbeat_acc cmp / regrid | barpos_acc cmp / regrid | barpos_equiv cmp / regrid | chk cmp / regrid | ms cmp / regrid |
|---|---|---|---|---|---|---|---|---|---|
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | 9 | 62 | 0.863 / 0.845 | 0.346 / 0.322 | 0.860 / 0.850 | 0.292 / 0.262 | 0.292 / 0.262 | 0 / 0 | True / True |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | 1 | 85 | 0.943 / 0.919 | 0.944 / 0.900 | 0.901 / 0.898 | 0.896 / 0.889 | 0.896 / 0.889 | 0 / 0 | True / True |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | 7 | 34 | 0.906 / 0.897 | 0.898 / 0.395 | 0.886 / 0.882 | 0.867 / 0.382 | 0.867 / 0.382 | 0 / 0 | True / True |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | 2 | 79 | 0.463 / 0.436 | 0.488 / 0.457 | 0.352 / 0.340 | 0.185 / 0.163 | 0.612 / 0.609 | 0 / 0 | True / True |
| Chopin__Polonaises__53__Chon08M | 11 | 153 | 0.831 / 0.825 | 0.786 / 0.277 | 0.837 / 0.840 | 0.801 / 0.305 | 0.801 / 0.305 | 0 / 0 | True / True |
| Liszt__Concert_Etude_S145__1__Kleisen06M | 6 | 113 | 0.643 / 0.642 | 0.373 / 0.271 | 0.472 / 0.498 | 0.209 / 0.172 | 0.404 / 0.348 | 0 / 0 | True / True |
| Liszt__Transcendental_Etudes__3__Huang14M | 2 | 218 | 0.443 / 0.321 | 0.335 / 0.189 | 0.379 / 0.336 | 0.235 / 0.219 | 0.246 / 0.219 | 0 / 0 | True / True |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | 5 | 578 | 0.774 / 0.656 | 0.669 / 0.339 | 0.540 / 0.585 | 0.371 / 0.281 | 0.438 / 0.281 | 0 / 0 | True / True |
| Schumann__Toccata__DupreeF13M | 6 | 34 | 0.782 / 0.772 | 0.740 / 0.534 | 0.776 / 0.774 | 0.755 / 0.571 | 0.755 / 0.571 | 0 / 0 | True / True |
| Schumann__Toccata_repeat__WangY07M | 6 | 84 | 0.776 / 0.762 | 0.693 / 0.394 | 0.768 / 0.762 | 0.667 / 0.362 | 0.667 / 0.362 | 0 / 0 | True / True |

means over the set: beat_f1 0.7423 -> 0.7075; downbeat_f1 0.6272 -> 0.4076; subbeat_acc 0.6772 -> 0.6765; barpos_acc 0.5278 -> 0.3607; barpos_equiv 0.5978 -> 0.4229

## asap_dev2

| piece | gaps | changed | beat_f1 cmp / regrid | downbeat_f1 cmp / regrid | subbeat_acc cmp / regrid | barpos_acc cmp / regrid | barpos_equiv cmp / regrid | chk cmp / regrid | ms cmp / regrid |
|---|---|---|---|---|---|---|---|---|---|
| Bach__Prelude__bwv_874__BianF01M | 0 | 0 | 0.996 / 0.996 | 0.671 / 0.671 | 0.967 / 0.967 | 0.479 / 0.479 | 0.967 / 0.967 | 0 / 0 | True / True |
| Beethoven__Piano_Sonatas__27-1__Ko05M | 5 | 758 | 0.748 / 0.622 | 0.661 / 0.465 | 0.687 / 0.654 | 0.570 / 0.525 | 0.570 / 0.525 | 0 / 0 | True / True |
| Beethoven__Piano_Sonatas__4-1__Chon03M | 6 | 51 | 0.861 / 0.853 | 0.714 / 0.291 | 0.767 / 0.763 | 0.640 / 0.200 | 0.640 / 0.385 | 0 / 0 | True / True |
| Chopin__Ballades__3__Ko11M | 11 | 186 | 0.675 / 0.640 | 0.633 / 0.505 | 0.590 / 0.574 | 0.525 / 0.449 | 0.525 / 0.449 | 0 / 0 | True / True |
| Chopin__Barcarolle__LeeSH05M | 8 | 141 | 0.583 / 0.541 | 0.318 / 0.251 | 0.635 / 0.573 | 0.265 / 0.201 | 0.542 / 0.414 | 0 / 0 | True / True |
| Chopin__Etudes_op_25__5__Levitsky10M | 6 | 144 | 0.479 / 0.381 | 0.385 / 0.321 | 0.280 / 0.218 | 0.149 / 0.098 | 0.340 / 0.326 | 0 / 0 | True / True |
| Chopin__Scherzos__31__HuNY08M | 11 | 369 | 0.447 / 0.430 | 0.514 / 0.456 | 0.374 / 0.392 | 0.178 / 0.187 | 0.675 / 0.187 | 0 / 0 | True / True |
| Liszt__Gran_Etudes_de_Paganini__2_La_campanella__BuiJL03M | 2 | 603 | 0.434 / 0.348 | 0.538 / 0.342 | 0.216 / 0.214 | 0.115 / 0.090 | 0.374 / 0.416 | 0 / 0 | True / True |
| Rachmaninoff__Preludes_op_23__4__ChenGuang12M | 3 | 92 | 0.470 / 0.447 | 0.230 / 0.206 | 0.474 / 0.462 | 0.170 / 0.160 | 0.191 / 0.190 | 0 / 0 | True / True |
| Schubert__Moment_Musical_no_1__MunA10M | 9 | 58 | 0.738 / 0.708 | 0.342 / 0.269 | 0.640 / 0.623 | 0.247 / 0.222 | 0.247 / 0.222 | 0 / 0 | True / True |

means over the set: beat_f1 0.6430 -> 0.5964; downbeat_f1 0.5004 -> 0.3776; subbeat_acc 0.5630 -> 0.5440; barpos_acc 0.3338 -> 0.2611; barpos_equiv 0.5071 -> 0.4081

## Both sets together (20 pieces)

| metric | cmp_s3_60 | regrid_s3_60 |
|---|---|---|
| mean beat_f1 | 0.6926 | 0.6519 |
| mean downbeat_f1 | 0.5638 | 0.3926 |
| mean subbeat_acc | 0.6201 | 0.6103 |
| mean barpos_acc | 0.4308 | 0.3109 |
| mean barpos_equiv | 0.5524 | 0.4155 |

- pieces with at least one gap: 19 of 20
- pieces whose written score metrics differ at all: 19 of 20
- pieces with no gap at all (output identical to `cmp_s3_60`): 1
- total gaps: 116; total beats changed: 3842 of 10815 tracker beats
- check problems total: cmp 0, regrid 0; MuseScore load failures: cmp 0, regrid 0
- per-piece lists of changed pieces (beat_f1 delta): Beethoven__Piano_Sonat -0.018, Beethoven__Piano_Sonat -0.024, Beethoven__Piano_Sonat -0.009, Beethoven__Piano_Sonat -0.028, Chopin__Polonaises__53 -0.006, Liszt__Concert_Etude_S -0.000, Liszt__Transcendental_ -0.121, Schubert__Impromptu_op -0.118, Schumann__Toccata__Dup -0.010, Schumann__Toccata_repe -0.014, Beethoven__Piano_Sonat -0.126, Beethoven__Piano_Sonat -0.008, Chopin__Ballades__3__K -0.035, Chopin__Barcarolle__Le -0.042, Chopin__Etudes_op_25__ -0.098, Chopin__Scherzos__31__ -0.017, Liszt__Gran_Etudes_de_ -0.087, Rachmaninoff__Preludes -0.022, Schubert__Moment_Music -0.030

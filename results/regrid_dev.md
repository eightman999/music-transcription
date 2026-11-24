# regrid: development reference run (stage 8a, re-run after stage 8b)

`beat_fix="regrid"` against today's default (`cmp_s3_60`: hybrid beats, compound auto at S3 >= 0.6), tier `gt`, scope `all`, on `data/asap_dev` and `data/asap_dev2` only (no test set).
**This only shows whether the option is harmless on rubato classical playing. No choice is made from it; `regrid` stays an explicit option and the defaults are unchanged.**
**The stage 8b waypoint rule (tracker beats inside a gap kept as waypoints, downbeats on waypoints kept) was designed after looking at one recording and has no independent validation.**

Before stage 8b (stage 8a, 20 pieces): mean beat_f1 0.6926 -> 0.6519, downbeat_f1 0.5638 -> 0.3926, subbeat_acc 0.6201 -> 0.6103, barpos_acc 0.4308 -> 0.3109, barpos_equiv 0.5524 -> 0.4155 (cmp_s3_60 -> regrid_s3_60; 116 gaps, 3842 of 10815 tracker beats changed).

Source JSON: `results/regrid_runs/score_asap_dev_gt.json`, `results/regrid_runs/score_asap_dev2_gt.json` (`scripts/eval_score.py --methods cmp_s3_60,regrid_s3_60 --scope all`). `gaps` = regridded gaps; `changed` = beats of the deduped tracker output with no regridded beat within 1 ms plus regridded beats with no tracker beat within 1 ms; `chk` = check problems; `ms` = MuseScore loads the MusicXML.

## asap_dev

| piece | gaps | changed | beat_f1 cmp / regrid | downbeat_f1 cmp / regrid | subbeat_acc cmp / regrid | barpos_acc cmp / regrid | barpos_equiv cmp / regrid | chk | ms |
|---|---|---|---|---|---|---|---|---|
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | 9 | 24 | 0.863 / 0.850 | 0.346 / 0.343 | 0.860 / 0.857 | 0.292 / 0.300 | 0.292 / 0.300 | 0 / 0 | True / True |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | 1 | 38 | 0.943 / 0.959 | 0.944 / 0.934 | 0.901 / 0.915 | 0.896 / 0.905 | 0.896 / 0.905 | 0 / 0 | True / True |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | 7 | 9 | 0.906 / 0.903 | 0.898 / 0.394 | 0.886 / 0.886 | 0.867 / 0.387 | 0.867 / 0.387 | 0 / 0 | True / True |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | 2 | 35 | 0.463 / 0.441 | 0.488 / 0.466 | 0.352 / 0.340 | 0.185 / 0.167 | 0.612 / 0.609 | 0 / 0 | True / True |
| Chopin__Polonaises__53__Chon08M | 11 | 144 | 0.831 / 0.824 | 0.786 / 0.374 | 0.837 / 0.841 | 0.801 / 0.423 | 0.801 / 0.423 | 0 / 0 | True / True |
| Liszt__Concert_Etude_S145__1__Kleisen06M | 6 | 66 | 0.643 / 0.639 | 0.373 / 0.249 | 0.472 / 0.487 | 0.209 / 0.145 | 0.404 / 0.288 | 0 / 0 | True / True |
| Liszt__Transcendental_Etudes__3__Huang14M | 2 | 127 | 0.443 / 0.350 | 0.335 / 0.165 | 0.379 / 0.348 | 0.235 / 0.217 | 0.246 / 0.217 | 0 / 0 | True / True |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | 5 | 348 | 0.774 / 0.771 | 0.669 / 0.431 | 0.540 / 0.724 | 0.371 / 0.324 | 0.438 / 0.324 | 0 / 0 | True / True |
| Schumann__Toccata__DupreeF13M | 6 | 26 | 0.782 / 0.782 | 0.740 / 0.544 | 0.776 / 0.778 | 0.755 / 0.577 | 0.755 / 0.577 | 0 / 0 | True / True |
| Schumann__Toccata_repeat__WangY07M | 6 | 47 | 0.776 / 0.789 | 0.693 / 0.498 | 0.768 / 0.785 | 0.667 / 0.505 | 0.667 / 0.505 | 0 / 0 | True / True |

means over the set: beat_f1 0.7423 -> 0.7309; downbeat_f1 0.6272 -> 0.4398; subbeat_acc 0.6772 -> 0.6961; barpos_acc 0.5278 -> 0.3950; barpos_equiv 0.5978 -> 0.4535

## asap_dev2

| piece | gaps | changed | beat_f1 cmp / regrid | downbeat_f1 cmp / regrid | subbeat_acc cmp / regrid | barpos_acc cmp / regrid | barpos_equiv cmp / regrid | chk | ms |
|---|---|---|---|---|---|---|---|---|
| Bach__Prelude__bwv_874__BianF01M | 0 | 0 | 0.996 / 0.996 | 0.671 / 0.671 | 0.967 / 0.967 | 0.479 / 0.479 | 0.967 / 0.967 | 0 / 0 | True / True |
| Beethoven__Piano_Sonatas__27-1__Ko05M | 5 | 448 | 0.748 / 0.663 | 0.661 / 0.463 | 0.687 / 0.669 | 0.570 / 0.493 | 0.570 / 0.493 | 0 / 0 | True / True |
| Beethoven__Piano_Sonatas__4-1__Chon03M | 6 | 30 | 0.861 / 0.855 | 0.714 / 0.291 | 0.767 / 0.764 | 0.640 / 0.201 | 0.640 / 0.386 | 0 / 0 | True / True |
| Chopin__Ballades__3__Ko11M | 11 | 68 | 0.675 / 0.664 | 0.633 / 0.404 | 0.590 / 0.582 | 0.525 / 0.364 | 0.525 / 0.364 | 0 / 0 | True / True |
| Chopin__Barcarolle__LeeSH05M | 8 | 57 | 0.583 / 0.565 | 0.318 / 0.286 | 0.635 / 0.617 | 0.265 / 0.233 | 0.542 / 0.481 | 0 / 0 | True / True |
| Chopin__Etudes_op_25__5__Levitsky10M | 6 | 82 | 0.479 / 0.403 | 0.385 / 0.315 | 0.280 / 0.229 | 0.149 / 0.096 | 0.340 / 0.328 | 0 / 0 | True / True |
| Chopin__Scherzos__31__HuNY08M | 11 | 158 | 0.447 / 0.448 | 0.514 / 0.478 | 0.374 / 0.366 | 0.178 / 0.173 | 0.675 / 0.617 | 0 / 0 | True / True |
| Liszt__Gran_Etudes_de_Paganini__2_La_campanella__BuiJL03M | 2 | 305 | 0.434 / 0.397 | 0.538 / 0.367 | 0.216 / 0.241 | 0.115 / 0.097 | 0.374 / 0.451 | 0 / 0 | True / True |
| Rachmaninoff__Preludes_op_23__4__ChenGuang12M | 3 | 13 | 0.470 / 0.469 | 0.230 / 0.205 | 0.474 / 0.473 | 0.170 / 0.163 | 0.191 / 0.197 | 0 / 0 | True / True |
| Schubert__Moment_Musical_no_1__MunA10M | 9 | 26 | 0.738 / 0.717 | 0.342 / 0.289 | 0.640 / 0.631 | 0.247 / 0.227 | 0.247 / 0.227 | 0 / 0 | True / True |

means over the set: beat_f1 0.6430 -> 0.6176; downbeat_f1 0.5004 -> 0.3768; subbeat_acc 0.5630 -> 0.5537; barpos_acc 0.3338 -> 0.2526; barpos_equiv 0.5071 -> 0.4512

## Both sets together (20 pieces)

| metric | cmp_s3_60 | regrid_s3_60 |
|---|---|---|
| mean beat_f1 | 0.6926 | 0.6742 |
| mean downbeat_f1 | 0.5638 | 0.4083 |
| mean subbeat_acc | 0.6201 | 0.6249 |
| mean barpos_acc | 0.4308 | 0.3238 |
| mean barpos_equiv | 0.5524 | 0.4523 |

- pieces with at least one gap: 19 of 20
- pieces whose written score metrics differ at all: 19 of 20
- total gaps: 116; total beats changed: 2051 of 10815 tracker beats
- check problems total: cmp 0, regrid 0; MuseScore load failures: cmp 0, regrid 0
- pieces whose downbeat F1 drops by more than 0.05: 13: Beethoven__Piano_Sonatas__18-1__LeungR02M 0.898 -> 0.394; Chopin__Polonaises__53__Chon08M 0.786 -> 0.374; Liszt__Concert_Etude_S145__1__Kleisen06M 0.373 -> 0.249; Liszt__Transcendental_Etudes__3__Huang14M 0.335 -> 0.165; Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M 0.669 -> 0.431; Schumann__Toccata__DupreeF13M 0.740 -> 0.544; Schumann__Toccata_repeat__WangY07M 0.693 -> 0.498; Beethoven__Piano_Sonatas__27-1__Ko05M 0.661 -> 0.463; Beethoven__Piano_Sonatas__4-1__Chon03M 0.714 -> 0.291; Chopin__Ballades__3__Ko11M 0.633 -> 0.404; Chopin__Etudes_op_25__5__Levitsky10M 0.385 -> 0.315; Liszt__Gran_Etudes_de_Paganini__2_La_campanella__BuiJL03M 0.538 -> 0.367; Schubert__Moment_Musical_no_1__MunA10M 0.342 -> 0.289

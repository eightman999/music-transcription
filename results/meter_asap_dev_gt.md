# Compound-meter switch on asap_dev (tier: gt, scope: all)

Scope `all`: stage 7b definitions (a 6/8 / 9/8 / 12/8 reference has the grid 0, 2, .. 10; bar position counts dotted-quarter beats). Means are macro means over all 10 pieces. `ts_equiv`: same beats per bar and same kind (compound or simple) as the reference. `notevalue_acc` comes from `eval_readability.py` (scope all), `-` where it was not run. `oracle_compound` = annotated beats, compound=True for compound references only; `rd_default_compound_on` = default beats, compound=True for every piece.

| Piece | reference | Method | beat F1 | downbeat F1 | time sig | ts_exact | ts_equiv | sub-beat acc | bar-pos acc (n, offgrid) | notevalue acc | checks | MuseScore loads |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | 3/8 | oracle | 1.000 | 1.000 | 3/4 | no | yes | 0.977 | 0.977 (3065, 22) | 0.650 | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | 2/4 | oracle | 1.000 | 1.000 | 2/4 | yes | yes | 0.978 | 0.978 (3180, 13) | 0.700 | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | 3/4 | oracle | 1.000 | 1.000 | 3/4 | yes | yes | 0.972 | 0.972 (3055, 151) | 0.773 | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | 3/4 | oracle | 1.000 | 1.000 | 3/4 | yes | yes | 0.967 | 0.967 (2033, 24) | 0.748 | OK | yes |
| Chopin__Polonaises__53__Chon08M | 3/4 | oracle | 1.000 | 1.000 | 3/4 | yes | yes | 0.961 | 0.961 (4894, 510) | 0.774 | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | 4/4 | oracle | 1.000 | 1.000 | 4/4 | yes | yes | 0.739 | 0.739 (2349, 559) | 0.294 | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | 6/8 | oracle | 1.000 | 1.000 | 2/4 | no | no | 0.847 | 0.847 (1593, 5) | 0.584 | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | 3/4 | oracle | 1.000 | 1.000 | 3/4 | yes | yes | 0.976 | 0.976 (4039, 0) | 0.792 | OK | yes |
| Schumann__Toccata__DupreeF13M | 2/4 | oracle | 1.000 | 1.000 | 2/4 | yes | yes | 0.989 | 0.989 (5783, 10) | 0.805 | OK | yes |
| Schumann__Toccata_repeat__WangY07M | 2/4 | oracle | 1.000 | 1.000 | 2/4 | yes | yes | 0.987 | 0.987 (7775, 13) | 0.808 | OK | yes |
| **mean** | | **oracle** | 1.000 | 1.000 | | 8/10 | 9/10 | 0.939 | 0.939 (37766, 1307) | 0.693 (n=10) | 0 problems / 0 pieces | 10/10 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | 3/8 | ours_default | 0.863 | 0.346 | 2/4 | no | no | 0.860 | 0.292 (3065, 22) | 0.616 | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | 2/4 | ours_default | 0.943 | 0.944 | 2/4 | yes | yes | 0.901 | 0.896 (3180, 13) | 0.690 | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | 3/4 | ours_default | 0.906 | 0.898 | 3/4 | yes | yes | 0.886 | 0.867 (3055, 151) | 0.716 | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | 3/4 | ours_default | 0.463 | 0.488 | 2/4 | no | no | 0.370 | 0.197 (2033, 24) | 0.054 | OK | yes |
| Chopin__Polonaises__53__Chon08M | 3/4 | ours_default | 0.831 | 0.786 | 3/4 | yes | yes | 0.837 | 0.801 (4894, 510) | 0.716 | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | 4/4 | ours_default | 0.643 | 0.373 | 2/4 | no | no | 0.472 | 0.209 (2349, 559) | 0.216 | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | 6/8 | ours_default | 0.443 | 0.335 | 2/4 | no | no | 0.347 | 0.213 (1593, 5) | 0.264 | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | 3/4 | ours_default | 0.774 | 0.669 | 3/4 | yes | yes | 0.540 | 0.371 (4039, 0) | 0.449 | OK | yes |
| Schumann__Toccata__DupreeF13M | 2/4 | ours_default | 0.782 | 0.740 | 2/4 | yes | yes | 0.776 | 0.755 (5783, 10) | 0.778 | OK | yes |
| Schumann__Toccata_repeat__WangY07M | 2/4 | ours_default | 0.776 | 0.693 | 2/4 | yes | yes | 0.768 | 0.667 (7775, 13) | 0.792 | OK | yes |
| **mean** | | **ours_default** | 0.742 | 0.627 | | 6/10 | 6/10 | 0.676 | 0.527 (37766, 1307) | 0.529 (n=10) | 0 problems / 0 pieces | 10/10 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | 3/8 | oracle_compound | 1.000 | 1.000 | 3/4 | no | yes | 0.977 | 0.977 (3065, 22) | 0.650 | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | 2/4 | oracle_compound | 1.000 | 1.000 | 2/4 | yes | yes | 0.978 | 0.978 (3180, 13) | 0.700 | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | 3/4 | oracle_compound | 1.000 | 1.000 | 3/4 | yes | yes | 0.972 | 0.972 (3055, 151) | 0.773 | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | 3/4 | oracle_compound | 1.000 | 1.000 | 3/4 | yes | yes | 0.967 | 0.967 (2033, 24) | 0.748 | OK | yes |
| Chopin__Polonaises__53__Chon08M | 3/4 | oracle_compound | 1.000 | 1.000 | 3/4 | yes | yes | 0.961 | 0.961 (4894, 510) | 0.774 | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | 4/4 | oracle_compound | 1.000 | 1.000 | 4/4 | yes | yes | 0.739 | 0.739 (2349, 559) | 0.294 | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | 6/8 | oracle_compound | 1.000 | 1.000 | 6/8 | yes | yes | 0.989 | 0.989 (1593, 5) | 0.738 | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | 3/4 | oracle_compound | 1.000 | 1.000 | 3/4 | yes | yes | 0.976 | 0.976 (4039, 0) | 0.792 | OK | yes |
| Schumann__Toccata__DupreeF13M | 2/4 | oracle_compound | 1.000 | 1.000 | 2/4 | yes | yes | 0.989 | 0.989 (5783, 10) | 0.805 | OK | yes |
| Schumann__Toccata_repeat__WangY07M | 2/4 | oracle_compound | 1.000 | 1.000 | 2/4 | yes | yes | 0.987 | 0.987 (7775, 13) | 0.808 | OK | yes |
| **mean** | | **oracle_compound** | 1.000 | 1.000 | | 9/10 | 10/10 | 0.953 | 0.953 (37766, 1307) | 0.708 (n=10) | 0 problems / 0 pieces | 10/10 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | 3/8 | rd_default_compound_on | 0.863 | 0.346 | 6/8 | no | no | 0.608 | 0.205 (3065, 22) | 0.369 | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | 2/4 | rd_default_compound_on | 0.943 | 0.944 | 6/8 | no | no | 0.554 | 0.550 (3180, 13) | 0.180 | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | 3/4 | rd_default_compound_on | 0.906 | 0.898 | 9/8 | no | no | 0.686 | 0.674 (3055, 151) | 0.369 | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | 3/4 | rd_default_compound_on | 0.463 | 0.488 | 6/8 | no | no | 0.352 | 0.185 (2033, 24) | 0.029 | OK | yes |
| Chopin__Polonaises__53__Chon08M | 3/4 | rd_default_compound_on | 0.831 | 0.786 | 9/8 | no | no | 0.600 | 0.573 (4894, 510) | 0.226 | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | 4/4 | rd_default_compound_on | 0.643 | 0.373 | 6/8 | no | no | 0.536 | 0.238 (2349, 559) | 0.581 | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | 6/8 | rd_default_compound_on | 0.443 | 0.335 | 6/8 | yes | yes | 0.379 | 0.235 (1593, 5) | 0.424 | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | 3/4 | rd_default_compound_on | 0.774 | 0.669 | 9/8 | no | no | 0.402 | 0.264 (4039, 0) | 0.108 | OK | yes |
| Schumann__Toccata__DupreeF13M | 2/4 | rd_default_compound_on | 0.782 | 0.740 | 6/8 | no | no | 0.391 | 0.380 (5783, 10) | 0.040 | OK | yes |
| Schumann__Toccata_repeat__WangY07M | 2/4 | rd_default_compound_on | 0.776 | 0.693 | 6/8 | no | no | 0.389 | 0.340 (7775, 13) | 0.027 | OK | yes |
| **mean** | | **rd_default_compound_on** | 0.742 | 0.627 | | 1/10 | 1/10 | 0.490 | 0.365 (37766, 1307) | 0.235 (n=10) | 0 problems / 0 pieces | 10/10 |

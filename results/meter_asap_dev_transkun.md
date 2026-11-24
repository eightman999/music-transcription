# Compound-meter switch on asap_dev (tier: transkun, scope: all)

Scope `all`: stage 7b definitions (a 6/8 / 9/8 / 12/8 reference has the grid 0, 2, .. 10; bar position counts dotted-quarter beats). Means are macro means over all 10 pieces. `ts_equiv`: same beats per bar and same kind (compound or simple) as the reference. `notevalue_acc` comes from `eval_readability.py` (scope all), `-` where it was not run. `oracle_compound` = annotated beats, compound=True for compound references only; `rd_default_compound_on` = default beats, compound=True for every piece.

| Piece | reference | Method | beat F1 | downbeat F1 | time sig | ts_exact | ts_equiv | sub-beat acc | bar-pos acc (n, offgrid) | notevalue acc | checks | MuseScore loads |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | 3/8 | oracle | 1.000 | 1.000 | 3/4 | no | yes | 0.978 | 0.978 (2990, 22) | 0.660 | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | 2/4 | oracle | 1.000 | 1.000 | 2/4 | yes | yes | 0.979 | 0.979 (3114, 13) | 0.702 | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | 3/4 | oracle | 1.000 | 1.000 | 3/4 | yes | yes | 0.971 | 0.971 (3047, 150) | 0.777 | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | 3/4 | oracle | 1.000 | 1.000 | 3/4 | yes | yes | 0.966 | 0.966 (2022, 24) | 0.752 | OK | yes |
| Chopin__Polonaises__53__Chon08M | 3/4 | oracle | 1.000 | 1.000 | 3/4 | yes | yes | 0.961 | 0.961 (4712, 486) | 0.778 | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | 4/4 | oracle | 1.000 | 1.000 | 4/4 | yes | yes | 0.749 | 0.749 (2286, 538) | 0.323 | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | 6/8 | oracle | 1.000 | 1.000 | 2/4 | no | no | 0.846 | 0.846 (1566, 5) | 0.572 | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | 3/4 | oracle | 1.000 | 1.000 | 3/4 | yes | yes | 0.976 | 0.976 (3938, 0) | 0.798 | OK | yes |
| Schumann__Toccata__DupreeF13M | 2/4 | oracle | 1.000 | 1.000 | 2/4 | yes | yes | 0.993 | 0.993 (5609, 10) | 0.805 | OK | yes |
| Schumann__Toccata_repeat__WangY07M | 2/4 | oracle | 1.000 | 1.000 | 2/4 | yes | yes | 0.990 | 0.990 (7459, 13) | 0.806 | OK | yes |
| **mean** | | **oracle** | 1.000 | 1.000 | | 8/10 | 9/10 | 0.941 | 0.941 (36743, 1261) | 0.697 (n=10) | 0 problems / 0 pieces | 10/10 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | 3/8 | ours_default | 0.863 | 0.346 | 2/4 | no | no | 0.863 | 0.295 (2990, 22) | 0.625 | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | 2/4 | ours_default | 0.943 | 0.944 | 2/4 | yes | yes | 0.907 | 0.902 (3114, 13) | 0.690 | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | 3/4 | ours_default | 0.906 | 0.898 | 3/4 | yes | yes | 0.886 | 0.866 (3047, 150) | 0.723 | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | 3/4 | ours_default | 0.463 | 0.488 | 2/4 | no | no | 0.370 | 0.197 (2022, 24) | 0.052 | OK | yes |
| Chopin__Polonaises__53__Chon08M | 3/4 | ours_default | 0.831 | 0.786 | 3/4 | yes | yes | 0.838 | 0.800 (4712, 486) | 0.721 | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | 4/4 | ours_default | 0.643 | 0.373 | 2/4 | no | no | 0.481 | 0.214 (2286, 538) | 0.228 | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | 6/8 | ours_default | 0.443 | 0.335 | 2/4 | no | no | 0.352 | 0.216 (1566, 5) | 0.267 | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | 3/4 | ours_default | 0.774 | 0.669 | 3/4 | yes | yes | 0.546 | 0.379 (3938, 0) | 0.460 | OK | yes |
| Schumann__Toccata__DupreeF13M | 2/4 | ours_default | 0.782 | 0.740 | 2/4 | yes | yes | 0.773 | 0.751 (5609, 10) | 0.779 | OK | yes |
| Schumann__Toccata_repeat__WangY07M | 2/4 | ours_default | 0.776 | 0.693 | 2/4 | yes | yes | 0.767 | 0.666 (7459, 13) | 0.790 | OK | yes |
| **mean** | | **ours_default** | 0.742 | 0.627 | | 6/10 | 6/10 | 0.678 | 0.529 (36743, 1261) | 0.534 (n=10) | 0 problems / 0 pieces | 10/10 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | 3/8 | oracle_compound | 1.000 | 1.000 | 3/4 | no | yes | 0.978 | 0.978 (2990, 22) | 0.660 | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | 2/4 | oracle_compound | 1.000 | 1.000 | 2/4 | yes | yes | 0.979 | 0.979 (3114, 13) | 0.702 | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | 3/4 | oracle_compound | 1.000 | 1.000 | 3/4 | yes | yes | 0.971 | 0.971 (3047, 150) | 0.777 | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | 3/4 | oracle_compound | 1.000 | 1.000 | 3/4 | yes | yes | 0.966 | 0.966 (2022, 24) | 0.752 | OK | yes |
| Chopin__Polonaises__53__Chon08M | 3/4 | oracle_compound | 1.000 | 1.000 | 3/4 | yes | yes | 0.961 | 0.961 (4712, 486) | 0.778 | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | 4/4 | oracle_compound | 1.000 | 1.000 | 4/4 | yes | yes | 0.749 | 0.749 (2286, 538) | 0.323 | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | 6/8 | oracle_compound | 1.000 | 1.000 | 6/8 | yes | yes | 0.993 | 0.993 (1566, 5) | 0.747 | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | 3/4 | oracle_compound | 1.000 | 1.000 | 3/4 | yes | yes | 0.976 | 0.976 (3938, 0) | 0.798 | OK | yes |
| Schumann__Toccata__DupreeF13M | 2/4 | oracle_compound | 1.000 | 1.000 | 2/4 | yes | yes | 0.993 | 0.993 (5609, 10) | 0.805 | OK | yes |
| Schumann__Toccata_repeat__WangY07M | 2/4 | oracle_compound | 1.000 | 1.000 | 2/4 | yes | yes | 0.990 | 0.990 (7459, 13) | 0.806 | OK | yes |
| **mean** | | **oracle_compound** | 1.000 | 1.000 | | 9/10 | 10/10 | 0.956 | 0.956 (36743, 1261) | 0.715 (n=10) | 0 problems / 0 pieces | 10/10 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | 3/8 | rd_default_compound_on | 0.863 | 0.346 | 6/8 | no | no | 0.618 | 0.207 (2990, 22) | 0.373 | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | 2/4 | rd_default_compound_on | 0.943 | 0.944 | 6/8 | no | no | 0.559 | 0.556 (3114, 13) | 0.183 | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | 3/4 | rd_default_compound_on | 0.906 | 0.898 | 9/8 | no | no | 0.689 | 0.676 (3047, 150) | 0.379 | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | 3/4 | rd_default_compound_on | 0.463 | 0.488 | 6/8 | no | no | 0.353 | 0.184 (2022, 24) | 0.030 | OK | yes |
| Chopin__Polonaises__53__Chon08M | 3/4 | rd_default_compound_on | 0.831 | 0.786 | 9/8 | no | no | 0.601 | 0.573 (4712, 486) | 0.242 | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | 4/4 | rd_default_compound_on | 0.643 | 0.373 | 6/8 | no | no | 0.542 | 0.237 (2286, 538) | 0.590 | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | 6/8 | rd_default_compound_on | 0.443 | 0.335 | 6/8 | yes | yes | 0.383 | 0.238 (1566, 5) | 0.420 | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | 3/4 | rd_default_compound_on | 0.774 | 0.669 | 9/8 | no | no | 0.407 | 0.270 (3938, 0) | 0.112 | OK | yes |
| Schumann__Toccata__DupreeF13M | 2/4 | rd_default_compound_on | 0.782 | 0.740 | 6/8 | no | no | 0.394 | 0.383 (5609, 10) | 0.044 | OK | yes |
| Schumann__Toccata_repeat__WangY07M | 2/4 | rd_default_compound_on | 0.776 | 0.693 | 6/8 | no | no | 0.396 | 0.347 (7459, 13) | 0.031 | OK | yes |
| **mean** | | **rd_default_compound_on** | 0.742 | 0.627 | | 1/10 | 1/10 | 0.494 | 0.367 (36743, 1261) | 0.240 (n=10) | 0 problems / 0 pieces | 10/10 |

# Score writing on asap_dev (tier: gt)
Input notes: ground-truth performance. Label coverage (labelled / input): Beethoven 96.6%, Beethoven 97.8%, Beethoven 98.3%, Beethoven 97.4%, Chopin 86.1%, Liszt 88.2%, Liszt 83.6%, Schubert 94.3%, Schumann 93.8%, Schumann 94.2%.
Mean rows are macro means over pieces. 'ours_audio_final0' is trained on the pieces that have a fold (optimistic reference, not for decisions). Time sig / key: method value, ✓ = equals annotation, key as fifths (difference to annotation).

## 可読性の変種 (stage 6c)

| Piece | Method | beat F1 | downbeat F1 | time sig | key | hand acc (n, coverage) | sub-beat acc | bar-pos acc (n) | checks | MuseScore loads |
|---|---|---|---|---|---|---|---|---|---|---|
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | cmp_s3_60 | 0.863 | 0.346 | 2/4 ✗ | -4 (+0) ✓ | 0.913 (3080, 0.998) | 0.860 | 0.292 (3065) | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | cmp_s3_60 | 0.943 | 0.944 | 2/4 ✓ | +1 (+0) ✓ | 0.795 (3193, 1.000) | 0.901 | 0.896 (3180) | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | cmp_s3_60 | 0.906 | 0.898 | 3/4 ✓ | -3 (+0) ✓ | 0.868 (3206, 1.000) | 0.886 | 0.867 (3055) | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | cmp_s3_60 | 0.463 | 0.488 | 6/8 ✗ | -3 (+0) ✓ | 0.903 (2056, 1.000) | 0.352 | 0.185 (2033) | OK | yes |
| Chopin__Polonaises__53__Chon08M | cmp_s3_60 | 0.831 | 0.786 | 3/4 ✓ | -4 (+0) ✓ | 0.888 (5261, 0.974) | 0.837 | 0.801 (4894) | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | cmp_s3_60 | 0.643 | 0.373 | 2/4 ✗ | -5 (+0) ✓ | 0.910 (2856, 0.982) | 0.472 | 0.209 (2349) | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | cmp_s3_60 | 0.443 | 0.335 | 6/8 ✓ | -1 (+0) ✓ | 0.877 (1596, 0.999) | 0.379 | 0.235 (1593) | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | cmp_s3_60 | 0.774 | 0.669 | 3/4 ✓ | -4 (+0) ✓ | 0.907 (3960, 0.980) | 0.540 | 0.371 (4039) | OK | yes |
| Schumann__Toccata__DupreeF13M | cmp_s3_60 | 0.782 | 0.740 | 2/4 ✓ | +0 (+0) ✓ | 0.893 (5787, 0.999) | 0.776 | 0.755 (5783) | OK | yes |
| Schumann__Toccata_repeat__WangY07M | cmp_s3_60 | 0.776 | 0.693 | 2/4 ✓ | +0 (+0) ✓ | 0.891 (7774, 0.998) | 0.768 | 0.667 (7775) | OK | yes |
| **mean** | **cmp_s3_60** | 0.742 | 0.627 | 7/10 | 10/10 | 0.884 (38769, 0.993) | 0.677 | 0.528 (37766) | 0 problems / 0 pieces | 10/10 |
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | regrid_s3_60 | 0.850 | 0.343 | 2/4 ✗ | -4 (+0) ✓ | 0.913 (3080, 0.998) | 0.857 | 0.300 (3065) | OK | yes |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | regrid_s3_60 | 0.955 | 0.897 | 2/4 ✓ | +1 (+0) ✓ | 0.795 (3193, 1.000) | 0.915 | 0.890 (3180) | OK | yes |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | regrid_s3_60 | 0.903 | 0.394 | 3/4 ✓ | -3 (+0) ✓ | 0.868 (3206, 1.000) | 0.886 | 0.387 (3055) | OK | yes |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | regrid_s3_60 | 0.441 | 0.466 | 6/8 ✗ | -3 (+0) ✓ | 0.903 (2056, 1.000) | 0.340 | 0.167 (2033) | OK | yes |
| Chopin__Polonaises__53__Chon08M | regrid_s3_60 | 0.824 | 0.374 | 3/4 ✓ | -4 (+0) ✓ | 0.888 (5268, 0.975) | 0.841 | 0.423 (4894) | OK | yes |
| Liszt__Concert_Etude_S145__1__Kleisen06M | regrid_s3_60 | 0.640 | 0.278 | 2/4 ✗ | -5 (+0) ✓ | 0.907 (2900, 0.997) | 0.487 | 0.166 (2349) | OK | yes |
| Liszt__Transcendental_Etudes__3__Huang14M | regrid_s3_60 | 0.350 | 0.165 | 6/8 ✓ | -1 (+0) ✓ | 0.877 (1595, 0.998) | 0.348 | 0.217 (1593) | OK | yes |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | regrid_s3_60 | 0.769 | 0.520 | 3/4 ✓ | -4 (+0) ✓ | 0.909 (4027, 0.997) | 0.722 | 0.430 (4039) | OK | yes |
| Schumann__Toccata__DupreeF13M | regrid_s3_60 | 0.776 | 0.561 | 2/4 ✓ | +0 (+0) ✓ | 0.893 (5789, 0.999) | 0.776 | 0.592 (5783) | OK | yes |
| Schumann__Toccata_repeat__WangY07M | regrid_s3_60 | 0.789 | 0.498 | 2/4 ✓ | +0 (+0) ✓ | 0.891 (7780, 0.999) | 0.785 | 0.505 (7775) | OK | yes |
| **mean** | **regrid_s3_60** | 0.730 | 0.450 | 7/10 | 10/10 | 0.884 (38894, 0.996) | 0.696 | 0.408 (37766) | 0 problems / 0 pieces | 10/10 |

## Key profiles (estimated fifths from this tier's input notes, independent of beats)

| Piece | annotated | krumhansl | temperley | aarden | bellman |
|---|---|---|---|---|---|
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | -4 | -4 ✓ | -4 ✓ | -4 ✓ | -4 ✓ |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | +1 | +2 ✗ | +1 ✓ | +1 ✓ | +1 ✓ |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | -3 | -3 ✓ | -3 ✓ | -4 ✗ | -4 ✗ |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | -3 | -3 ✓ | -3 ✓ | -3 ✓ | -3 ✓ |
| Chopin__Polonaises__53__Chon08M | -4 | -4 ✓ | -4 ✓ | -4 ✓ | -4 ✓ |
| Liszt__Concert_Etude_S145__1__Kleisen06M | -5 | -5 ✓ | -5 ✓ | -5 ✓ | -5 ✓ |
| Liszt__Transcendental_Etudes__3__Huang14M | -1 | -1 ✓ | -1 ✓ | -1 ✓ | -2 ✗ |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | -4 | -4 ✓ | -4 ✓ | -4 ✓ | -4 ✓ |
| Schumann__Toccata__DupreeF13M | +0 | +0 ✓ | +0 ✓ | +0 ✓ | +0 ✓ |
| Schumann__Toccata_repeat__WangY07M | +0 | +1 ✗ | +0 ✓ | +0 ✓ | +0 ✓ |
| **exact matches** | | **8/10** | **10/10** | **9/10** | **8/10** |

Off-grid reference notes (excluded from sub-beat / bar-pos accuracy): Beethoven 22, Beethoven 13, Beethoven 151, Beethoven 24, Chopin 510, Liszt 559, Liszt 5, Schubert 0, Schumann 10, Schumann 13.

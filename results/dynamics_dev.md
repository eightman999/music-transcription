# Dynamics measured on the audio: piano recordings (reference notes)

- The piano audio of these datasets comes from MAESTRO, on which Transkun was trained, so Transkun's figure is favourable to it.
- The correlation over all keys mixes loudness with the keys' different spectra.
- Velocity and measured level are not the same quantity.
- Expected on `asap_dev` (operator): measured 0.621; Transkun 0.985, 2.0 steps, 40,235 of 42,035 matched.

## asap_dev

| recording | reference notes | measured | Spearman (level, ref. velocity) | matched by Transkun | Transkun corr. | Transkun MAE (steps) |
|---|---:|---:|---:|---:|---:|---:|
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | 3194 | 3194 | 0.529 | 3094 | 0.982 | 1.97 |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | 3264 | 3264 | 0.603 | 3171 | 0.992 | 1.65 |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | 3260 | 3260 | 0.615 | 3241 | 0.991 | 1.50 |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | 2111 | 2111 | 0.747 | 2081 | 0.994 | 1.85 |
| Chopin__Polonaises__53__Chon08M | 6277 | 6277 | 0.568 | 5812 | 0.980 | 2.39 |
| Liszt__Concert_Etude_S145__1__Kleisen06M | 3297 | 3297 | 0.555 | 3113 | 0.981 | 2.07 |
| Liszt__Transcendental_Etudes__3__Huang14M | 1911 | 1911 | 0.702 | 1862 | 0.990 | 1.89 |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | 4282 | 4282 | 0.708 | 4156 | 0.987 | 2.11 |
| Schumann__Toccata__DupreeF13M | 6173 | 6173 | 0.609 | 5908 | 0.977 | 2.15 |
| Schumann__Toccata_repeat__WangY07M | 8266 | 8266 | 0.573 | 7797 | 0.974 | 2.07 |
| **mean** (matched and notes: sums) | 42035 | | **0.621** | 40235 | **0.985** | **1.96** |

## asap_dev2 (not used to choose the variant)

| recording | reference notes | measured | Spearman (level, ref. velocity) | matched by Transkun | Transkun corr. | Transkun MAE (steps) |
|---|---:|---:|---:|---:|---:|---:|
| Bach__Prelude__bwv_874__BianF01M | 1574 | 1574 | 0.657 | 1560 | 0.992 | 1.12 |
| Beethoven__Piano_Sonatas__27-1__Ko05M | 2628 | 2628 | 0.667 | 2541 | 0.985 | 2.65 |
| Beethoven__Piano_Sonatas__4-1__Chon03M | 4011 | 4011 | 0.548 | 3926 | 0.985 | 1.88 |
| Chopin__Ballades__3__Ko11M | 4570 | 4570 | 0.689 | 4364 | 0.987 | 2.09 |
| Chopin__Barcarolle__LeeSH05M | 4700 | 4700 | 0.718 | 4659 | 0.991 | 1.65 |
| Chopin__Etudes_op_25__5__Levitsky10M | 2169 | 2169 | 0.590 | 2092 | 0.984 | 1.73 |
| Chopin__Scherzos__31__HuNY08M | 6012 | 6012 | 0.678 | 5914 | 0.993 | 1.67 |
| Liszt__Gran_Etudes_de_Paganini__2_La_campanella__BuiJL03M | 4085 | 4085 | 0.510 | 3897 | 0.989 | 1.77 |
| Rachmaninoff__Preludes_op_23__4__ChenGuang12M | 1355 | 1355 | 0.764 | 1332 | 0.994 | 1.38 |
| Schubert__Moment_Musical_no_1__MunA10M | 2634 | 2634 | 0.702 | 2583 | 0.989 | 1.92 |
| **mean** (matched and notes: sums) | 33738 | | **0.652** | 32868 | **0.989** | **1.79** |

# Cents measurement on the development recordings

No ground truth for the pitch of a real piano note: these tables show **repeatability** (the same key measured again and again, and the spread of the keys around the instrument's tuning), **not accuracy**. Measured on the notes of `gt.json` with their pedal spans (the score's ground truth, not a detector output). Fixed parameters of `mt.score.cents`. Repeatability and key-to-key spread use the keys with at least 5 measured notes; "notes > 25 cents" counts measured notes in such keys (a piano has no microtones, so these are measurement errors).

## After stage 10b: data/asap_dev (the recordings the selection rule was designed on)

| piece | notes | share measured | measured | offset (cents) | A4 (Hz) | repeatability: median over keys of the IQR (cents) | key-to-key spread: std of the key medians (cents) | notes > 25 cents from their key's median | notes with a quarter-tone accidental (deviation >= 25 cents) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | 3194 | 14.2 % | 455 | -2.95 | 439.251 | 1.75 | 3.04 | 0 of 429 | 0 |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | 3264 | 8.1 % | 264 | +0.56 | 440.142 | 3.11 | 5.53 | 2 of 241 | 2 |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | 3260 | 17.3 % | 563 | +2.82 | 440.717 | 2.64 | 4.34 | 0 of 536 | 1 |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | 2111 | 17.7 % | 374 | +1.16 | 440.295 | 1.46 | 2.80 | 0 of 342 | 0 |
| Chopin__Polonaises__53__Chon08M | 6277 | 7.0 % | 440 | -0.29 | 439.926 | 1.10 | 2.88 | 2 of 408 | 6 |
| Liszt__Concert_Etude_S145__1__Kleisen06M | 3297 | 13.6 % | 447 | -2.05 | 439.480 | 1.25 | 3.12 | 0 of 407 | 1 |
| Liszt__Transcendental_Etudes__3__Huang14M | 1911 | 20.1 % | 385 | -1.81 | 439.541 | 0.71 | 3.44 | 0 of 342 | 0 |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | 4282 | 14.4 % | 618 | +2.20 | 440.559 | 1.20 | 4.14 | 1 of 606 | 1 |
| Schumann__Toccata__DupreeF13M | 6173 | 4.6 % | 286 | +1.83 | 440.465 | 1.76 | 2.17 | 0 of 247 | 1 |
| Schumann__Toccata_repeat__WangY07M | 8266 | 6.1 % | 504 | +1.11 | 440.282 | 1.81 | 2.75 | 1 of 464 | 0 |
| **total** | 42035 | 10.3 % | 4336 | | | | | 6 of 4022 | 12 |

## After stage 10b: data/asap_dev2 (not used to design the rule)

| piece | notes | share measured | measured | offset (cents) | A4 (Hz) | repeatability: median over keys of the IQR (cents) | key-to-key spread: std of the key medians (cents) | notes > 25 cents from their key's median | notes with a quarter-tone accidental (deviation >= 25 cents) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Bach__Prelude__bwv_874__BianF01M | 1574 | 17.5 % | 276 | +3.59 | 440.914 | 2.78 | 3.40 | 0 of 248 | 0 |
| Beethoven__Piano_Sonatas__27-1__Ko05M | 2628 | 19.6 % | 516 | -0.98 | 439.752 | 1.54 | 3.91 | 0 of 486 | 0 |
| Beethoven__Piano_Sonatas__4-1__Chon03M | 4011 | 13.0 % | 523 | +0.73 | 440.186 | 1.78 | 3.16 | 0 of 496 | 1 |
| Chopin__Ballades__3__Ko11M | 4570 | 10.2 % | 466 | +1.24 | 440.315 | 1.31 | 2.75 | 0 of 428 | 1 |
| Chopin__Barcarolle__LeeSH05M | 4700 | 11.6 % | 545 | -0.36 | 439.908 | 0.67 | 2.06 | 0 of 517 | 0 |
| Chopin__Etudes_op_25__5__Levitsky10M | 2169 | 8.4 % | 182 | +1.85 | 440.469 | 1.29 | 2.65 | 0 of 135 | 1 |
| Chopin__Scherzos__31__HuNY08M | 6012 | 16.0 % | 959 | -0.27 | 439.932 | 0.79 | 4.14 | 0 of 924 | 6 |
| Liszt__Gran_Etudes_de_Paganini__2_La_campanella__BuiJL03M | 4085 | 12.6 % | 515 | +2.08 | 440.529 | 0.97 | 5.07 | 1 of 476 | 6 |
| Rachmaninoff__Preludes_op_23__4__ChenGuang12M | 1355 | 11.8 % | 160 | +0.26 | 440.065 | 1.07 | 2.87 | 0 of 126 | 0 |
| Schubert__Moment_Musical_no_1__MunA10M | 2634 | 13.7 % | 360 | -0.35 | 439.911 | 0.67 | 1.98 | 0 of 349 | 0 |
| **total** | 33738 | 13.3 % | 4502 | | | | | 1 of 4185 | 15 |

## Before stage 10b (stage 10a rule), data/asap_dev

| piece | notes | share measured | measured | offset (cents) | A4 (Hz) | repeatability: median over keys of the IQR (cents) | key-to-key spread: std of the key medians (cents) | notes > 25 cents from their key's median | notes with a quarter-tone accidental (deviation >= 25 cents) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | 3194 | 34.0 % | 1087 | -3.08 | 439.218 | 3.77 | 5.54 | 38 of 1045 | not recorded in stage 10a |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | 3264 | 23.7 % | 772 | +0.98 | 440.250 | 5.46 | 3.85 | 65 of 736 | not recorded in stage 10a |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | 3260 | 37.5 % | 1221 | +2.65 | 440.675 | 4.41 | 6.05 | 32 of 1203 | not recorded in stage 10a |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | 2111 | 38.2 % | 806 | +1.98 | 440.504 | 2.21 | 3.30 | 7 of 775 | not recorded in stage 10a |
| Chopin__Polonaises__53__Chon08M | 6277 | 14.0 % | 878 | +0.74 | 440.187 | 2.52 | 3.27 | 39 of 841 | not recorded in stage 10a |
| Liszt__Concert_Etude_S145__1__Kleisen06M | 3297 | 23.2 % | 766 | -2.10 | 439.467 | 2.09 | 5.98 | 39 of 723 | not recorded in stage 10a |
| Liszt__Transcendental_Etudes__3__Huang14M | 1911 | 36.0 % | 688 | -1.54 | 439.608 | 2.09 | 6.94 | 9 of 649 | not recorded in stage 10a |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | 4282 | 39.8 % | 1704 | +4.70 | 441.195 | 2.92 | 6.76 | 64 of 1682 | not recorded in stage 10a |
| Schumann__Toccata__DupreeF13M | 6173 | 12.1 % | 746 | +1.86 | 440.473 | 4.17 | 8.08 | 31 of 708 | not recorded in stage 10a |
| Schumann__Toccata_repeat__WangY07M | 8266 | 13.2 % | 1091 | +1.07 | 440.271 | 2.37 | 5.85 | 33 of 1065 | not recorded in stage 10a |
| **total** | 42035 | 23.2 % | 9759 | | | | | 357 of 9427 | - |

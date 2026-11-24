# Cents measurement on the development recordings (data/asap_dev)

No ground truth for the pitch of a real piano note: this table shows **repeatability** (the same key measured again and again, and the spread of the keys around the instrument's tuning), **not accuracy**. Measured on the notes of `gt.json` with their pedal spans (the score's ground truth, not a detector output). Fixed parameters of `mt.score.cents`.

| piece | notes | share measured | offset (cents) | A4 (Hz) | repeatability: median over keys of the IQR (cents) | key-to-key spread: std of the key medians (cents) | notes > 25 cents from their key's median |
|---|---:|---:|---:|---:|---:|---:|---:|
| Beethoven__Piano_Sonatas__12-1__Kleisen05M | 3194 | 34.0 % | -3.08 | 439.218 | 3.77 | 5.54 | 38 of 1045 |
| Beethoven__Piano_Sonatas__16-1__BuiJL02M | 3264 | 23.7 % | +0.98 | 440.250 | 5.46 | 3.85 | 65 of 736 |
| Beethoven__Piano_Sonatas__18-1__LeungR02M | 3260 | 37.5 % | +2.65 | 440.675 | 4.41 | 6.05 | 32 of 1203 |
| Beethoven__Piano_Sonatas__5-1__Colafelice02M | 2111 | 38.2 % | +1.98 | 440.504 | 2.21 | 3.30 | 7 of 775 |
| Chopin__Polonaises__53__Chon08M | 6277 | 14.0 % | +0.74 | 440.187 | 2.52 | 3.27 | 39 of 841 |
| Liszt__Concert_Etude_S145__1__Kleisen06M | 3297 | 23.2 % | -2.10 | 439.467 | 2.09 | 5.98 | 39 of 723 |
| Liszt__Transcendental_Etudes__3__Huang14M | 1911 | 36.0 % | -1.54 | 439.608 | 2.09 | 6.94 | 9 of 649 |
| Schubert__Impromptu_op.90_D.899__4_no_repeat__Huang10M | 4282 | 39.8 % | +4.70 | 441.195 | 2.92 | 6.76 | 64 of 1682 |
| Schumann__Toccata__DupreeF13M | 6173 | 12.1 % | +1.86 | 440.473 | 4.17 | 8.08 | 31 of 708 |
| Schumann__Toccata_repeat__WangY07M | 8266 | 13.2 % | +1.07 | 440.271 | 2.37 | 5.85 | 33 of 1065 |

- repeatability and key-to-key spread use the keys with at least 5 measured notes; the last column counts measured notes in such keys.

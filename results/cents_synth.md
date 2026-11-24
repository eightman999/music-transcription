# Cents measurement on synthetic audio (known pitches)

269 notes in 150 events (singles and chords of 2 to 4 notes, pitches 40..92, 0.5 s apart), each detuned by its own random amount in -50..+50 cents; measured on the true notes (no detection errors). Fixed parameters of `mt.score.cents`; nothing here is tuned against these numbers.

| condition | notes | measured | share measured | error p50 (cents) | p90 | max | within 5 cents (of measured) | class correct, all measured notes | class correct, quarter-tone notes only |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| clean | 269 | 222 | 82.5 % | 0.000 | 0.005 | 12.977 | 99.5 % | 222 / 222 | 117 / 117 |
| noise 20 dB | 269 | 222 | 82.5 % | 0.013 | 0.056 | 12.982 | 99.5 % | 222 / 222 | 117 / 117 |
| noise 10 dB | 269 | 222 | 82.5 % | 0.038 | 0.162 | 12.992 | 99.5 % | 221 / 222 | 117 / 117 |
| stiff strings (B = 0.0005) | 269 | 222 | 82.5 % | 0.433 | 3.886 | 13.080 | 99.5 % | 215 / 222 | 112 / 117 |
| reverberant tails (2 s) | 269 | 222 | 82.5 % | 0.001 | 0.083 | 12.972 | 99.5 % | 222 / 222 | 117 / 117 |

- error = |measured - true| in cents over the measured notes; the quarter-tone class is +1 / -1 for a value of at least +25 / at most -25 cents and 0 between, compared over the measured notes; "quarter-tone notes" are the measured notes whose true class is not 0.
- 8 harmonics with amplitude 1/h, exponential decay (4 / s; 6.9 / 2 s for the tails), random phases; SNR: noise power relative to the mean power of the whole mixture; stiff strings: partial h at h f sqrt(1 + B h^2) (the true pitch is f, so the first partial is 0.43 cents sharp by construction); key-up 0.45 s after the onset (also for the 2 s tails).
- seed 20260101.

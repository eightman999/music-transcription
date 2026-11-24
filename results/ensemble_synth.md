# Ensemble (synthetic five-voice clip): three detectors

**Scope.** This is one easy synthetic clip (five clean voices, light echo, no percussion, no doubling). It says nothing yet about real orchestral recordings.

Clip: `scripts/make_ensemble.py` output, 272 truth notes, 34 s. Match rule: same pitch, onset within 80 ms, each detected note and each truth note used once.

| backend | detected | correct | precision | recall | F1 | wall (s) | peak RSS (MB) |
|---|---|---|---|---|---|---|---|
| transkun | 125 | 117 | 0.94 | 0.43 | 0.59 | 12.3 | 556 |
| basic_pitch | 210 | 137 | 0.65 | 0.50 | 0.57 | 5.5 | 323 |
| yourmt3 | 128 | 93 | 0.73 | 0.34 | 0.47 | 27.6 | 7289 |

## Recall per voice (found / truth)

| backend | flute | clarinet | strings | brass | bass |
|---|---|---|---|---|---|
| transkun | 50/128 (0.39) | 30/64 (0.47) | 2/32 (0.06) | 21/32 (0.66) | 14/16 (0.88) |
| basic_pitch | 38/128 (0.30) | 27/64 (0.42) | 25/32 (0.78) | 32/32 (1.00) | 15/16 (0.94) |
| yourmt3 | 42/128 (0.33) | 21/64 (0.33) | 9/32 (0.28) | 14/32 (0.44) | 7/16 (0.44) |

## Extra detections (detected notes with no truth match)

| backend | extra | same pitch already sounding | octave / twelfth / two octaves above a sounding note | octave below a sounding note | other |
|---|---|---|---|---|---|
| transkun | 8 | 8 | 0 | 0 | 0 |
| basic_pitch | 73 | 13 | 45 | 0 | 15 |
| yourmt3 | 35 | 17 | 10 | 0 | 8 |

## yourmt3: instruments reported (all detected notes)

| program | instrument | drum | notes |
|---|---|---|---|
| 64 | Reed | False | 97 |
| 72 | Pipe | False | 30 |
| 30 | Guitar (distortion) | False | 1 |

## yourmt3: truth voice x reported instrument (correctly found notes only; not scored)

| voice | Guitar (distortion) (30) | Pipe (72) | Reed (64) |
|---|---|---|---|
| flute | 0 | 19 | 23 |
| clarinet | 0 | 0 | 21 |
| strings | 0 | 0 | 9 |
| brass | 1 | 1 | 12 |
| bass | 0 | 0 | 7 |

There is no right answer for the instrument on synthetic timbres; the table only shows whether each voice lands in one instrument.

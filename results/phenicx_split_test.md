# PHENICX-Anechoic: string split into five parts, mahler + mozart

`mt.ensemble.split_strings` (register and continuity) against the reference string notes (violin, viola, cello, doublebass). Classes: the two violin parts count as violin. Detected notes: the chosen configuration (YourMT3+ restricted, Basic Pitch added, merge gap 0.05 s / dip 6.0 dB), Strings notes that lie at a reference string onset (same pitch, within 80 ms): the class of the part is among the instruments playing that note.

| piece | reference string notes | register only | register + continuity | detected string notes | at a reference string onset | class among the players |
|---|---:|---:|---:|---:|---:|---:|
| mahler | 1489 | 0.634 (944/1489) | 0.625 (930/1489) | 1395 | 883 | 0.831 (734/883) |
| mozart | 2011 | 0.628 (1262/2011) | 0.680 (1367/2011) | 1898 | 1466 | 0.741 (1087/1466) |
| **total** | 3500 | 0.630 (2206/3500) | 0.656 (2297/3500) | 3293 | 2349 | 0.775 (1821/2349) |

## Share right per true class (reference notes)

| variant | violin | viola | cello | doublebass |
|---|---:|---:|---:|---:|
| register only (total) | 0.68 (1758) | 0.31 (763) | 0.70 (612) | 0.92 (367) |
| register + continuity (total) | 0.82 (1758) | 0.28 (763) | 0.54 (612) | 0.83 (367) |
| register only (mahler) | 0.86 (784) | 0.20 (438) | 0.53 (150) | 0.85 (117) |
| register + continuity (mahler) | 0.94 (784) | 0.09 (438) | 0.44 (150) | 0.74 (117) |
| register only (mozart) | 0.54 (974) | 0.46 (325) | 0.76 (462) | 0.95 (250) |
| register + continuity (mozart) | 0.73 (974) | 0.53 (325) | 0.57 (462) | 0.88 (250) |

## Detected notes per part

| piece | Violin I | Violin II | Viola | Cello | Contrabass |
|---|---:|---:|---:|---:|---:|
| mahler | 504 | 531 | 227 | 73 | 60 |
| mozart | 258 | 551 | 492 | 335 | 262 |

## Notes

- Four classes only: the reference does not distinguish first and second violins, so that split (Violin I against Violin II) is not validated at all.
- The registers of the string instruments overlap, so register and continuity cannot separate them reliably.
- The recordings are anechoic, separately recorded tracks mixed by plain summation (mono; no hall, no reverberation), four excerpts: these numbers are not concert recordings.
- The "register only" variant exists only in this evaluation (`mt.ensemble._assign_parts(continuity=False)`); the rule of `split_strings` is register + continuity, chosen because its share on the reference notes is higher.
- Dataset PHENICX-Anechoic (Zenodo 840025), CC BY-NC-SA 3.0, non-commercial; this file contains statistics only.

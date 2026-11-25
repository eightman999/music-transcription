# PHENICX-Anechoic: string split into five parts, beethoven + bruckner

`mt.ensemble.split_strings` (register and continuity) against the reference string notes (violin, viola, cello, doublebass). Classes: the two violin parts count as violin. Detected notes: the chosen configuration (YourMT3+ restricted, Basic Pitch added, merge gap 0.05 s / dip 6.0 dB), Strings notes that lie at a reference string onset (same pitch, within 80 ms): the class of the part is among the instruments playing that note.

| piece | reference string notes | register only | register + continuity | detected string notes | at a reference string onset | class among the players |
|---|---:|---:|---:|---:|---:|---:|
| beethoven | 1851 | 0.589 (1091/1851) | 0.761 (1409/1851) | 1644 | 1167 | 0.695 (811/1167) |
| bruckner | 1430 | 0.724 (1036/1430) | 0.687 (983/1430) | 1602 | 1046 | 0.722 (755/1046) |
| **total** | 3281 | 0.648 (2127/3281) | 0.729 (2392/3281) | 3246 | 2213 | 0.708 (1566/2213) |

## Share right per true class (reference notes)

| variant | violin | viola | cello | doublebass |
|---|---:|---:|---:|---:|
| register only (total) | 0.85 (1211) | 0.43 (998) | 0.50 (558) | 0.75 (514) |
| register + continuity (total) | 0.92 (1211) | 0.57 (998) | 0.54 (558) | 0.80 (514) |
| register only (beethoven) | 0.73 (537) | 0.39 (676) | 0.53 (319) | 0.84 (319) |
| register + continuity (beethoven) | 0.84 (537) | 0.66 (676) | 0.69 (319) | 0.91 (319) |
| register only (bruckner) | 0.95 (674) | 0.53 (322) | 0.46 (239) | 0.59 (195) |
| register + continuity (bruckner) | 0.99 (674) | 0.37 (322) | 0.33 (239) | 0.61 (195) |

## Detected notes per part

| piece | Violin I | Violin II | Viola | Cello | Contrabass |
|---|---:|---:|---:|---:|---:|
| beethoven | 240 | 357 | 443 | 408 | 196 |
| bruckner | 486 | 486 | 296 | 181 | 153 |

## Notes

- Four classes only: the reference does not distinguish first and second violins, so that split (Violin I against Violin II) is not validated at all.
- The registers of the string instruments overlap, so register and continuity cannot separate them reliably.
- The recordings are anechoic, separately recorded tracks mixed by plain summation (mono; no hall, no reverberation), four excerpts: these numbers are not concert recordings.
- The "register only" variant exists only in this evaluation (`mt.ensemble._assign_parts(continuity=False)`); the rule of `split_strings` is register + continuity, chosen because its share on the reference notes is higher.
- Dataset PHENICX-Anechoic (Zenodo 840025), CC BY-NC-SA 3.0, non-commercial; this file contains statistics only.

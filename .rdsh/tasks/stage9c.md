# Stage 9c: pedal marks keep every pedal change (corrects the anchoring rule of stage 9b)

Continues `.rdsh/tasks/stage9b.md` (commit d9eb94d). Same rules, same owned files, same test command, same prohibitions
(explicit-path commits only, nothing under `_staging/`, `data/`, `out/` committed, no test sets, no default changes,
statistics only from the recording, do not touch `compose/`, `config/`, `songs/`, `tests/test_compose.py`, `ledger.jsonl`,
`data/stems`, `mt/synth.py`, `mt/schema.py`).

## What went wrong, and why it is the brief's fault

Stage 9b was implemented as specified, and the specification was wrong. On the recording 204 pedal spans became 63 marks
(141 merged) and the pedal is down for 0.98 of the MuseScore export against 0.82 in the document: the pedal changes, which
are the point of the marks, are gone. Two rules of the stage 9b brief caused it: the stop was anchored on the element
*containing* the pedal-up tick, and marks that touch were merged.

Operator's measurements for the corrected rule:

- How MuseScore reads a mark (made-up 6/8 file, eighths of 0.5 s, marks over notes 0 - 2, 3 - 5 and 7 - 11; `mscore -o
  x.mid`): controller 64 = 127 at 0.004 s, 0 at 1.502 s, 127 at 1.504 s, 0 at 3.002 s, 127 at 3.504 s, 0 at 6.000 s.
  So a mark holds the pedal from the **start of its first element to the end of its last element**, and two marks that
  touch are played as a real change (up, then down 2 ms later).
- Simulation on the recording's document (boundaries = note starts and ends of the lower staff plus every beat): with the
  rule below all 204 spans get a mark of their own (none absorbed, none dropped); the start is off by -2 / -1 / +1 ticks
  (5th / 50th / 95th percentile) and the stop by -1 / 0 / +1; pedal down 0.869 of the piece; 119 marks touch their
  predecessor.

## Change

Replace the anchoring and merging of `anchor_pedal`:

1. The elements are those of the lower staff's first voice, as now (they cover every tick).
2. First element of a mark: the element whose **start** is nearest to the span's `on_tick` (tie: the earlier one).
   Last element: the element whose **end** is nearest to the span's `off_tick` (tie: the later one), but not before the
   first element.
3. Marks are placed in order. If a mark's first element is not after the previous mark's last element, its first element
   becomes the element following the previous mark's last element; if that is after its own last element, the span is
   absorbed into the previous mark (count it) and writes nothing.
4. **Touching marks are not merged.** Each surviving span is one `PedalMark`.
5. `pedal_report` (the dict the writer fills) gains per mark the written start tick (start of the first element), the
   written stop tick (end of the last element) and the document's ticks; and the totals: marks, absorbed, dropped,
   touching.

The checker's alternation rule stays (a stop immediately followed by a start is alternation).

## Tests (replace the stage 9b expectations that encode the old rule; say which tests changed)

- The made-up file above, through the writer: three spans with ticks matching notes 0 - 2, 3 - 5, 7 - 11 give three marks
  and the MuseScore export holds 127, 0, 127, 0, 127, 0 with the second 127 within 10 ms after the first 0.
- Spans that touch in the document (`off_tick` of one = `on_tick` of the next): two marks, not one.
- A span shorter than the element it lies in: one mark on that element; a second span starting inside the same element
  moves to the next element; a third that no longer fits is absorbed and counted.
- A pedal-up tick in the middle of a long element: the stop goes to whichever end of that element is nearer.
- Simple and compound meters, a span across a barline, a bar with only a rest in the lower staff, `pedal_marks=False`
  byte-identical: as in stage 9b.

## The recording

The stage 9b command again (same output directory `_staging/yt/out_pedal`). Report: spans, marks, absorbed, dropped,
touching; check and MuseScore results; from `mscore -o <tmp>.mid` of the written MusicXML: controller-64 pairs, share of
the file with the pedal down (document: 0.82; simulation: 0.87), and the 5th / 50th / 95th percentile of written start
minus document tick and written stop minus document tick.

## Final report

The pytest summary line; which stage 9b tests changed and why; new tests pass / fail; the recording's numbers next to the
simulation's; commit hash; deviations; anything failed or unverified (nobody has listened to the result).

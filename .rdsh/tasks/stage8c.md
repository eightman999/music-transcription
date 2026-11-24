# Stage 8c: `regrid` decides an ambiguous pulse count by the bar phase on both sides of it

Continues `.rdsh/tasks/stage8a.md` and `stage8b.md` (commit db3a550). Same rules, same owned files, same test command,
same prohibitions (no test sets, no default changes, nothing under `_staging/`, `data/`, `out/` committed, explicit-path
commits only, statistics only from the recording).

## What the operator measured on the stage 8b output for the recording (`_staging/yt/out_68`)

Stage 8b works as specified: inside the big gap every tracker interval of about two eighths gets two pulses and every one
of about three gets three. What is left is the count of the few stretches that were merged because a tracker beat did not
qualify as a waypoint (5 skipped beats) and of the gap's two ends. There the count is rounded, and an interval of 0.74 -
0.80 s at a pulse of 0.31 s is 2.4 - 2.6 pulses: a coin flip.

Position of the tracker's downbeats inside the written dotted-quarter beat (eighth 0, 1, 2), per 15 s:

| window | downbeats on eighth 0 / 1 / 2 | bass notes (< MIDI 50) on eighth 0 / 1 / 2 |
|---|---|---|
| 0 - 45 s | 1 / 4 / 32 | 5 / 3 / 9 |
| 45 - 60 s | 8 / 0 / 1 | 15 / 6 / 3 |
| 60 - 75 s | 1 / 5 / 0 | 12 / 16 / 9 |
| 75 - 90 s | 7 / 2 / 2 | 14 / 4 / 3 |
| 90 - 120 s | 3 / 20 / 3 | 12 / 19 / 13 |
| 120 s - end | 85 / 1 / 2 | 84 / 44 / 37 |

The two cues agree with each other window by window, and the phase moves at about 47, 60 - 63, 75 - 78, 90 - 93 and
120 - 122 s: the places of the odd tracker intervals (47.9, 63.2, 77.7, 93.2 / 93.9 / 100.1, 122.0 s). From 120 s on the
written grid is right (downbeats only on the two beats of the 6/8 bar).

There is no reference score for this recording. "Right" above means: the tracker's downbeats and the bass notes agree.
This rule, like the waypoint rule, is designed on this one recording and has no independent validation; say so in
`results/regrid_dev.md`.

## Change (fixed now; do not adjust the numbers after looking at the recording again)

For every stretch of a gap whose step count is not forced by a qualifying waypoint pair (the merged stretches of stage 8b,
the stretch from the gap's first fixed beat to the first waypoint when that pair does not qualify, and likewise at the
gap's end):

1. Candidate counts: every integer `n >= 1` with `|d - n * tau| <= 0.25 * n * tau` (`d` = length of the stretch).
   If there is exactly one candidate, use it (as today).
2. Bar phase evidence, in pulse indices modulo `nb` (`nb` as in stage 8a: the anchors' bar length; skip this rule when
   `nb = 1`): *before* = the residues of the tracker downbeats that lie on the last 24 pulses before the stretch (anchor
   beats or waypoints; pulses already placed by this pass count with their final index); *after* = the residues, relative
   to the stretch's end, of the tracker downbeats on the next 24 tracker beats that are anchor beats or qualifying
   waypoints, their pulse distance from the stretch's end taken from the waypoint counts (stop at the next unforced
   stretch). Each side needs at least 3 downbeats with at least 70 % on one residue; otherwise the evidence is missing.
3. With evidence on both sides, choose the candidate `n` for which the dominant residue after the stretch equals the
   dominant residue before it (modulo `nb`). If several candidates do, the one with the smallest `|d - n * tau|`; if none
   does, or evidence is missing, the candidate with the smallest `|d - n * tau|` (today's behaviour).
4. `info` per gap gains `"stretches"`: for each unforced stretch `{"t0", "t1", "candidates", "chosen", "by": "phase" |
   "nearest", "before": [residue, share, n] | null, "after": [...] | null}`. `"phase_kept"` keeps its stage 8b meaning.

## Tests (add to `tests/test_score_regrid.py`; all earlier tests stay and stay green)

- True pulse 0.31 s, downbeats every 3 pulses throughout; between two anchors the tracker beats are every second pulse
  with tracker downbeats every third beat, and two tracker intervals are 2.5 pulses long, placed so that the truth holds
  2 pulses in one and 3 in the other. Expected: both counts as in the truth, and every tracker downbeat on one residue.
- The same without any tracker downbeats inside the gap: nearest count, `"by": "nearest"`.
- Evidence on one side below 70 %: nearest count.
- A stretch with a single candidate is not altered by contradicting phase evidence.

## Re-run and report

- Development reference again (both development sets only, tier `gt`, scope `all`); overwrite `results/regrid_dev.md` and
  `results/regrid_runs/`, keeping the stage 8a and 8b means as "before" lines. No investigation of the remaining downbeat
  loss is asked for here; report the means and how many pieces changed against stage 8b.
- The recording again, same command, same output directory. Report the gap table with the `stretches`, and the table
  above again (tracker downbeats by eighth of the written beat, per 15 s; bass notes likewise).

## Final report

The pytest summary line; new tests pass / fail; the development means (cmp, 8a, 8b, 8c); the recording's two tables and
the `stretches`; commit hash; deviations; anything failed or unverified.

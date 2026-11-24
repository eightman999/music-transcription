# Stage 8b: `regrid` keeps the tracker's own beats inside a gap as waypoints

Continues `.rdsh/tasks/stage8a.md` (commit 466c35c). Same rules, same owned files, same test command, same prohibitions
(no test sets, no default changes, nothing under `_staging/`, `data/`, `out/` committed, explicit-path commits only).

## What the operator measured on the stage 8a output for the recording (`_staging/yt/out_68`)

- MIDI: time signature 6/8, length 222.1 s against 220 s of audio. Both MIDI defects are fixed.
- Written onsets follow the detected onsets everywhere (median error 14 - 28 ms per 30 s window, almost none above 100 ms).
- But inside the big gap (47.9 - 122.9 s) the new pulses do not keep step with the tracker's own (coarser) beats:
  of 111 tracker intervals there, 85 are about two eighths long and 4 of those were given three pulses (at 51.1, 59.9,
  76.4, 86.8 s; the tracker beats there lie 110 - 150 ms from the nearest pulse, i.e. half a pulse off), and 3 of the 24
  intervals of about three eighths were given two. The phase rule then makes the total come out right modulo 3, so the
  grid is right at both ends and shifted by an eighth for stretches in between. The page shows it: bars full of ties
  across the beat next to clean bars.
- The development reference run shows a second defect: downbeat F1 0.564 -> 0.393 and bar position 0.431 -> 0.311 over
  20 pieces, with pieces losing their bar phase although only 34 - 153 beats changed (Beethoven 18-1: downbeat F1
  0.898 -> 0.395). Every tracker downbeat inside a gap is thrown away, and rubato pieces have 5 - 11 gaps.

Cause of the first: the dynamic programming ignores the tracker's beats inside a gap. They are on real pulses, only sparser.

## Change (fixed now; do not adjust the numbers after looking at the recording again)

1. **Waypoints.** Inside a gap, walk through the deduped tracker beats in order, starting from the gap's first fixed beat.
   The next tracker beat is a *waypoint* when its distance `d` from the previous waypoint satisfies
   `|d - n * tau| <= 0.15 * n * tau` for an integer `n` in 1..4 (`tau` = the gap's period as in stage 8a; if two `n`
   qualify, the one with the smaller relative error). Between consecutive waypoints exactly `n` steps are placed: by the
   same recursion restricted to exactly `n` steps when the stretch holds onsets, evenly spaced otherwise.
   A tracker beat that does not qualify is skipped (it is not a waypoint); the walk continues to the next tracker beat,
   measuring `d` from the last waypoint, up to `n = 8` for such a merged stretch. If the gap's last fixed beat cannot be
   reached this way, the final stretch falls back to the stage 8a recursion (free count).
   The phase preference of stage 8a (count modulo `nb` across the whole gap) now applies only to stretches that fell back
   to the free recursion; when the waypoint counts alone break the phase, keep the waypoint counts and record
   `"phase_kept": false`.
2. **Downbeats.** A tracker downbeat that coincides with a waypoint stays a downbeat.
3. `info` per gap gains `"waypoints"` (count), `"fallback"` (number of stretches solved by the free recursion) and
   `"skipped"` (tracker beats that did not qualify).

## Tests (add to `tests/test_score_regrid.py`; all stage 8a tests stay and stay green)

- The slip: true pulse 0.31 s; tracker beats on every second pulse for 60 s between two anchors; besides the onsets on the
  pulses, extra onsets at one third and two thirds of some tracker intervals (so that three pulses per interval align with
  as many onsets as two). Expected: exactly two steps in every such interval, total count = truth.
- A 2.5-pulse tracker interval between two runs of two-pulse intervals: it is skipped, the merged stretch gets the count of
  the truth, the intervals around it keep theirs.
- Downbeats on waypoints survive; downbeats on skipped beats do not.
- Rubato tracker with one doubled interval (a missed beat) in the middle: one pulse is inserted there and nothing else moves.

## Re-run and report

- Section 5 of stage 8a again (`regrid_s3_60` against `cmp_s3_60`, both development sets, tier `gt`, scope `all`);
  overwrite `results/regrid_dev.md` and `results/regrid_runs/`, and keep the stage 8a means in the file as a
  "before stage 8b" line.
- Section 6 again, same command, same output directory. Report the stage 8a numbers again, and in addition: for the
  tracker beats inside the big gap, how many lie within 30 ms of a pulse, and the pulse-index advance per tracker interval
  by interval length class (about 1, 2, 3 eighths).
- State in `results/regrid_dev.md` that the waypoint rule was designed after looking at one recording and has no
  independent validation.

## Final report

The pytest summary line; new tests pass / fail; the development means before and after and the pieces whose downbeat F1
still drops by more than 0.05; the recording's numbers; commit hash; deviations; anything failed or unverified.

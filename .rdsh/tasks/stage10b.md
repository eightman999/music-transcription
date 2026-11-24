# Stage 10b: a cents value is kept only when the partials support it

Continues `.rdsh/tasks/stage10a.md` (commit a722d2b). Same rules, same owned files, same test command, same prohibitions
(explicit-path commits only, nothing under `_staging/`, `data/`, `out/` committed, nothing run on `data/asap5` or
`data/asap_test2`, no packages installed, nothing downloaded, statistics only from the recordings, do not touch
`compose/`, `config/`, `songs/`, `tests/test_compose.py`, `ledger.jsonl`, `data/stems`, `mt/synth.py`, `mt/schema.py`).
**Another agent is working at the same time** in `backends/yourmt3/`, `tests/test_yourmt3_backend.py`,
`scripts/make_ensemble.py`, `scripts/eval_ensemble.py`, `results/ensemble_*` and may add one line to `README.md`: do not
touch or commit those files; run the full suite with `--ignore=tests/test_yourmt3_backend.py` added to the test command.

## What is wrong with stage 10a (measured by the operator; your implementation follows the stage 10a brief)

A piano has no microtones, so on a piano recording a measured note that lies more than 25 cents from the median of its
own key is a measurement error. On the ten recordings of `data/asap_dev` that happens for 357 of 9,427 measured notes
(3.8 %), and the operator's piano recording got 8 quarter-tone accidentals. Where the errors come from (same ten
recordings, the value of every usable partial kept):

| how the value was obtained | notes | more than 25 cents from the key's median |
|---|---|---|
| fundamental (partial 1) used | 3,767 | 12 (0.3 %) |
| partial 2 used | 2,802 | 86 (3.1 %) |
| partial 3 used | 2,858 | 259 (9.1 %) |
| only one partial usable | 6,433 | 305 (4.7 %) |
| two or more usable, agreeing within 15 cents | 2,496 | 6 (0.24 %) |
| two or more usable, disagreeing | 498 | 46 (9.2 %) |

The rule below was fixed from that table and then counted on recordings that were not used to design it:

| recordings | measured (10a -> rule) | more than 25 cents from the key's median | notes that would get a quarter-tone accidental |
|---|---|---|---|
| `asap_dev` (design) | 9,759 -> 4,336 | 357 -> 6 | 424 -> 12 |
| `asap_dev2` (not used for the design) | 8,627 -> 4,502 | 205 -> 1 | 265 -> 15 |
| operator's piano recording (not used) | 561 -> 253 | 5 -> 0 | 8 -> 0 |

## Change (numbers fixed; do not adjust them against the measurements)

In `measure_cents`, for a note collect the cents value of **every** partial in 1..3 that is clear and not blocked
(today's definitions, unchanged). Then:

1. If the fundamental is among them: the result is the fundamental's value, **unless** another usable partial differs
   from it by more than 15 cents; then the note is not measured (`None`).
2. If the fundamental is not usable and at least two other partials are: the result is the value of the lowest of them
   when all usable values lie within 15 cents of each other; otherwise `None`.
3. Exactly one usable partial other than the fundamental: `None`.

Add the constant `AGREE_CENTS = 15.0`. Nothing else in the module changes (window, band, clear test, blocking, tuning
summary, thresholds for accidentals and bends).

## Tests

- Update the stage 10a tests whose expectation encodes "the lowest clear, unblocked partial is used" where the new rule
  gives `None` (say which tests changed and why). In particular the case "a blocked partial is skipped and the next one
  used" now needs two agreeing upper partials to give a value.
- New (synthetic): fundamental alone -> measured; fundamental plus an agreeing second partial -> the fundamental's value;
  fundamental with a second partial 30 cents away (add a second tone to the test signal at that frequency) -> `None`;
  fundamental blocked, partials 2 and 3 agreeing -> the value of partial 2; fundamental blocked and only partial 3 usable
  -> `None`; partials 2 and 3 usable but 30 cents apart -> `None`.
- A stiff-string tone (B = 0.0005) with all three partials usable is still measured (its partials differ by a few cents,
  well inside 15).

## Re-run and report

- `scripts/eval_cents.py` again: overwrite `results/cents_synth.*` and `results/cents_dev.*`, keeping the stage 10a
  numbers in each file as a "before stage 10b" block. `results/cents_dev.md` additionally gets the ten recordings of
  `data/asap_dev2` in a second table marked "not used to design the rule", and for every recording the number of notes
  that would get a quarter-tone accidental.
- The operator's recording again (the stage 10a command, same output directory): the tuning line, measured share,
  quarter-tone accidentals, bends.
- Your numbers should reproduce the operator's table above (measured notes and counts beyond 25 cents); report any
  difference as it is.

## Final report

The pytest summary line; which stage 10a tests changed and why; new tests pass / fail; the synthetic table before /
after; the two development tables; the recording's numbers; commit hash; deviations; anything failed or unverified.

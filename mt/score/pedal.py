"""Sustain pedal: span cleaning, sounding note ends, and the tick conversion used by the score pipeline (stage 9a)."""

from bisect import bisect_right
from typing import Any, Dict, List, Sequence, Tuple

OFFSET_MODES = ("key", "pedal", "pedal_outer")
GROUP_WINDOW = 0.030  # seconds: onsets within this window of the group's first onset form one onset group (as in hands.py)


def _span(s) -> Tuple[float, float]:
    if isinstance(s, dict):
        return float(s["onset"]), float(s["offset"])
    return float(s[0]), float(s[1])


def clean_spans(pedal) -> List[Tuple[float, float]]:
    """Pedal spans (`{"onset", "offset"}` dicts or (on, off) pairs, seconds) -> sorted [(on, off)] with off > on;
    overlapping or touching spans are merged."""
    spans = sorted(sp for sp in (_span(s) for s in (pedal or [])) if sp[1] > sp[0])
    out: List[List[float]] = []
    for on, off in spans:
        if out and on <= out[-1][1]:
            out[-1][1] = max(out[-1][1], off)
        else:
            out.append([on, off])
    return [(a, b) for a, b in out]


def sounding_offsets(notes: Sequence[Dict[str, Any]], pedal) -> List[float]:
    """Time (seconds) at which each note stops sounding, in the order of `notes` (dicts with pitch / onset / offset).

    A note whose key-up time lies inside a span [on, off) sounds until that span's off, but not beyond the next
    (strictly later) onset of the same pitch; a note released outside every span keeps its key-up time. Never earlier
    than the key-up time."""
    spans = clean_spans(pedal)
    starts = [s[0] for s in spans]
    by_pitch: Dict[int, List[float]] = {}
    for n in notes:
        by_pitch.setdefault(n["pitch"], []).append(n["onset"])
    for v in by_pitch.values():
        v.sort()
    out = []
    for n in notes:
        up = float(n["offset"])
        k = bisect_right(starts, up) - 1
        if k < 0 or not (spans[k][0] <= up < spans[k][1]):
            out.append(up)
            continue
        end = spans[k][1]
        ons = by_pitch[n["pitch"]]
        j = bisect_right(ons, n["onset"])
        if j < len(ons):
            end = min(end, ons[j])
        out.append(max(up, end))
    return out


def outer_indices(notes: Sequence[Dict[str, Any]], staves: Sequence[int]) -> set:
    """Indices of the outer-line notes: per onset group (onsets within 30 ms of the group's first onset) and hand, the
    highest note of the upper hand (staff 1) and the lowest note of the lower hand (staff 2)."""
    order = sorted(range(len(notes)), key=lambda i: (notes[i]["onset"], notes[i]["pitch"], i))
    chosen = set()
    k = 0
    while k < len(order):
        t0 = notes[order[k]]["onset"]
        j = k
        while j < len(order) and notes[order[j]]["onset"] - t0 <= GROUP_WINDOW:
            j += 1
        grp = order[k:j]
        up = [i for i in grp if staves[i] == 1]
        lo = [i for i in grp if staves[i] != 1]
        if up:
            chosen.add(max(up, key=lambda i: (notes[i]["pitch"], -i)))
        if lo:
            chosen.add(min(lo, key=lambda i: (notes[i]["pitch"], i)))
        k = j
    return chosen


def apply_offsets(notes: Sequence[Dict[str, Any]], pedal, mode: str, staves: Sequence[int]) -> List[Dict[str, Any]]:
    """Copy of `notes` whose "offset" is replaced by the sounding offset (mode "pedal": every note; "pedal_outer": the
    outer lines only; "key": unchanged). Onsets are never touched."""
    if mode not in OFFSET_MODES:
        raise ValueError(f"unknown offsets mode {mode!r}")
    if mode == "key" or not clean_spans(pedal):
        return list(notes)
    snd = sounding_offsets(notes, pedal)
    pick = None if mode == "pedal" else outer_indices(notes, staves)
    return [({**n, "offset": snd[i]} if (pick is None or i in pick) else n) for i, n in enumerate(notes)]


def spans_to_ticks(pedal, beats: Sequence[float]) -> List[List[int]]:
    """Pedal spans (seconds) -> [[on_tick, off_tick]] (integers, ticks of the score on `beats`): sorted, disjoint,
    clamped to the covered beats (tick 0 .. last beat); spans that vanish on the grid of ticks are dropped and spans
    that touch after rounding are merged."""
    import numpy as np

    from mt.score.beats import beat_position
    from mt.score.model import TICKS_PER_BEAT

    spans = clean_spans(pedal)
    if not spans or len(beats) < 2:
        return []
    last = (len(beats) - 1) * TICKS_PER_BEAT
    pos = beat_position(beats, np.array([t for s in spans for t in s]))
    ticks = [min(max(int(round(TICKS_PER_BEAT * float(p))), 0), last) for p in pos]
    out: List[List[int]] = []
    for a, b in zip(ticks[0::2], ticks[1::2]):
        if b <= a:
            continue
        if out and a <= out[-1][1]:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return out

"""Quantise notes to the tick grid (12 ticks per beat; 16ths or 8th-note triplets) given beats."""

from typing import Any, Dict, List

import numpy as np

from mt.score.beats import beat_position
from mt.score.model import TICKS_PER_BEAT

_BIN = (0.0, 0.25, 0.5, 0.75, 1.0)
_TRI = (0.0, 1 / 3, 2 / 3, 1.0)
_CARRY = 1 - 1 / 24
_SIX = tuple(k / 6 for k in range(7))  # compound meters: eighths and sixteenths of a dotted-quarter beat
_CARRY_COMPOUND = 1 - 1 / 12
COMPOUND_STEP = 2  # ticks of the smallest compound grid step (a sixteenth)


def _snap(frac: float, grid) -> float:
    return min(grid, key=lambda g: abs(g - frac))


def _locate(pos: float):
    b = int(np.floor(pos))
    f = pos - b
    if f > _CARRY:
        b, f = b + 1, 0.0
    return max(b, 0), (f if b >= 0 else 0.0)


def _quantize_compound(notes, beats) -> List[Dict[str, Any]]:
    """Compound meters: every onset and end snaps to k/6 of its beat (ticks 0, 2, .. 10 of 12); the minimum
    duration is one step (2 ticks)."""
    on_pos = beat_position(beats, np.array([n["onset"] for n in notes]))
    off_pos = beat_position(beats, np.array([n["offset"] for n in notes]))

    def tick(pos: float) -> int:
        b = int(np.floor(pos))
        f = pos - b
        if f > _CARRY_COMPOUND:
            b, f = b + 1, 0.0
        if b < 0:
            return 0
        return TICKS_PER_BEAT * b + int(round(TICKS_PER_BEAT * _snap(f, _SIX)))

    out = {}
    for src, n in enumerate(notes):
        on = tick(float(on_pos[src]))
        end = tick(float(off_pos[src]))
        dur = max(end - on, COMPOUND_STEP)
        rec = {"src": src, "pitch": int(n["pitch"]), "onset_tick": on, "dur_tick": dur}
        key = (on, rec["pitch"])
        if key not in out or dur > out[key]["dur_tick"]:
            out[key] = rec
    return sorted(out.values(), key=lambda d: (d["onset_tick"], d["pitch"], d["src"]))


def quantize(notes, beats, triplets: str = "t0", compound: bool = False) -> List[Dict[str, Any]]:
    """Quantise `notes` (dicts with pitch/onset/offset, sorted by (onset, pitch); `src` is the
    index in that order) to ticks. `beats` must already cover all notes.
    `triplets`: "t0" (a beat gets the triplet grid when its onsets fit it clearly and one onset is at
    1/3 or 2/3), "both" (additionally the beat's onsets, snapped to the triplet grid, must include both
    1/3 and 2/3) or "none" (never the triplet grid).
    Returns [{"src", "pitch", "onset_tick", "dur_tick"}] sorted by (onset_tick, pitch, src)."""
    if triplets not in ("t0", "both", "none"):
        raise ValueError(f"unknown triplets rule {triplets!r}")
    notes = list(notes)
    if not notes:
        return []
    if compound:
        return _quantize_compound(notes, beats)
    on_pos = beat_position(beats, np.array([n["onset"] for n in notes]))
    off_pos = beat_position(beats, np.array([n["offset"] for n in notes]))
    loc = [_locate(float(p)) for p in on_pos]

    per_beat: Dict[int, List[float]] = {}
    for b, f in loc:
        per_beat.setdefault(b, []).append(f)
    grids: Dict[int, tuple] = {}
    for b, fs in per_beat.items():
        cb = sum(abs(f - _snap(f, _BIN)) for f in fs)
        ct = sum(abs(f - _snap(f, _TRI)) for f in fs)
        snapped = [_snap(f, _TRI) for f in fs]
        has = [any(abs(x - g) < 1e-9 for x in snapped) for g in (1 / 3, 2 / 3)]
        hit = any(has)
        if triplets == "both":
            hit = all(has)
        elif triplets == "none":
            hit = False
        grids[b] = _TRI if (ct < 0.7 * cb and hit) else _BIN

    out = {}
    for src, n in enumerate(notes):
        b, f = loc[src]
        grid = grids[b]
        on = TICKS_PER_BEAT * b + int(round(TICKS_PER_BEAT * _snap(f, grid)))
        eb, ef = _locate(float(off_pos[src]))
        egrid = grids.get(eb, _BIN)
        end = TICKS_PER_BEAT * eb + int(round(TICKS_PER_BEAT * _snap(ef, egrid)))
        rel = on % TICKS_PER_BEAT
        # an onset snapped to the end of its beat (rel 0) lies in the NEXT beat: use that beat's grid
        sgrid = grid if rel else grids.get(on // TICKS_PER_BEAT, _BIN)
        step = min(int(round(TICKS_PER_BEAT * g)) for g in sgrid if int(round(TICKS_PER_BEAT * g)) > rel) - rel
        dur = max(end - on, step)
        rec = {"src": src, "pitch": int(n["pitch"]), "onset_tick": on, "dur_tick": dur}
        key = (on, rec["pitch"])
        if key not in out or dur > out[key]["dur_tick"]:
            out[key] = rec
    return sorted(out.values(), key=lambda d: (d["onset_tick"], d["pitch"], d["src"]))

"""Candidates for making a beat tracker's output metrically consistent (phase 1b, stage 5b).

Nothing here is tuned: the thresholds are fixed hypotheses that a later stage measures on a development set.

- `local_period` : L(t), the local beat period (length-weighted median of the nearby inter-beat intervals).
- `dedupe`       : candidate A, drop near-duplicate beats.
- `unify_level`  : candidate B, additionally insert missing beats and thin out double-tempo runs.

Both take and return `(beats, downbeats)` in seconds. Downbeats are matched to beats by nearest time.
"""

from typing import List, Optional, Sequence, Tuple

import numpy as np

WINDOW_S = 15.0  # L(t) looks at IBIs whose midpoint is within this many seconds of t
DUP_FRAC = 0.4  # dedupe: drop a beat closer than DUP_FRAC * L(t) to the previously kept one
MAX_PASSES = 3  # unify_level
SNAP_FRAC = 0.15  # inserted beats snap to an onset within SNAP_FRAC * IBI
_DB_MATCH_S = 0.02  # a downbeat belongs to the beat nearest to it if that is closer than this


def _weighted_median(values: np.ndarray, weights: np.ndarray) -> float:
    order = np.argsort(values, kind="stable")
    v = values[order]
    cw = np.cumsum(weights[order])
    return float(v[int(np.searchsorted(cw, 0.5 * cw[-1], side="left"))])


def local_period(beats: Sequence[float], t) -> np.ndarray:
    """L(t): weighted median of the inter-beat intervals whose midpoint lies within 15 s of `t`,
    each interval weighted by its own length (the period covering the most time wins, not the most
    frequent one). If no interval qualifies, the interval with the nearest midpoint is used.
    Scalar in, float out; array in, array out. Needs at least two beats."""
    b = np.asarray(beats, dtype=float)
    if len(b) < 2:
        raise ValueError("local_period needs at least two beats")
    ibi = np.diff(b)
    mid = 0.5 * (b[:-1] + b[1:])
    tt = np.atleast_1d(np.asarray(t, dtype=float))
    out = np.empty(len(tt))
    for k, x in enumerate(tt):
        sel = np.abs(mid - x) <= WINDOW_S
        if sel.any():
            out[k] = _weighted_median(ibi[sel], ibi[sel])
        else:
            out[k] = ibi[int(np.argmin(np.abs(mid - x)))]
    return float(out[0]) if np.ndim(t) == 0 else out


def _flags(beats: np.ndarray, downbeats: Sequence[float]) -> np.ndarray:
    """Boolean per beat: is it (the nearest beat of) a downbeat."""
    f = np.zeros(len(beats), dtype=bool)
    for d in downbeats:
        j = int(np.argmin(np.abs(beats - d)))
        if abs(beats[j] - d) <= _DB_MATCH_S:
            f[j] = True
    return f


def _prep(beats, downbeats) -> Tuple[np.ndarray, np.ndarray]:
    b = np.asarray(list(beats), dtype=float)
    if len(b) and np.any(np.diff(b) <= 0):
        raise ValueError("beats must be strictly increasing")
    return b, _flags(b, downbeats)


def _out(b: np.ndarray, f: np.ndarray) -> Tuple[List[float], List[float]]:
    return [float(x) for x in b], [float(x) for x in b[f]]


def _dedupe(b: np.ndarray, f: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    if len(b) < 3:
        return b, f
    L = local_period(b, b)  # computed once on the input: the weighted median ignores the duplicates
    kept = [0]
    for i in range(1, len(b)):
        if b[i] - b[kept[-1]] < DUP_FRAC * L[i]:
            if f[i] and not f[kept[-1]]:
                kept[-1] = i  # keep the downbeat, drop the earlier plain beat
            # else: drop beat i
        else:
            kept.append(i)
    kept = np.asarray(kept)
    return b[kept], f[kept]


def dedupe(beats: Sequence[float], downbeats: Sequence[float]) -> Tuple[List[float], List[float]]:
    """Candidate A. Walk the beats in time order and drop a beat whose distance to the previously kept
    beat is below 0.4 * L(t) (L = `local_period`). When the beat to be dropped is a downbeat and the
    previously kept one is not, the previous one is dropped instead. Downbeats that lose their beat
    are removed."""
    b, f = _prep(beats, downbeats)
    b, f = _dedupe(b, f)
    return _out(b, f)


def unify_level(
    beats: Sequence[float], downbeats: Sequence[float], onsets: Optional[Sequence[float]] = None
) -> Tuple[List[float], List[float]]:
    """Candidate B. `dedupe`, then up to 3 passes (stopping when a pass changes nothing); each pass
    recomputes L(t) and classifies every IBI by r = IBI / L(midpoint):

    - 1.7 <= r <= 2.4: insert one beat at the midpoint; 2.6 <= r <= 3.4: two at the thirds. With
      `onsets` given, an inserted beat moves to the nearest onset if one lies within 0.15 * IBI.
    - a run of two or more consecutive IBIs with 0.4 <= r < 0.75 (double tempo): keep every other beat
      of the run; the kept phase is the one holding more tracker downbeats (tie: the phase of the
      beat that starts the run).
    - everything else (0.75 <= r < 1.7, expressive timing) is left untouched.

    Downbeats on removed beats are removed; inserted beats are never downbeats.

    Limitation: L(t) adapts within 15 s, so a stretch longer than about 30 s that is tracked at the
    wrong metrical level throughout is NOT corrected (there is deliberately no global rule). This is
    measured in a later stage."""
    b, f = _prep(beats, downbeats)
    b, f = _dedupe(b, f)
    on = None if onsets is None or len(onsets) == 0 else np.sort(np.asarray(list(onsets), dtype=float))
    for _ in range(MAX_PASSES):
        if len(b) < 3:
            break
        ibi = np.diff(b)
        mid = 0.5 * (b[:-1] + b[1:])
        r = ibi / local_period(b, mid)
        n_ibi = len(ibi)
        # runs of double-tempo IBIs
        remove = np.zeros(len(b), dtype=bool)
        i = 0
        while i < n_ibi:
            if 0.4 <= r[i] < 0.75:
                j = i
                while j + 1 < n_ibi and 0.4 <= r[j + 1] < 0.75:
                    j += 1
                if j - i + 1 >= 2:
                    idx = np.arange(i, j + 2)  # beats of the run
                    ph0, ph1 = idx[0::2], idx[1::2]
                    drop = ph1 if f[ph0].sum() >= f[ph1].sum() else ph0
                    remove[drop] = True
                i = j + 1
            else:
                i += 1
        # missing beats
        new_t: List[float] = []
        new_f: List[bool] = []
        changed = bool(remove.any())
        for k in range(len(b)):
            if not remove[k]:
                new_t.append(float(b[k]))
                new_f.append(bool(f[k]))
            if k < n_ibi and not remove[k] and not remove[k + 1]:
                n_ins = 1 if 1.7 <= r[k] <= 2.4 else (2 if 2.6 <= r[k] <= 3.4 else 0)
                if n_ins:
                    ins = [b[k] + ibi[k] * (m + 1) / (n_ins + 1) for m in range(n_ins)]
                    if on is not None:
                        ins = _snap(ins, on, b[k], b[k + 1], SNAP_FRAC * ibi[k])
                    new_t += ins
                    new_f += [False] * n_ins
                    changed = True
        if not changed:
            break
        b, f = np.asarray(new_t), np.asarray(new_f, dtype=bool)
    return _out(b, f)


def _snap(ins: List[float], on: np.ndarray, lo: float, hi: float, tol: float) -> List[float]:
    out = []
    prev = lo
    for k, x in enumerate(ins):
        j = int(np.searchsorted(on, x))
        cands = [on[m] for m in (j - 1, j) if 0 <= m < len(on)]
        best = min(cands, key=lambda c: abs(c - x)) if cands else None
        y = float(best) if best is not None and abs(best - x) <= tol else x
        nxt = ins[k + 1] if k + 1 < len(ins) else hi
        if not (prev < y < nxt):  # never reorder or collide with a neighbour
            y = x
        out.append(y)
        prev = y
    return out

"""Meter inference from beats and downbeats (Phase 1b: denominator is always 4)."""

from collections import Counter
from typing import List, Sequence, Tuple

import numpy as np

MAX_DIST = 0.070


def infer_meter(beats: Sequence[float], downbeats: Sequence[float]) -> Tuple[int, int]:
    """Return (numerator, first_downbeat).

    Each downbeat maps to its nearest beat index (dropped when farther than 70 ms).
    numerator = most common difference of consecutive downbeat indices among 2, 3, 4
    (4 if none occurs); first_downbeat = most common `index % numerator`.
    No usable downbeats -> (4, 0)."""
    b = np.asarray(beats, dtype=float)
    if len(b) == 0 or len(downbeats) == 0:
        return 4, 0
    idx = []
    for d in downbeats:
        i = int(np.argmin(np.abs(b - d)))
        if abs(b[i] - d) <= MAX_DIST:
            idx.append(i)
    idx = sorted(set(idx))
    if not idx:
        return 4, 0
    diffs = Counter(y - x for x, y in zip(idx, idx[1:]) if y - x in (2, 3, 4))
    if diffs:
        best = max(diffs.values())
        # most common; ties -> larger count first, then 4, 2, 3 order is not specified: take smallest
        num = min(k for k, v in diffs.items() if v == best)
    else:
        num = 4
    phases = Counter(i % num for i in idx)
    best = max(phases.values())
    fd = min(k for k, v in phases.items() if v == best)
    return num, fd


def _downbeat_indices(b: np.ndarray, downbeats: Sequence[float]) -> list:
    idx = []
    for d in downbeats:
        i = int(np.argmin(np.abs(b - d)))
        if abs(b[i] - d) <= MAX_DIST:
            idx.append(i)
    return sorted(set(idx))


def anchor_beats(beats: Sequence[float], downbeats: Sequence[float]) -> Tuple[List[float], int, int]:
    """Downbeat-anchored regular grid. Return (beats2, numerator, first_downbeat).

    Every tracker downbeat (mapped to its nearest beat, <= 70 ms, deduplicated) becomes a bar start. The
    numerator is chosen as in `infer_meter`. Between consecutive downbeats (beat indices i, j; k = j - i)
    m = max(1, round(k / numerator)) bars are placed: if k == m * numerator the tracker's beats are kept,
    otherwise the beats strictly between are replaced by m * numerator - 1 equally spaced times. Beats before
    the first and after the last downbeat are kept. first_downbeat = (beats before the first downbeat) % numerator.
    Fewer than two usable downbeats -> (input beats, *infer_meter(...))."""
    b = np.asarray(beats, dtype=float)
    if len(b) == 0 or len(downbeats) == 0:
        return [float(x) for x in b], 4, 0
    idx = _downbeat_indices(b, downbeats)
    if len(idx) < 2:
        num, fd = infer_meter(beats, downbeats)
        return [float(x) for x in b], num, fd
    diffs = Counter(y - x for x, y in zip(idx, idx[1:]) if y - x in (2, 3, 4))
    if diffs:
        best = max(diffs.values())
        num = min(k for k, v in diffs.items() if v == best)
    else:
        num = 4
    out = [float(x) for x in b[: idx[0] + 1]]
    for i, j in zip(idx, idx[1:]):
        k = j - i
        m = max(1, round(k / num))
        if k == m * num:
            out.extend(float(x) for x in b[i + 1: j + 1])
        else:
            n_new = m * num
            t0, t1 = float(b[i]), float(b[j])
            out.extend(t0 + (t1 - t0) * s / n_new for s in range(1, n_new))
            out.append(t1)
    out.extend(float(x) for x in b[idx[-1] + 1:])
    return out, num, idx[0] % num


TERNARY_MIN_ONSETS = 20


def ternary_share(onsets: Sequence[float], beats: Sequence[float]) -> float:
    """Stage 7c statistic S3 of a piece: the distinct onset times (rounded to 1 ms) are placed inside the tracker's
    beat (`beats.beat_position` on the covered beats) and binned to twelfths of a beat (`round(frac * 12) % 12`);
    S3 = (n4 + n8) / (n4 + n8 + n3 + n9), the onsets near 1/3 and 2/3 against those near 1/4 and 3/4.
    0.0 when n4 + n8 + n3 + n9 < 20."""
    from mt.score.beats import beat_position

    if len(onsets) == 0 or len(beats) < 2:
        return 0.0
    t = np.unique(np.round(np.asarray(onsets, dtype=float), 3))
    pos = beat_position(beats, t)
    counts = Counter(int(round((float(p) - float(np.floor(p))) * 12)) % 12 for p in pos)
    ter = counts[4] + counts[8]
    tot = ter + counts[3] + counts[9]
    return ter / tot if tot >= TERNARY_MIN_ONSETS else 0.0

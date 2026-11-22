"""Meter inference from beats and downbeats (Phase 1b: denominator is always 4)."""

from collections import Counter
from typing import Sequence, Tuple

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

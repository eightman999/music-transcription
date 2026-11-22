"""Key estimation: Krumhansl-Kessler profile correlation -> key signature (fifths)."""

import numpy as np

KK_MAJOR = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
KK_MINOR = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])
DUR_CAP = 2.0


def _fifths(major_tonic_pc: int) -> int:
    f = (major_tonic_pc * 7) % 12
    return f - 12 if f > 5 else f


def estimate_key_fifths(notes) -> int:
    """Duration-weighted (each note capped at 2 s) pitch-class histogram correlated with the 24
    KK profiles; a minor key gives the signature of its relative major. Range -6..5. No notes -> 0."""
    hist = np.zeros(12)
    for n in notes:
        hist[n["pitch"] % 12] += min(max(n["offset"] - n["onset"], 0.0), DUR_CAP)
    if hist.sum() <= 0 or np.std(hist) == 0:
        return 0
    best, best_r = 0, -np.inf
    for tonic in range(12):
        for prof, is_minor in ((KK_MAJOR, False), (KK_MINOR, True)):
            r = np.corrcoef(hist, np.roll(prof, tonic))[0, 1]
            if r > best_r:
                best_r = r
                best = _fifths((tonic + 3) % 12 if is_minor else tonic)
    return best

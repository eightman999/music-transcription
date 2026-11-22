"""Key estimation: Krumhansl-Kessler profile correlation -> key signature (fifths)."""

import numpy as np

# Profile weights copied from music21.analysis.discrete (getWeights("major" / "minor")); tests/test_score_key.py
# asserts that each constant equals music21's.
# music21 KrumhanslSchmuckler (Krumhansl-Kessler)
KK_MAJOR = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
KK_MINOR = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])
# music21 TemperleyKostkaPayne
TKP_MAJOR = np.array([0.748, 0.06, 0.488, 0.082, 0.67, 0.46, 0.096, 0.715, 0.104, 0.366, 0.057, 0.4])
TKP_MINOR = np.array([0.712, 0.084, 0.474, 0.618, 0.049, 0.46, 0.105, 0.747, 0.404, 0.067, 0.133, 0.33])
# music21 AardenEssen
AARDEN_MAJOR = np.array([17.7661, 0.145624, 14.9265, 0.160186, 19.8049, 11.3587, 0.291248, 22.062, 0.145624, 8.15494,
                         0.232998, 4.95122])
AARDEN_MINOR = np.array([18.2648, 0.737619, 14.0499, 16.8599, 0.702494, 14.4362, 0.702494, 18.6161, 4.56621, 1.93186,
                         7.37619, 1.75623])
# music21 BellmanBudge
BELLMAN_MAJOR = np.array([16.8, 0.86, 12.95, 1.41, 13.49, 11.93, 1.25, 20.28, 1.8, 8.04, 0.62, 10.57])
BELLMAN_MINOR = np.array([18.16, 0.69, 12.99, 13.34, 1.07, 11.15, 1.38, 21.07, 7.49, 1.53, 0.92, 10.21])
PROFILES = {
    "krumhansl": (KK_MAJOR, KK_MINOR),
    "temperley": (TKP_MAJOR, TKP_MINOR),
    "aarden": (AARDEN_MAJOR, AARDEN_MINOR),
    "bellman": (BELLMAN_MAJOR, BELLMAN_MINOR),
}
DUR_CAP = 2.0


def _fifths(major_tonic_pc: int) -> int:
    f = (major_tonic_pc * 7) % 12
    return f - 12 if f > 5 else f


def estimate_key_fifths(notes, profile: str = "krumhansl") -> int:
    """Duration-weighted (each note capped at 2 s) pitch-class histogram correlated with the 24
    profile keys (`profile`: krumhansl / temperley / aarden / bellman); a minor key gives the signature of its relative major. Range -6..5. No notes -> 0."""
    if profile not in PROFILES:
        raise ValueError(f"unknown key profile {profile!r}")
    major, minor = PROFILES[profile]
    hist = np.zeros(12)
    for n in notes:
        hist[n["pitch"] % 12] += min(max(n["offset"] - n["onset"], 0.0), DUR_CAP)
    if hist.sum() <= 0 or np.std(hist) == 0:
        return 0
    best, best_r = 0, -np.inf
    for tonic in range(12):
        for prof, is_minor in ((major, False), (minor, True)):
            r = np.corrcoef(hist, np.roll(prof, tonic))[0, 1]
            if r > best_r:
                best_r = r
                best = _fifths((tonic + 3) % 12 if is_minor else tonic)
    return best

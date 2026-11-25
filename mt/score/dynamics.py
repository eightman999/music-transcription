"""Dynamics measured on the audio (stage 12a): the level of every detected note at its own pitch, and the MIDI velocity
that plays that level back.

For detectors that report no velocity (YourMT3+ gives 64 for every note). The level of a note is the peak, over its
first second, of the energy in the three spectrogram bins around its fundamental, where a bin shared by several
simultaneous notes is divided between them. One value per note: a crescendo inside a held note is not described.
"""

from typing import Any, Dict, List, Optional, Sequence

import numpy as np

from mt.score.cents import load_mono  # noqa: F401  (re-exported: the CLI reads the wav with it)

NFFT = 4096  # at 44.1 kHz
HOP = 512  # at 44.1 kHz
MAX_SPAN = 1.0  # seconds from the onset that are looked at
REF_PERCENTILE = 95.0
REF_VELOCITY = 112
DB_PER_DECADE = 40.0
VEL_MIN = 8
VEL_MAX = 127
FALLBACK_VELOCITY = 64


def measure_levels(samples, sr: int, notes: Sequence[Dict[str, Any]]) -> List[Optional[float]]:
    """Level of every note in dB (arbitrary reference, same order as `notes`; None = not measured)."""
    from scipy.signal import stft

    out: List[Optional[float]] = [None] * len(notes)
    x = np.asarray(samples, dtype=np.float64)
    if not len(notes) or len(x) == 0:
        return out
    n = int(round(NFFT * sr / 44100.0))
    n += n % 2
    hop = int(round(HOP * sr / 44100.0))
    if len(x) < n:
        return out
    times, spec = None, None
    _, times, spec = stft(x, fs=sr, nperseg=n, noverlap=n - hop, window="hann", padded=False, boundary=None)
    power = (np.abs(spec) ** 2).astype(np.float32)
    n_bins, n_frames = power.shape
    if n_frames == 0:
        return out
    df = sr / n

    plans = {}  # note index -> (bins, a, b)
    for i, note in enumerate(notes):
        if note.get("is_drum"):
            continue
        f0 = 440.0 * 2.0 ** ((int(note["pitch"]) - 69) / 12.0)
        k = int(round(f0 / df))
        if not 1 <= k < n_bins - 1:
            continue
        onset, offset = float(note["onset"]), float(note["offset"])
        a = int(np.searchsorted(times, onset - 1e-9))
        b = int(np.searchsorted(times, min(offset, onset + MAX_SPAN)))
        if b <= a:
            a = int(np.argmin(np.abs(times - (onset + 0.05))))
            b = a + 1
        plans[i] = ((k - 1, k, k + 1), a, b)

    count = np.zeros((n_bins, n_frames), dtype=np.int32)
    for bins, a, b in plans.values():
        for kb in bins:
            count[kb, a:b] += 1
    for i, (bins, a, b) in plans.items():
        energy = np.zeros(b - a, dtype=np.float64)
        for kb in bins:
            energy += power[kb, a:b] / count[kb, a:b]
        out[i] = float(10.0 * np.log10(energy.max() + 1e-12))
    return out


def velocities_from_levels(levels: Sequence[Optional[float]]) -> List[int]:
    """MIDI velocities from levels: the 95th percentile level gets 112, 40 dB per decade, clipped to 8..127; a note without a
    level gets the median of the measured notes' velocities; nothing measured gives 64 everywhere."""
    measured = [lv for lv in levels if lv is not None]
    if not measured:
        return [FALLBACK_VELOCITY] * len(levels)
    ref = float(np.percentile(measured, REF_PERCENTILE))
    vel = {}
    for i, lv in enumerate(levels):
        if lv is not None:
            vel[i] = int(min(VEL_MAX, max(VEL_MIN, round(REF_VELOCITY * 10.0 ** ((lv - ref) / DB_PER_DECADE)))))
    med = int(round(float(np.median(list(vel.values())))))
    return [vel.get(i, med) for i in range(len(levels))]


def dynamics_summary(levels: Sequence[Optional[float]], velocities: Sequence[int]) -> Dict[str, Any]:
    """Summary of a measurement: counts, the reference level, percentiles of level - ref and of the measured notes' velocities."""
    idx = [i for i, lv in enumerate(levels) if lv is not None]
    out: Dict[str, Any] = {"notes": len(levels), "measured": len(idx), "ref_db": None}
    pcts = (5, 25, 50, 75, 95)
    if not idx:
        out["level_percentiles"] = None
        out["velocity_percentiles"] = None
        out["at_floor"] = 0
        out["at_ceiling"] = 0
        return out
    lv = np.array([levels[i] for i in idx], dtype=np.float64)
    ve = np.array([velocities[i] for i in idx], dtype=np.float64)
    ref = float(np.percentile(lv, REF_PERCENTILE))
    out["ref_db"] = ref
    out["level_percentiles"] = {f"p{p}": float(np.percentile(lv - ref, p)) for p in pcts}
    out["velocity_percentiles"] = {f"p{p}": float(np.percentile(ve, p)) for p in pcts}
    out["at_floor"] = int(np.sum(ve == VEL_MIN))
    out["at_ceiling"] = int(np.sum(ve == VEL_MAX))
    return out

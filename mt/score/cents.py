"""Pitch of every detected note in cents (stage 10a): measurement on the audio, the tuning summary, and the rules that
turn a deviation into a quarter-tone accidental or a MIDI pitch bend.

The note detectors report one of 88 keys. Here the spectral peaks of the first partials, read shortly after each
detected onset, give the note's pitch in cents relative to A = 440 Hz equal temperament. One number per note: vibrato
and glides are not described.
"""

from bisect import bisect_right
from typing import Any, Dict, List, Optional, Sequence

import numpy as np

WINDOW_DELAY = 0.04  # seconds after the onset at which the analysis window starts
WINDOW_LEN = 0.30  # seconds
MIN_LEN = 0.12  # seconds: a shorter window is not measured
PARTIALS = (1, 2, 3)
BAND_CENTS = 70.0  # search band around a partial: +- this many cents
CLEAR_RATIO = 4.0  # a peak is clear when its magnitude is at least this many times the median magnitude of the band
BLOCK_CENTS = 100.0  # a partial is blocked by another sounding note's partial within this many cents
BLOCK_PARTIALS = 6  # partials 1..6 of the other notes are considered
AGREE_CENTS = 15.0  # stage 10b: usable partials must agree within this many cents
MIN_NOTES_FOR_OFFSET = 20
MIN_NOTES_PER_KEY = 5
CENTS_RANGE = 70.0  # |cents| of a note in a score document

QUARTER_THRESHOLD = 25.0  # |deviation| in cents from which a note is written a quarter tone away
BEND_THRESHOLD = 10.0  # |deviation| in cents from which a note gets a pitch bend
BEND_RANGE_CENTS = 200.0  # the bend range is +-2 semitones
BEND_POOL = 12  # extra piano channels for bent notes
BEND_GUARD = 0.05  # seconds a channel stays busy after its note ends

_EPS = 1e-9


def _build_block_table():
    """BLOCK[h] = set of pitch differences d = (other pitch - this pitch) for which some partial k in 1..6 of the other note
    lies within 100 cents of partial h of this note."""
    table = {}
    for h in PARTIALS:
        table[h] = frozenset(
            d for d in range(-127, 128)
            if any(abs(1200.0 * np.log2(k / h) + 100.0 * d) <= BLOCK_CENTS + 1e-6 for k in range(1, BLOCK_PARTIALS + 1))
        )
    return table


_BLOCK = _build_block_table()


def blocked_partials(pitch: int, others: Sequence[int]) -> set:
    """Partials h in PARTIALS of a note of `pitch` that are blocked by notes of the given pitches (sounding at the same time)."""
    return {h for h in PARTIALS if any((q - pitch) in _BLOCK[h] for q in others)}


def load_mono(path):
    """Read a wav file as mono float64 samples; returns (samples, sample_rate)."""
    import soundfile as sf

    x, sr = sf.read(str(path), dtype="float64", always_2d=True)
    return x.mean(axis=1), int(sr)


def _nfft(sr: int) -> int:
    n = 1 << 18
    target = (1 << 18) * sr / 44100.0
    while n < target - 1e-9:
        n *= 2
    return n


def _peak_cents(spec_mag: np.ndarray, df: float, centre: float, sr: int) -> Optional[float]:
    """Cents of the highest peak within +-BAND_CENTS of `centre` (Hz) relative to it, or None when no clear peak."""
    lo = centre * 2.0 ** (-BAND_CENTS / 1200.0)
    hi = centre * 2.0 ** (BAND_CENTS / 1200.0)
    if hi >= sr / 2.0:
        return None
    k_lo = int(np.ceil(lo / df))
    k_hi = int(np.floor(hi / df))
    if k_hi - k_lo < 2:
        return None
    band = spec_mag[k_lo:k_hi + 1]
    pk = int(np.argmax(band))
    if pk == 0 or pk == len(band) - 1:
        return None
    med = float(np.median(band))
    if not med > 0.0 or band[pk] < CLEAR_RATIO * med:
        return None
    a, b, c = (float(np.log(band[pk + i])) for i in (-1, 0, 1))
    den = a - 2.0 * b + c
    delta = 0.5 * (a - c) / den if den != 0.0 else 0.0
    freq = (k_lo + pk + delta) * df
    return float(1200.0 * np.log2(freq / centre))


def _select(vals: Dict[int, float]) -> Optional[float]:
    """Stage 10b: the note's value from the cents of its usable partials {h: cents}. The fundamental's value is kept unless another usable
    partial differs from it by more than AGREE_CENTS (then None). Without a usable fundamental at least two other partials are needed and
    all must lie within AGREE_CENTS of each other (the value of the lowest); otherwise None."""
    if 1 in vals:
        return vals[1] if all(abs(v - vals[1]) <= AGREE_CENTS for v in vals.values()) else None
    if len(vals) >= 2 and max(vals.values()) - min(vals.values()) <= AGREE_CENTS:
        return vals[min(vals)]
    return None


def measure_cents(samples, sr: int, notes: Sequence[Dict[str, Any]], pedal=None) -> List[Optional[float]]:
    """Pitch of every note in cents relative to A = 440 Hz equal temperament (same order as `notes`; None = not measured).

    `notes`: dicts with pitch / onset / offset (seconds). The window starts 0.04 s after the onset, is 0.30 s long, cut at the
    next onset of the same pitch and at the end of the audio; shorter than 0.12 s is not measured. The first three partials
    are all looked at; the usable ones (clear peak, not blocked by a partial (1..6) of another note sounding during the window)
    decide by the stage 10b rule of `_select` (its end is the sounding end with the pedal when `pedal` is given)."""
    from scipy.fft import rfft

    x = np.asarray(samples, dtype=np.float64)
    n_audio = len(x)
    out: List[Optional[float]] = [None] * len(notes)
    if not len(notes) or n_audio == 0:
        return out
    nfft = _nfft(sr)
    df = sr / nfft
    onsets = np.array([float(n["onset"]) for n in notes])
    if pedal is not None:
        from mt.score.pedal import sounding_offsets

        ends = np.array(sounding_offsets(notes, pedal), dtype=float)
    else:
        ends = np.array([float(n["offset"]) for n in notes])
    pitches = np.array([int(n["pitch"]) for n in notes])
    by_pitch: Dict[int, List[float]] = {}
    for t, p in zip(onsets, pitches):
        by_pitch.setdefault(int(p), []).append(float(t))
    for v in by_pitch.values():
        v.sort()
    audio_end = n_audio / sr
    for i, n in enumerate(notes):
        p, t = int(pitches[i]), float(onsets[i])
        start = t + WINDOW_DELAY
        ons = by_pitch[p]
        j = bisect_right(ons, t + _EPS)
        stop = min(ons[j], audio_end) if j < len(ons) else audio_end
        length = min(WINDOW_LEN, stop - start)
        if length < MIN_LEN - _EPS:
            continue
        i0 = int(round(start * sr))
        i1 = min(int(round((start + length) * sr)), n_audio)
        if i1 - i0 < 8:
            continue
        w_end = start + length
        live = (onsets < w_end - _EPS) & (ends > start + _EPS)
        live[i] = False
        blocked = blocked_partials(p, [int(q) for q in np.unique(pitches[live])])
        want = [h for h in PARTIALS if h not in blocked]
        if not want:
            continue
        seg = x[i0:i1]
        spec = np.abs(rfft(seg * np.hanning(len(seg)), n=nfft))
        f = 440.0 * 2.0 ** ((p - 69) / 12.0)
        vals = {}
        for h in want:
            c = _peak_cents(spec, df, h * f, sr)
            if c is not None:
                vals[h] = c
        out[i] = _select(vals)
    return out


def tuning_summary(notes: Sequence[Dict[str, Any]], cents: Sequence[Optional[float]]) -> Dict[str, Any]:
    """Summary of measured cents: the tuning offset (median; 0.0 with fewer than 20 measured notes), the A4 frequency it implies,
    counts, the spread (half / 90 % of the measured notes lie within `spread_50` / `spread_90` cents of the offset) and, per key
    with at least 5 measured notes, the median, interquartile range and count of its cents."""
    vals = [(int(n["pitch"]), float(c)) for n, c in zip(notes, cents) if c is not None]
    arr = np.array([c for _, c in vals], dtype=float)
    offset = float(np.median(arr)) if len(arr) >= MIN_NOTES_FOR_OFFSET else 0.0
    dev = np.abs(arr - offset)
    per_key: Dict[int, Dict[str, Any]] = {}
    keys: Dict[int, List[float]] = {}
    for p, c in vals:
        keys.setdefault(p, []).append(c)
    for p in sorted(keys):
        v = np.array(keys[p])
        if len(v) >= MIN_NOTES_PER_KEY:
            per_key[p] = {"median": float(np.median(v)), "iqr": float(np.percentile(v, 75) - np.percentile(v, 25)), "count": int(len(v))}
    return {
        "offset_cents": offset,
        "a4_hz": float(440.0 * 2.0 ** (offset / 1200.0)),
        "measured": int(len(arr)),
        "notes": int(len(notes)),
        "spread_50": float(np.percentile(dev, 50)) if len(dev) else 0.0,
        "spread_90": float(np.percentile(dev, 90)) if len(dev) else 0.0,
        "per_key": per_key,
    }


def summary_for_doc(summary: Dict[str, Any]) -> Dict[str, Any]:
    """The `"tuning"` value of a score document: the summary without the per-key table."""
    return {k: v for k, v in summary.items() if k != "per_key"}


def attach_cents(doc: Dict[str, Any], sorted_notes: Sequence[Dict[str, Any]], cents: Sequence[Optional[float]]) -> Dict[str, Any]:
    """Store `cents` (aligned with `sorted_notes`, the note list sorted by (onset, pitch) that `src` indexes) in `doc` in place:
    `"cents"` on every score note whose source note was measured, and the document's `"tuning"`. Returns the full summary."""
    summary = tuning_summary(sorted_notes, cents)
    for n in doc["notes"]:
        c = cents[n["src"]]
        if c is not None:
            n["cents"] = float(c)
    doc["tuning"] = summary_for_doc(summary)
    return summary


def deviation(doc: Dict[str, Any], note: Dict[str, Any]) -> Optional[float]:
    """Cents of a score note minus the document's tuning offset; None when the note has no measured value."""
    if note.get("cents") is None:
        return None
    return float(note["cents"]) - float(doc.get("tuning", {}).get("offset_cents", 0.0))


def quarter_steps(doc: Dict[str, Any]) -> Dict[int, int]:
    """{src: +1 | -1} for the notes written a quarter tone above (+1) / below (-1) their detected pitch: |deviation| >= 25 cents."""
    out = {}
    for n in doc["notes"]:
        d = deviation(doc, n)
        if d is not None and abs(d) >= QUARTER_THRESHOLD:
            out[n["src"]] = 1 if d > 0 else -1
    return out


def bend_value(dev_cents: float) -> int:
    """Pitch-bend value (-8192..8191) for a deviation in cents with a bend range of +-2 semitones."""
    return int(max(-8191, min(8191, round(dev_cents / BEND_RANGE_CENTS * 8192.0))))


_NAMES = ("C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B")


def key_name(pitch: int) -> str:
    return f"{_NAMES[pitch % 12]}{pitch // 12 - 1}"


def tuning_markdown(summary: Dict[str, Any], title: str = "Tuning") -> str:
    """Markdown report: the summary and the per-key table."""
    lines = [f"# {title}", "",
             f"- offset: {summary['offset_cents']:+.2f} cents (A4 = {summary['a4_hz']:.3f} Hz)",
             f"- measured: {summary['measured']} of {summary['notes']} notes",
             f"- spread around the offset: half of the notes within {summary['spread_50']:.2f} cents, 90 % within {summary['spread_90']:.2f} cents",
             "", "| key | median (cents) | IQR (cents) | count |", "|---|---:|---:|---:|"]
    for p, v in sorted((int(k), v) for k, v in summary["per_key"].items()):
        lines.append(f"| {key_name(p)} | {v['median']:+.2f} | {v['iqr']:.2f} | {v['count']} |")
    return "\n".join(lines) + "\n"

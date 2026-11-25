"""Clean-up of a multi-instrument detection (stage 12b): allowed instruments, and fragments of held notes merged."""

from collections import Counter, defaultdict
from typing import Any, Dict, List, Sequence, Tuple

import numpy as np

MERGE_NFFT = 4096  # at 44.1 kHz
MERGE_HOP = 256  # at 44.1 kHz
MERGE_GAP = 0.3  # seconds: largest gap (negative = overlap) between two pieces that can be one note
MERGE_DIP_DB = 6.0  # a fall of the level at the pitch by less than this: the second piece is not a new note

CONTEXT_SEMITONES = 12
CONTEXT_SECONDS = 2.0


def _name(n: Dict[str, Any]) -> str:
    return str(n.get("instrument", "")).strip().lower()


def restrict_instruments(notes: Sequence[Dict[str, Any]], allowed: Sequence[str]) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    """Keep only allowed instruments: drum events are dropped, a note of another instrument is dropped when an allowed note
    of the same pitch overlaps it, otherwise it is played by the allowed instrument of the nearest allowed note (within
    12 semitones and 2 s), or by the allowed instrument with the most notes. Returns (notes sorted by (onset, pitch), report)."""
    names = {str(a).strip().lower() for a in allowed}
    is_ok = lambda n: (not n.get("is_drum")) and _name(n) in names
    A = [n for n in notes if is_ok(n)]
    if not A:
        present = sorted({str(n.get("instrument", "")) for n in notes})
        raise ValueError(f"no note of an allowed instrument {sorted(names)}; instruments present: {present}")
    by_pitch: Dict[int, List[Dict[str, Any]]] = defaultdict(list)
    for a in A:
        by_pitch[a["pitch"]].append(a)
    counts = Counter((int(a.get("program", 0)), a.get("instrument")) for a in A)
    largest = sorted(counts, key=lambda k: (-counts[k], k[0]))[0]
    on = np.array([a["onset"] for a in A], dtype=float)
    pit = np.array([a["pitch"] for a in A], dtype=float)
    out: List[Dict[str, Any]] = []
    rep = {"drums_dropped": 0, "duplicates_dropped": 0, "reassigned_context": 0, "reassigned_largest": 0}
    to: Counter = Counter()
    for n in notes:
        if n.get("is_drum"):
            rep["drums_dropped"] += 1
            continue
        if is_ok(n):
            out.append(dict(n))
            continue
        if any(a["onset"] < n["offset"] and a["offset"] > n["onset"] for a in by_pitch.get(n["pitch"], [])):
            rep["duplicates_dropped"] += 1
            continue
        near = np.flatnonzero((np.abs(pit - n["pitch"]) <= CONTEXT_SEMITONES) & (np.abs(on - n["onset"]) <= CONTEXT_SECONDS))
        if len(near):
            j = min(near, key=lambda j: (abs(on[j] - n["onset"]), abs(pit[j] - n["pitch"]), j))
            program, instrument = A[j].get("program", 0), A[j].get("instrument")
            rep["reassigned_context"] += 1
        else:
            program, instrument = largest
            rep["reassigned_largest"] += 1
        to[str(instrument)] += 1
        out.append(dict(n, program=program, instrument=instrument, reassigned_from=n.get("instrument")))
    rep["reassigned_to"] = dict(to)
    out.sort(key=lambda n: (n["onset"], n["pitch"]))
    return out, rep


def merge_fragments(samples, sr: int, notes: Sequence[Dict[str, Any]]) -> Tuple[List[Dict[str, Any]], int]:
    """Join a note to the previous one of the same (program, pitch) when they touch (gap <= 0.3 s, overlap allowed) and the
    level at that pitch does not fall by 6 dB or more between them. Returns (notes sorted by (onset, pitch), merges);
    a merged note has "fragments" = the number of detected notes it was made of."""
    from scipy.signal import stft

    x = np.asarray(samples)
    n = int(round(MERGE_NFFT * sr / 44100))
    n += n % 2
    hop = int(round(MERGE_HOP * sr / 44100))
    out: List[Dict[str, Any]] = [dict(m) for m in notes if m.get("is_drum")]
    pitched = [m for m in notes if not m.get("is_drum")]
    if len(x) < n:
        out.extend(dict(m) for m in pitched)
        out.sort(key=lambda m: (m["onset"], m["pitch"]))
        return out, 0
    _, t, Z = stft(x, fs=sr, nperseg=n, noverlap=n - hop, window="hann", padded=False, boundary=None)
    S = 10 * np.log10(np.abs(Z) ** 2 + 1e-12)
    df = sr / n
    nb = S.shape[0]
    groups: Dict[Any, List[Dict[str, Any]]] = defaultdict(list)
    for m in pitched:
        groups[(int(m.get("program", 0)), m["pitch"])].append(m)
    merged = 0
    for (_, p), L in groups.items():
        L.sort(key=lambda m: (m["onset"], m["offset"]))
        k = int(round(440 * 2 ** ((p - 69) / 12) / df))
        if not 1 <= k < nb - 1:
            out.extend(dict(m) for m in L)
            continue
        level = S[k - 1:k + 2].max(axis=0)
        cur, last, frags = dict(L[0]), L[0], 1
        for b in L[1:]:
            if b["onset"] - cur["offset"] <= MERGE_GAP:
                prev = level[(t >= last["onset"]) & (t <= max(last["offset"], last["onset"] + 0.05))]
                around = level[(t >= min(cur["offset"], b["onset"]) - 0.1) & (t <= b["onset"] + 0.05)]
                if len(prev) and len(around) and float(np.median(prev) - around.min()) < MERGE_DIP_DB:
                    cur["offset"] = max(cur["offset"], b["offset"])
                    last = b
                    frags += 1
                    merged += 1
                    continue
            if frags > 1:
                cur["fragments"] = frags
            out.append(cur)
            cur, last, frags = dict(b), b, 1
        if frags > 1:
            cur["fragments"] = frags
        out.append(cur)
    out.sort(key=lambda m: (m["onset"], m["pitch"]))
    return out, merged

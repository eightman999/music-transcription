"""Clean-up of a multi-instrument detection (stage 12b): allowed instruments, and fragments of held notes merged."""

from collections import Counter, defaultdict
from typing import Any, Dict, List, Sequence, Tuple

import numpy as np

MERGE_NFFT = 4096  # at 44.1 kHz
MERGE_HOP = 256  # at 44.1 kHz
MERGE_GAP = 0.05  # seconds: largest gap (negative = overlap) between two pieces that can be one note (0.3 until stage 12d)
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
    """Join a note to the previous one of the same (program, pitch) when they touch (gap <= MERGE_GAP = 0.05 s, overlap allowed) and the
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


def add_notes(notes: Sequence[Dict[str, Any]], second: Sequence[Dict[str, Any]]) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    """Add the notes of a second detector that the first lacks (stage 12c). `notes` (after the instrument restriction, with program /
    instrument) is the reference set, fixed before anything is added. A note of `second` (taken in the order (onset, pitch); drum events
    ignored) is skipped when a pitched reference note of the same pitch overlaps it in time; otherwise it is added, played by the instrument
    of the pitched reference note with the nearest onset among those within 12 semitones and 2 s (ties: smaller pitch distance, then earlier
    in the list), or by the instrument with the most notes (ties: lower program). Returns (notes sorted by (onset, pitch), report); inputs
    are not modified. Raises ValueError when `notes` has no pitched note."""
    ref = [n for n in notes if not n.get("is_drum")]
    if not ref:
        raise ValueError("no pitched note in the reference set")
    by_pitch: Dict[int, List[Dict[str, Any]]] = defaultdict(list)
    for a in ref:
        by_pitch[a["pitch"]].append(a)
    counts = Counter((int(a.get("program", 0)), a.get("instrument")) for a in ref)
    largest = sorted(counts, key=lambda k: (-counts[k], k[0]))[0]
    on = np.array([a["onset"] for a in ref], dtype=float)
    pit = np.array([a["pitch"] for a in ref], dtype=float)
    out: List[Dict[str, Any]] = [dict(n) for n in notes]
    present = 0
    to: Counter = Counter()
    for n in sorted((m for m in second if not m.get("is_drum")), key=lambda m: (m["onset"], m["pitch"])):
        if any(a["onset"] < n["offset"] and a["offset"] > n["onset"] for a in by_pitch.get(n["pitch"], [])):
            present += 1
            continue
        near = np.flatnonzero((np.abs(pit - n["pitch"]) <= CONTEXT_SEMITONES) & (np.abs(on - n["onset"]) <= CONTEXT_SECONDS))
        if len(near):
            j = min(near, key=lambda j: (abs(on[j] - n["onset"]), abs(pit[j] - n["pitch"]), j))
            program, instrument = ref[j].get("program", 0), ref[j].get("instrument")
        else:
            program, instrument = largest
        to[str(instrument)] += 1
        out.append(dict(pitch=n["pitch"], onset=n["onset"], offset=n["offset"], velocity=n.get("velocity", 64), program=program,
                        instrument=instrument, is_drum=False, added_from="second"))
    out.sort(key=lambda n: (n["onset"], n["pitch"]))
    return out, {"already_present": present, "added": int(sum(to.values())), "added_to": dict(to)}


# The five string parts (stage 12e): name, solo program, lowest, highest and centre pitch.
STRING_PARTS = [("Violin I", 40, 55, 103, 79), ("Violin II", 40, 55, 96, 69), ("Viola", 41, 48, 88, 62), ("Cello", 42, 36, 79, 52),
                ("Contrabass", 43, 23, 60, 40)]
SPLIT_SLICE = 0.05  # seconds: onsets that follow each other within this are one slice (chords are assigned together)
SPLIT_MEMORY = 2.0  # seconds: a part remembers its last pitch this long after the end of its last note
SPLIT_RANGE_COST = 100.0  # semitones: cost of a pitch outside the part's range
SPLIT_CENTRE_WEIGHT = 0.25


def _assign_parts(notes: Sequence[Dict[str, Any]], continuity: bool = True) -> List[int]:
    """Part index (into STRING_PARTS) of every note, in the order of `notes`. The notes are taken in the order (onset, higher pitch first);
    onsets within SPLIT_SLICE of the previous one form a slice. Within a slice (highest pitch first) a dynamic programme assigns the parts
    in non-decreasing index (so a lower note never goes to a higher part); the cost of a note for a part is 100 outside its range, plus the
    distance to the part's last pitch (continuity: when the part ended less than SPLIT_MEMORY before the slice, else the distance to its centre),
    plus 0.25 x the distance to its centre. Ties: the smaller part index. continuity=False (evaluation only) always uses the centre."""
    parts = STRING_PARTS
    order = sorted(range(len(notes)), key=lambda i: (notes[i]["onset"], -notes[i]["pitch"]))
    out = [0] * len(notes)
    last: List[Any] = [None] * len(parts)
    i = 0
    while i < len(order):
        j = i + 1
        while j < len(order) and notes[order[j]]["onset"] - notes[order[j - 1]]["onset"] <= SPLIT_SLICE:
            j += 1
        sl = sorted(order[i:j], key=lambda k: -notes[k]["pitch"])
        t0 = notes[order[i]]["onset"]
        ref = [last[p][0] if continuity and last[p] is not None and t0 - last[p][1] <= SPLIT_MEMORY else None for p in range(len(parts))]

        def cost(k, p):
            pit = notes[k]["pitch"]
            _, _, lo, hi, c = parts[p]
            v = SPLIT_RANGE_COST if (pit < lo or pit > hi) else 0.0
            return v + (abs(pit - ref[p]) if ref[p] is not None else abs(pit - c)) + SPLIT_CENTRE_WEIGHT * abs(pit - c)

        n, m = len(sl), len(parts)
        best = np.full((n, m), np.inf)
        arg = np.zeros((n, m), int)
        for p in range(m):
            best[0, p] = cost(sl[0], p)
        for a in range(1, n):
            run, runp = np.inf, 0
            for p in range(m):
                if best[a - 1, p] < run:
                    run, runp = best[a - 1, p], p
                best[a, p] = cost(sl[a], p) + run
                arg[a, p] = runp
        p = int(np.argmin(best[n - 1]))
        assign = [0] * n
        for a in range(n - 1, -1, -1):
            assign[a] = p
            p = int(arg[a, p])
        for a, k in enumerate(sl):
            out[k] = assign[a]
        for a, k in enumerate(sl):
            last[assign[a]] = (notes[k]["pitch"], notes[k]["offset"])
        i = j
    return out


def split_strings(notes: Sequence[Dict[str, Any]], programs: str = "ensemble") -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    """Split the notes of the instrument "Strings" (case-insensitive) into Violin I, Violin II, Viola, Cello and Contrabass by register and
    continuity (see `_assign_parts`); other notes pass through unchanged. A split note gets "instrument" = the part, "part" 0..4,
    "split_from" = "Strings" and "program": programs="ensemble" keeps the note's program (48), "solo" gives 40 / 40 / 41 / 42 / 43.
    Returns (all notes sorted by (onset, pitch), {"split": notes split, "notes_per_part": {part: n}}); inputs are not modified."""
    if programs not in ("ensemble", "solo"):
        raise ValueError(f"programs must be 'ensemble' or 'solo', not {programs!r}")
    idx = [i for i, n in enumerate(notes) if str(n.get("instrument", "")).strip().lower() == "strings" and not n.get("is_drum")]
    parts = _assign_parts([notes[i] for i in idx])
    out: List[Dict[str, Any]] = [dict(n) for n in notes]
    count = Counter()
    for i, p in zip(idx, parts):
        name, solo = STRING_PARTS[p][0], STRING_PARTS[p][1]
        out[i].update(instrument=name, part=p, split_from="Strings")
        if programs == "solo":
            out[i]["program"] = solo
        count[name] += 1
    out.sort(key=lambda n: (n["onset"], n["pitch"]))
    return out, {"split": len(idx), "notes_per_part": {s[0]: count[s[0]] for s in STRING_PARTS}}

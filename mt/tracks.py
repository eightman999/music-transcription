"""Multi-track MIDI in real time for detections with several instruments (stage 12a)."""

from collections import Counter
from typing import Any, Dict, List, Optional, Sequence

import numpy as np

MIN_LEN = 0.03  # seconds


TICKS_PER_BEAT = 480
PITCHED_CHANNELS = [c for c in range(16) if c != 9]


SCORE_FIRST = ["Pipe", "Reed", "Brass", "Chromatic Percussion"]
SCORE_STRINGS = ["Violin I", "Violin II", "Viola", "Cello", "Contrabass"]


def _order(notes, order="count"):
    """Group the notes by (program, is_drum, instrument name) and order the groups: "count" = more notes first, then lower program;
    "score" = Pipe, Reed, Brass, Chromatic Percussion, any other instrument by note count, then Violin I, Violin II, Viola, Cello,
    Contrabass, drums last."""
    if order not in ("count", "score"):
        raise ValueError("order must be 'count' or 'score'")
    groups: Dict[Any, List[int]] = {}
    for i, n in enumerate(notes):
        groups.setdefault((int(n.get("program", 0)), bool(n.get("is_drum", False)), str(n.get("instrument") or "")), []).append(i)
    if order == "count":
        return groups, sorted(groups, key=lambda key: (-len(groups[key]), key[0], key[1], key[2]))

    def rank(key):
        program, is_drum, name = key
        if is_drum:
            return (3, 0, 0, program, name)
        if name in SCORE_FIRST:
            return (0, SCORE_FIRST.index(name), 0, program, name)
        if name in SCORE_STRINGS:
            return (2, SCORE_STRINGS.index(name), 0, program, name)
        return (1, 0, -len(groups[key]), program, name)

    return groups, sorted(groups, key=rank)


def _extend_beats(beats: Sequence[float], notes: Sequence[Dict[str, Any]]) -> List[float]:
    """Beats prepended with the first interval until the first is <= min(0, earliest onset), appended with the last interval until the
    last is >= the latest note end."""
    b = [float(x) for x in beats]
    if len(b) < 2:
        raise ValueError("at least 2 beats are needed")
    if any(y <= x for x, y in zip(b[:-1], b[1:])):
        raise ValueError("beats must be strictly increasing")
    if not notes:
        return b
    first = b[1] - b[0]
    last = b[-1] - b[-2]
    lo = min(0.0, min(float(n["onset"]) for n in notes))
    hi = max(max(float(n["offset"]), float(n["onset"]) + MIN_LEN) for n in notes)
    pre = 0
    while b[0] - pre * first > lo + 1e-12:
        pre += 1
    head = [b[0] - k * first for k in range(pre, 0, -1)]
    tail = []
    k = 1
    while b[-1] + (k - 1) * last < hi - 1e-12:
        tail.append(b[-1] + k * last)
        k += 1
    return head + b + tail


def _meter(ext: Sequence[float], downbeats: Optional[Sequence[float]]):
    """(numerator, pickup) from the downbeats mapped to the nearest extended beat; 4 and 0 without (two) downbeats."""
    if not downbeats:
        return 4, 0
    arr = np.asarray(ext)
    idx = []
    for d in downbeats:
        j = int(np.searchsorted(arr, d))
        if j > 0 and (j == len(arr) or abs(arr[j - 1] - d) <= abs(arr[j] - d)):
            j -= 1
        idx.append(j)
    num = 4
    if len(idx) >= 2:
        c = Counter(y - x for x, y in zip(idx[:-1], idx[1:]))
        num = sorted(c, key=lambda k: (-c[k], k))[0]
        num = max(num, 1)
    return num, idx[0] % num


def tempo_summary(beats: Sequence[float], downbeats: Optional[Sequence[float]], notes: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    """Facts of the tempo map `write_tracks_midi` writes for these arguments: extended beat count, numerator, pickup beats, bars
    (a pickup bar counts as one), offset_seconds (the file is delayed against the recording by -ext[0]), and the 5 / 25 / 50 / 75 / 95th percentiles of 60 / interval over the extended beats."""
    ext = _extend_beats(beats, notes)
    num, pickup = _meter(ext, downbeats)
    bpm = 60.0 / np.diff(ext)
    q = np.percentile(bpm, [5, 25, 50, 75, 95])
    bars = (1 if pickup else 0) + int(np.ceil((len(ext) - pickup) / num))
    return {"beats": len(ext), "numerator": int(num), "pickup": int(pickup), "bars": int(bars), "offset_seconds": float(-ext[0]),
            "bpm_percentiles": {f"p{p}": float(v) for p, v in zip((5, 25, 50, 75, 95), q)}}


def _write_with_tempo_map(notes, path, velocities, beats, downbeats, quantize=None, order="count"):
    import mido

    ext = _extend_beats(beats, notes)
    arr = np.asarray(ext)
    num, pickup = _meter(ext, downbeats)

    def pos(t):
        k = min(max(int(np.searchsorted(arr, t, side="right")) - 1, 0), len(arr) - 2)
        return k + (t - arr[k]) / (arr[k + 1] - arr[k])

    # Tick 0 is the first extended beat and beat k is tick 480 * k: the file is delayed against the recording by -ext[0] seconds.
    def tickf(t):
        return TICKS_PER_BEAT * pos(t)

    def tick(t):
        return int(round(tickf(t)))

    def delta(events):
        events.sort(key=lambda e: (e[0], e[1]))
        out, prev = [], 0
        for t, _, msg in events:
            out.append(msg.copy(time=t - prev))
            prev = t
        out.append(mido.MetaMessage("end_of_track", time=0))
        return out

    groups, keys = _order(notes, order)
    mid = mido.MidiFile(type=1, ticks_per_beat=TICKS_PER_BEAT)
    ev = []
    for k in range(len(ext)):
        j = min(k, len(ext) - 2)
        ev.append((TICKS_PER_BEAT * k, 1, mido.MetaMessage("set_tempo", tempo=int(round((ext[j + 1] - ext[j]) * 1e6)))))
    ev.append((0, 0, mido.MetaMessage("time_signature", numerator=pickup if pickup else num, denominator=4)))
    if pickup:
        ev.append((TICKS_PER_BEAT * pickup, 0, mido.MetaMessage("time_signature", numerator=num, denominator=4)))
    mid.tracks.append(mido.MidiTrack(delta(ev)))
    tracks = []
    free = list(PITCHED_CHANNELS)
    for key in keys:
        program, is_drum, _ = key
        idx = groups[key]
        if is_drum:
            ch = 9
        elif free:
            ch = free.pop(0)
        else:
            raise ValueError("more than 15 pitched instruments")
        name = next((notes[i]["instrument"] for i in idx if notes[i].get("instrument")), None) or f"Program {program}"
        ev = [(0, 0, mido.MetaMessage("track_name", name=str(name))),
              (0, 0, mido.Message("program_change", channel=ch, program=0 if is_drum else min(program, 127)))]
        vels = []
        for i in idx:
            n = notes[i]
            v = int(velocities[i]) if velocities is not None else int(n["velocity"])
            v = min(127, max(1, v))
            vels.append(v)
            on = float(n["onset"])
            end = max(float(n["offset"]), on + MIN_LEN)
            if quantize:
                step = TICKS_PER_BEAT // quantize
                a = max(round(tickf(on) / step) * step, 0)
                b = max(round(tickf(end) / step) * step, a + step)
            else:
                a = max(tick(on), 0)  # a negative time cannot be written
                b = max(tick(end), a + 1)
            ev.append((a, 2, mido.Message("note_on", channel=ch, note=int(n["pitch"]), velocity=v)))
            ev.append((b, 1, mido.Message("note_off", channel=ch, note=int(n["pitch"]), velocity=0)))
        mid.tracks.append(mido.MidiTrack(delta(ev)))
        vels.sort()
        m = len(vels)
        med = float(vels[m // 2]) if m % 2 else 0.5 * (vels[m // 2 - 1] + vels[m // 2])
        tracks.append({"program": program, "is_drum": is_drum, "name": str(name), "notes": len(idx), "velocity_median": med})
    mid.save(str(path))
    return tracks


def write_tracks_midi(notes: Sequence[Dict[str, Any]], path, velocities: Optional[Sequence[int]] = None,
                      beats: Optional[Sequence[float]] = None, downbeats: Optional[Sequence[float]] = None, quantize: Optional[int] = None,
                      order: str = "count") -> List[Dict[str, Any]]:
    """One track per (program, is_drum, instrument name); order="count": more notes first then lower program, order="score": Pipe, Reed,
    Brass, Chromatic Percussion, other instruments by note count, Violin I, Violin II, Viola, Cello, Contrabass, drums last. Note times are in seconds (tempo 120).
    Velocity = velocities[i] when given, else the note's "velocity"; clipped to 1..127. Returns one dict per track.
    With `beats` (seconds) the file carries a tempo map (a tempo event at every beat, 480 ticks per beat) and a time signature;
    quantize=N (with beats only) rounds every note start and end to 1/N of a beat (at least one step long)."""
    _order([], order)  # validates
    if quantize is not None:
        if beats is None:
            raise ValueError("quantize needs beats")
        if isinstance(quantize, bool) or not isinstance(quantize, int) or quantize <= 0 or TICKS_PER_BEAT % quantize:
            raise ValueError(f"quantize must be a positive integer that divides {TICKS_PER_BEAT}")
    if beats is not None:
        return _write_with_tempo_map(notes, path, velocities, beats, downbeats, quantize, order)
    import pretty_midi

    groups, keys = _order(notes, order)
    pm = pretty_midi.PrettyMIDI(initial_tempo=120, resolution=960)
    tracks = []
    for key in keys:
        program, is_drum, _ = key
        idx = groups[key]
        name = next((notes[i]["instrument"] for i in idx if notes[i].get("instrument")), None) or f"Program {program}"
        inst = pretty_midi.Instrument(program=0 if is_drum else min(program, 127), is_drum=is_drum, name=str(name))
        vels = []
        for i in idx:
            n = notes[i]
            v = int(velocities[i]) if velocities is not None else int(n["velocity"])
            v = min(127, max(1, v))
            vels.append(v)
            on = float(n["onset"])
            inst.notes.append(pretty_midi.Note(velocity=v, pitch=int(n["pitch"]), start=on, end=max(float(n["offset"]), on + MIN_LEN)))
        pm.instruments.append(inst)
        vels.sort()
        m = len(vels)
        med = float(vels[m // 2]) if m % 2 else 0.5 * (vels[m // 2 - 1] + vels[m // 2])
        tracks.append({"program": program, "is_drum": is_drum, "name": str(name), "notes": len(idx), "velocity_median": med})
    pm.write(str(path))
    return tracks

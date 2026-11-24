"""Read a MusicXML produced by MuseScore from a 120 BPM MIDI into the evaluation "view".

View: {"time_signature": [n, d], "key_fifths": int, "beats": [...], "downbeats": [...],
       "first_downbeat": int, "notes": [{"pitch", "staff", "onset_beats"}]}.
`onset_beats` is the absolute onset in quarter notes (ties merged); `beats` has one entry per quarter
(seconds = quarter * seconds_per_quarter) from 0 past the last note; `downbeats` are the starts of the
full measures (an incomplete first measure, i.e. a pickup, is not a downbeat);
`first_downbeat` is the index into `beats` of the first downbeat.
"""

import math
from typing import Any, Dict, List

_EPS = 1e-6


def _parse(path):
    from music21 import converter

    return converter.parse(str(path))


def _semitone(pitch) -> int:
    """MIDI semitone of a written pitch. A quarter-tone alteration (alter +-0.5, `--microtones quarter`, stage 10a) is taken off again:
    the written pitch minus 0.5 for a positive fractional alter, plus 0.5 for a negative one (the detected pitch of a quarter-sharp C
    and of a quarter-flat C# is the same sounding pitch; the view reads it as C)."""
    alter = float(pitch.accidental.alter) if pitch.accidental is not None else 0.0
    if alter != int(alter):
        return int(round(float(pitch.ps) - (0.5 if alter > 0 else -0.5)))
    return int(pitch.midi)


def read_musicxml(path, seconds_per_quarter: float = 0.5) -> Dict[str, Any]:
    from music21 import chord, key, meter, note

    score = _parse(path)
    parts = list(score.parts)
    if not parts:
        raise ValueError(f"{path}: no part")
    ts = None
    for p in parts:
        sigs = list(p.recurse().getElementsByClass(meter.TimeSignature))
        if sigs:
            ts = sigs[0]
            break
    ks = None
    for p in parts:
        keys = list(p.recurse().getElementsByClass(key.KeySignature))
        if keys:
            ks = keys[0]
            break
    time_sig = [int(ts.numerator), int(ts.denominator)] if ts is not None else [4, 4]
    key_fifths = int(ks.sharps) if ks is not None else 0

    notes: List[Dict[str, Any]] = []
    for pi, p in enumerate(parts):
        for el in p.recurse().notes:
            if isinstance(el, note.Note):
                members = [el]
            elif isinstance(el, chord.Chord):
                members = list(el.notes)  # each member note carries its own tie
            else:
                continue
            if el.duration.isGrace:
                continue
            off = float(el.getOffsetInHierarchy(score))
            for m in members:
                t = m.tie if m.tie is not None else (el.tie if isinstance(el, note.Note) else None)
                if t is not None and t.type in ("stop", "continue"):
                    continue  # continuation of a tied note
                notes.append({"pitch": _semitone(m.pitch), "staff": pi + 1, "onset_beats": off})
    notes.sort(key=lambda d: (d["onset_beats"], d["pitch"]))

    bar_ql = float(ts.barDuration.quarterLength) if ts is not None else 4.0
    downbeats_q: List[float] = []
    for i, m in enumerate(parts[0].getElementsByClass("Measure")):
        start = float(m.getOffsetInHierarchy(score))
        length = float(m.highestTime)
        if i == 0 and length < bar_ql - _EPS:
            continue  # pickup measure: not a downbeat
        downbeats_q.append(start)
    last = max([n["onset_beats"] for n in notes] + [0.0])
    n_beats = int(math.ceil(last)) + 2
    beats = [i * seconds_per_quarter for i in range(n_beats)]
    first_db = int(round(downbeats_q[0])) if downbeats_q else 0
    tempo_bpm = None
    for p in parts:
        for el in p.recurse().getElementsByClass("MetronomeMark"):
            if el.number:
                tempo_bpm = float(el.getQuarterBPM() or el.number)
                break
        if tempo_bpm:
            break
    return {
        "time_signature": time_sig,
        "key_fifths": key_fifths,
        "beats": beats,
        "downbeats": [q * seconds_per_quarter for q in downbeats_q],
        "downbeats_q": downbeats_q,
        "tempo_bpm": tempo_bpm,
        "first_downbeat": first_db,
        "notes": notes,
    }


def bar_sum_problems(path) -> int:
    """Number of (staff, measure, voice) whose durations do not sum to the measure length
    (the measure length is the time-signature bar, minus declared padding)."""
    score = _parse(path)
    bad = 0
    for p in score.parts:
        for m in p.getElementsByClass("Measure"):
            expected = float(m.barDuration.quarterLength) - float(m.paddingLeft) - float(m.paddingRight)
            voices = list(m.voices)
            streams = voices if voices else [m]
            for v in streams:
                total = sum(float(e.duration.quarterLength) for e in v.notesAndRests if not e.duration.isGrace)
                if abs(total - expected) > 1e-4 and total > 0:
                    bad += 1
                    break
    return bad

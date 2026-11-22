"""Write a score JSON as MusicXML (music21) and MIDI (pretty_midi).

Timeline: tick 0 of the score JSON is placed so that `first_downbeat` falls on a
barline. If first_downbeat > 0 the first written measure is a full measure that
begins with (numerator - first_downbeat) beats of rest; the pickup beats fill
its end (no anacrusis measure in Phase 1b). `written_shift` gives that shift.
"""

import statistics
from fractions import Fraction
from typing import Any, Dict, List, Optional, Tuple

from mt.score.model import TICKS_PER_BEAT, ticks_per_bar, validate_score
from mt.score.voices import to_events

# pitch class -> (step, alter)
_SHARP = {0: ("C", 0), 1: ("C", 1), 2: ("D", 0), 3: ("D", 1), 4: ("E", 0), 5: ("F", 0),
          6: ("F", 1), 7: ("G", 0), 8: ("G", 1), 9: ("A", 0), 10: ("A", 1), 11: ("B", 0)}
_FLAT = {0: ("C", 0), 1: ("D", -1), 2: ("D", 0), 3: ("E", -1), 4: ("E", 0), 5: ("F", 0),
         6: ("G", -1), 7: ("G", 0), 8: ("A", -1), 9: ("A", 0), 10: ("B", -1), 11: ("B", 0)}


def written_shift(doc: Dict[str, Any]) -> int:
    """Ticks added to every score tick so that the first downbeat is on a barline."""
    bar = ticks_per_bar(doc)
    return (-doc["first_downbeat"] * TICKS_PER_BEAT) % bar


def spell(midi: int, key_fifths: int) -> Tuple[str, int, int]:
    """(step, alter, octave) for a MIDI pitch, simple sharp/flat choice by key."""
    pc = midi % 12
    if key_fifths >= 0:
        step, alter = _SHARP[pc]
        if key_fifths >= 6 and pc == 5:
            step, alter = "E", 1
    else:
        step, alter = _FLAT[pc]
        if key_fifths <= -6 and pc == 11:
            step, alter = "C", -1
        if key_fifths <= -6 and pc == 4:
            step, alter = "F", -1
    octave = (midi - alter) // 12 - 1
    return step, alter, octave


def _median_interval(doc: Dict[str, Any]) -> float:
    beats = doc["beats"]
    if len(beats) < 2:
        return 0.5
    return statistics.median(b - a for a, b in zip(beats, beats[1:]))


def _m21_pitch(midi: int, key_fifths: int):
    from music21 import pitch

    step, alter, octave = spell(midi, key_fifths)
    p = pitch.Pitch()
    p.step = step
    p.octave = octave
    if alter:
        p.accidental = pitch.Accidental(alter)
    assert p.midi == midi, (midi, step, alter, octave, p.midi)
    return p


def _build_part(doc, events, n_measures, staff, first):
    """One PartStaff with n_measures full measures holding `events` of one staff."""
    from music21 import clef, key, meter, note, chord, stream, tie, tempo

    bar = ticks_per_bar(doc)
    shift = written_shift(doc)
    kf = doc["key_fifths"]
    part = stream.PartStaff()
    part.id = "P1" if staff == 1 else "P2"
    part.partName = "Piano"

    # split events at barlines -> per measure segments (start, end, event or None)
    segs: List[List[tuple]] = [[] for _ in range(n_measures)]
    for ev in events:
        start = ev["onset_tick"] + shift
        end = start + ev["dur_tick"]
        pos = start
        while pos < end:
            m = pos // bar
            piece_end = min(end, (m + 1) * bar)
            segs[m].append((pos, piece_end, ev, pos == start, piece_end == end))
            pos = piece_end

    for m in range(n_measures):
        meas = stream.Measure(number=m + 1)
        if m == 0:
            meas.insert(0, clef.TrebleClef() if staff == 1 else clef.BassClef())
            meas.insert(0, key.KeySignature(kf))
            meas.insert(0, meter.TimeSignature(f"{doc['time_signature'][0]}/{doc['time_signature'][1]}"))
            if staff == 1 and first is not None:
                meas.insert(0, first)
        cursor = m * bar
        items = []  # (start_in_measure, element)
        for (s, e, ev, is_first, is_last) in segs[m]:
            if s > cursor:
                items.append((cursor - m * bar, note.Rest(quarterLength=Fraction(s - cursor, TICKS_PER_BEAT))))
            ql = Fraction(e - s, TICKS_PER_BEAT)
            pitches = [_m21_pitch(p, kf) for p in ev["pitches"]]
            if len(pitches) == 1:
                el = note.Note(pitches[0], quarterLength=ql)
            else:
                el = chord.Chord(pitches, quarterLength=ql)
            if not is_first and not is_last:
                tp = "continue"
            elif not is_first:
                tp = "stop"
            elif not is_last:
                tp = "start"
            else:
                tp = None
            if tp:
                if len(pitches) == 1:
                    el.tie = tie.Tie(tp)
                else:
                    for n_ in el.notes:
                        n_.tie = tie.Tie(tp)
            items.append((s - m * bar, el))
            cursor = e
        if cursor < (m + 1) * bar:
            items.append((cursor - m * bar, note.Rest(quarterLength=Fraction((m + 1) * bar - cursor, TICKS_PER_BEAT))))
        for off, el in items:
            meas.insert(Fraction(off, TICKS_PER_BEAT), el)
        part.append(meas)
    return part


def write_musicxml(doc: Dict[str, Any], path) -> None:
    """Write the score as two-staff piano MusicXML."""
    from music21 import layout, stream, tempo

    validate_score(doc)
    events = to_events(doc)
    bar = ticks_per_bar(doc)
    shift = written_shift(doc)
    last_end = max(
        [ev["onset_tick"] + ev["dur_tick"] + shift for evs in events.values() for ev in evs] or [0]
    )
    n_measures = max(1, -(-last_end // bar))

    bpm = round(60.0 / _median_interval(doc), 2)
    mark = tempo.MetronomeMark(number=bpm, referent=1.0)

    p1 = _build_part(doc, events[1], n_measures, 1, mark)
    p2 = _build_part(doc, events[2], n_measures, 2, None)
    score = stream.Score()
    score.insert(0, p1)
    score.insert(0, p2)
    score.insert(0, layout.StaffGroup([p1, p2], name="Piano", abbreviation="Pno.", symbol="brace", barTogether=True))
    score.write("musicxml", fp=str(path))


def write_midi(doc: Dict[str, Any], path, velocities: Optional[Dict[int, int]] = None) -> None:
    """Write the quantised score as MIDI at a constant tempo (median beat interval)."""
    import pretty_midi

    validate_score(doc)
    interval = _median_interval(doc)
    bpm = 60.0 / interval
    tick_sec = interval / TICKS_PER_BEAT
    pm = pretty_midi.PrettyMIDI(initial_tempo=bpm)
    right = pretty_midi.Instrument(program=0, name="Right")
    left = pretty_midi.Instrument(program=0, name="Left")
    for n in doc["notes"]:
        vel = 80
        if velocities is not None and n["src"] in velocities:
            vel = int(velocities[n["src"]])
        vel = max(1, min(127, vel))
        pn = pretty_midi.Note(
            velocity=vel,
            pitch=n["pitch"],
            start=n["onset_tick"] * tick_sec,
            end=(n["onset_tick"] + n["dur_tick"]) * tick_sec,
        )
        (right if n["staff"] == 1 else left).notes.append(pn)
    pm.instruments.append(right)
    pm.instruments.append(left)
    pm.write(str(path))

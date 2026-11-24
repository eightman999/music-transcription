"""Write a score JSON as MusicXML (music21) and MIDI (pretty_midi).

Timeline: tick 0 of the score JSON is placed so that `first_downbeat` falls on a
barline. If first_downbeat > 0 the first written measure is a full measure that
begins with (numerator - first_downbeat) beats of rest; the pickup beats fill
its end (no anacrusis measure in Phase 1b). `written_shift` gives that shift.
"""

import statistics
from fractions import Fraction
from typing import Any, Dict, List, Optional, Tuple

from mt.score.cents import BEND_GUARD, BEND_POOL
from mt.score.model import TICKS_PER_BEAT, is_compound, ticks_per_bar, validate_score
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


def _m21_pitch(midi: int, key_fifths: int, quarter: int = 0):
    """music21 pitch of a MIDI pitch; `quarter` = +1 / -1 writes it a quarter tone above / below (stage 10a: alter +-0.5 added)."""
    from music21 import pitch

    step, alter, octave = spell(midi, key_fifths)
    p = pitch.Pitch()
    p.step = step
    p.octave = octave
    if alter or quarter:
        p.accidental = pitch.Accidental(alter + 0.5 * quarter if quarter else alter)
    if not quarter:
        assert p.midi == midi, (midi, step, alter, octave, p.midi)
    return p


_BINARY_SIZES = (48, 36, 24, 18, 12, 9, 6, 3)  # ticks: whole .. 16th, at most one dot


def _decompose_binary(s: int, e: int) -> List[Tuple[int, int]]:
    """Split [s, e) (multiples of 3 ticks) into pieces of a standard duration (no
    double dots, no complex values). Pieces first run up to the next beat."""
    out = []
    while s < e:
        rem = e - s
        if s % TICKS_PER_BEAT:
            take = min(rem, TICKS_PER_BEAT - s % TICKS_PER_BEAT)
        else:
            take = 3
            for size in _BINARY_SIZES:
                if size > rem:
                    continue
                if size in (48, 36, 24) and s % 24:
                    continue
                take = size
                break
        out.append((s, s + take))
        s += take
    return out


def _ticks_per_quarter(doc) -> int:
    """Ticks in one quarter note: 12 for x/4, 8 for a compound x/8 (one beat = one dotted quarter = 12 ticks)."""
    return 8 if is_compound(doc) else TICKS_PER_BEAT


def _decompose_compound(s: int, e: int) -> List[Tuple[int, int]]:
    """Split [s, e) (a span inside one bar of a compound meter, even ticks, 12 ticks per beat) into pieces of a
    standard value with at most one dot. A piece lies inside one beat, except that a span which starts on a
    beat and covers whole beats is written with dotted values of whole beats: dotted whole (4 beats), dotted
    half (2) or dotted quarter (1), largest first (3 beats = dotted half + dotted quarter).
    Inside a beat: 16th (2 ticks) anywhere, eighth (4) anywhere, dotted eighth (6) from the start of the beat
    only, quarter (8) from tick 0 or 4 of the beat."""
    out = []
    while s < e:
        rem = e - s
        r = s % TICKS_PER_BEAT
        if r == 0 and rem >= TICKS_PER_BEAT:
            k = rem // TICKS_PER_BEAT
            take = TICKS_PER_BEAT * next(n for n in (4, 2, 1) if n <= k)
        else:
            room = min(rem, TICKS_PER_BEAT - r)
            take = 2
            for size in (8, 6, 4, 2):
                if size > room:
                    continue
                if size == 8 and r not in (0, 4):
                    continue
                if size == 6 and r != 0:
                    continue
                take = size
                break
        out.append((s, s + take))
        s += take
    return out


def _triplet_beats(events, shift: int) -> set:
    """Written beats in which an event boundary falls on tick 4 or 8."""
    beats = set()
    for ev in events:
        a = ev["onset_tick"] + shift
        for t in (a, a + ev["dur_tick"]):
            if t % TICKS_PER_BEAT in (4, 8):
                beats.add(t // TICKS_PER_BEAT)
    return beats


def _pieces(doc, events, n_measures):
    """Final notation pieces of one staff: (start, end, event or None, tied_from_prev,
    tied_to_next, triplet) covering every tick of the n_measures written measures."""
    bar = ticks_per_bar(doc)
    shift = written_shift(doc)
    total = n_measures * bar
    compound = is_compound(doc)
    tri = set() if compound else _triplet_beats(events, shift)  # no tuplets in compound meters
    cuts = set(range(0, total + 1, bar))
    for b in tri:
        cuts.add(b * TICKS_PER_BEAT)
        cuts.add((b + 1) * TICKS_PER_BEAT)
    cuts = sorted(cuts)

    timeline = []  # (start, end, event or None)
    cursor = 0
    for ev in events:
        s = ev["onset_tick"] + shift
        if s > cursor:
            timeline.append((cursor, s, None))
        timeline.append((s, s + ev["dur_tick"], ev))
        cursor = s + ev["dur_tick"]
    if cursor < total:
        timeline.append((cursor, total, None))

    out = []
    for (s, e, ev) in timeline:
        parts = []
        pos = s
        for c in cuts:
            if pos < c < e:
                parts.append((pos, c))
                pos = c
        parts.append((pos, e))
        final = []
        for (a, b) in parts:
            if compound:
                final.extend((x, y, False) for x, y in _decompose_compound(a, b))
            elif a // TICKS_PER_BEAT in tri and (b - 1) // TICKS_PER_BEAT == a // TICKS_PER_BEAT:
                if b - a not in (4, 8) or a % 4:
                    raise ValueError(f"cannot notate ticks {a}..{b} inside a triplet beat")
                final.append((a, b, True))
            else:
                final.extend((x, y, False) for x, y in _decompose_binary(a, b))
        for i, (a, b, t) in enumerate(final):
            out.append((a, b, ev, i > 0, i < len(final) - 1, t))
    return out


def _voice_elements(doc, events, n_measures, quarter=None):
    """music21 elements of one voice: a list of [start, end, element, triplet] (written ticks) with
    complete 3:2 brackets, covering every tick of the n_measures measures."""
    from music21 import note, chord, tie

    kf = doc["key_fifths"]
    tpq = _ticks_per_quarter(doc)
    elements = []
    for (s, e, ev, tied_prev, tied_next, trip) in _pieces(doc, events, n_measures):
        ql = Fraction(e - s, tpq)
        if ev is None:
            el = note.Rest(quarterLength=ql)
        else:
            pitches = [_m21_pitch(p, kf, quarter.get(sr, 0) if quarter else 0) for p, sr in zip(ev["pitches"], ev["srcs"])]
            el = note.Note(pitches[0], quarterLength=ql) if len(pitches) == 1 \
                else chord.Chord(pitches, quarterLength=ql)
            if tied_prev and tied_next:
                tp = "continue"
            elif tied_prev:
                tp = "stop"
            elif tied_next:
                tp = "start"
            else:
                tp = None
            if tp:
                for n_ in (el.notes if len(pitches) > 1 else [el]):
                    n_.tie = tie.Tie(tp)
        elements.append([s, e, el, trip])
    # complete 3:2 brackets: one per triplet beat
    i = 0
    while i < len(elements):
        if elements[i][3]:
            j = i
            while j + 1 < len(elements) and elements[j + 1][3] \
                    and elements[j + 1][0] // TICKS_PER_BEAT == elements[i][0] // TICKS_PER_BEAT:
                j += 1
            elements[i][2].duration.tuplets[0].type = "start"
            elements[j][2].duration.tuplets[0].type = "stop"
            for k in range(i, j + 1):
                elements[k][2].duration.tuplets[0].bracket = True
            i = j + 1
        else:
            i += 1
    return elements


def _build_part(doc, voices, n_measures, staff, first, pedal_marks=None, quarter=None):
    """One PartStaff with n_measures full measures. `voices` = {voice: events} of this staff.

    Voice 1 is written in every measure (rests fill it). Voice 2 is written only in the measures in
    which it sounds (an event starts there or is tied into it), complete (rests fill the remainder).
    A measure with two voices uses music21 Voice objects (voice 1 stems up, voice 2 stems down);
    any other measure holds its elements directly, exactly as without voices."""
    from music21 import clef, key, meter, stream

    bar = ticks_per_bar(doc)
    tpq = _ticks_per_quarter(doc)
    kf = doc["key_fifths"]
    part = stream.PartStaff()
    part.id = "P1" if staff == 1 else "P2"
    part.partName = "Piano"

    measures = [stream.Measure(number=m + 1) for m in range(n_measures)]
    m0 = measures[0]
    m0.insert(0, clef.TrebleClef() if staff == 1 else clef.BassClef())
    m0.insert(0, key.KeySignature(kf))
    m0.insert(0, meter.TimeSignature(f"{doc['time_signature'][0]}/{doc['time_signature'][1]}"))
    if staff == 1 and first is not None:
        m0.insert(0, first)

    elements1 = _voice_elements(doc, voices.get(1, []), n_measures, quarter)
    elements2 = _voice_elements(doc, voices[2], n_measures, quarter) if voices.get(2) else []
    from music21 import note

    sounding2 = {s // bar for (s, e, el, trip) in elements2 if not isinstance(el, note.Rest)}
    if not sounding2:
        for s, e, el, trip in elements1:
            m = s // bar
            measures[m].insert(Fraction(s - m * bar, tpq), el)
    else:
        containers = {m: {1: stream.Voice(), 2: stream.Voice()} for m in sounding2}
        for m, vs in containers.items():
            vs[1].id = "1"
            vs[2].id = "2"
        for voice, elements in ((1, elements1), (2, elements2)):
            for s, e, el, trip in elements:
                m = s // bar
                if m in containers:
                    el.stemDirection = "up" if voice == 1 else "down"
                    containers[m][voice].insert(Fraction(s - m * bar, tpq), el)
                elif voice == 1:
                    measures[m].insert(Fraction(s - m * bar, tpq), el)
        for m, vs in containers.items():
            measures[m].insert(0, vs[1])
            measures[m].insert(0, vs[2])
    for meas in measures:
        part.append(meas)
    if pedal_marks is not None and staff == 2:
        _add_pedal_marks(doc, part, elements1, pedal_marks)
    return part


def anchor_pedal(spans, elements):
    """Anchor pedal spans (written ticks (on, off)) on `elements` = [(start, end), ...] covering the staff without gaps.

    MuseScore holds the pedal from the start of a mark's first element to the end of its last element, and plays two
    touching marks as a real change. First element: the one whose start is nearest to `on` (tie: the earlier); last element:
    the one whose end is nearest to `off` (tie: the later), not before the first. Marks are placed in order: a mark whose
    first element is not after the previous mark's last element starts on the element following it; when nothing is left
    (it would start after its own last element) the span is absorbed into the previous mark. Touching marks are not merged.
    Returns (marks [(first_index, last_index, on, off)], absorbed_count, dropped_count, touching_count)."""
    if not elements:
        return [], 0, len(spans), 0
    starts = [e[0] for e in elements]
    ends = [e[1] for e in elements]
    marks, absorbed, touching = [], 0, 0
    for on, off in spans:
        a = min(range(len(elements)), key=lambda k: (abs(starts[k] - on), k))
        b = min(range(len(elements)), key=lambda k: (abs(ends[k] - off), -k))
        b = max(b, a)
        if marks and a <= marks[-1][1]:
            a = marks[-1][1] + 1
        if a > b:
            absorbed += 1
            continue
        if marks and a == marks[-1][1] + 1:
            touching += 1
        marks.append((a, b, on, off))
    return marks, absorbed, 0, touching


def _add_pedal_marks(doc, part, elements, report) -> None:
    """One music21 PedalMark per anchored span on the lower staff (voice 1 elements cover the whole staff).
    `report` (dict) receives the totals (spans, marks, absorbed, dropped, touching) and per mark the written start / stop tick
    (start of the first element, end of the last element) next to the document's ticks."""
    from music21 import expressions

    shift = written_shift(doc)
    spans = [(on + shift, off + shift) for on, off in doc.get("pedal", [])]
    marks, absorbed, dropped, touching = anchor_pedal(spans, [(e[0], e[1]) for e in elements])
    for a, b, _, _ in marks:
        part.insert(0, expressions.PedalMark(elements[a][2], elements[b][2]))
    report.update({"spans": len(spans), "marks": len(marks), "absorbed": absorbed, "dropped": dropped, "touching": touching,
                   "written_starts": [elements[a][0] - shift for a, _, _, _ in marks],
                   "written_stops": [elements[b][1] - shift for _, b, _, _ in marks],
                   "doc_starts": [on - shift for _, _, on, _ in marks], "doc_stops": [off - shift for _, _, _, off in marks],
                   "start_errors": [elements[a][0] - on for a, _, on, _ in marks],
                   "stop_errors": [elements[b][1] - off for _, b, _, off in marks]})


def write_musicxml(doc: Dict[str, Any], path, pedal_marks: bool = False, pedal_report: Optional[Dict[str, Any]] = None,
                   microtones: str = "off", microtone_report: Optional[Dict[str, Any]] = None) -> None:
    """Write the score as two-staff piano MusicXML. With `pedal_marks=True` every span of `doc["pedal"]` becomes a pedal mark
    in the lower staff (anchored on whole elements; see `anchor_pedal`); `pedal_report` (a dict) is filled with the counts.
    With `microtones="quarter"` a note whose measured pitch (`"cents"` minus `doc["tuning"]["offset_cents"]`) is at least 25 cents
    away from its key is written a quarter tone above / below its detected pitch (alter +-0.5 added to the usual spelling);
    `microtone_report` receives the number of such notes."""
    from music21 import defaults, layout, metadata, stream, tempo

    if microtones not in ("off", "quarter"):
        raise ValueError(f"unknown microtones mode {microtones!r}")
    validate_score(doc)
    quarter = None
    if microtones == "quarter":
        from mt.score.cents import quarter_steps

        quarter = quarter_steps(doc)
        if microtone_report is not None:
            microtone_report["quarter"] = len(quarter)
    events = to_events(doc)
    bar = ticks_per_bar(doc)
    shift = written_shift(doc)
    last_end = max(
        [ev["onset_tick"] + ev["dur_tick"] + shift for evs in events.values() for ev in evs] or [0]
    )
    staff_voices = {1: {}, 2: {}}
    for (staff, voice), evs in events.items():
        staff_voices[staff][voice] = evs
    n_measures = max(1, -(-last_end // bar))

    bpm = round(60.0 / _median_interval(doc), 2)
    # the beat is a dotted quarter in a compound meter
    mark = tempo.MetronomeMark(number=bpm, referent=1.5 if is_compound(doc) else 1.0)

    p1 = _build_part(doc, staff_voices[1], n_measures, 1, mark, quarter=quarter)
    p2 = _build_part(doc, staff_voices[2], n_measures, 2, None,
                     pedal_report if pedal_marks and doc.get("pedal") and pedal_report is not None else ({} if pedal_marks and doc.get("pedal") else None),
                     quarter=quarter)
    score = stream.Score()
    score.metadata = metadata.Metadata()
    score.metadata.title = str(doc["source"].get("title") or "Transcription")
    score.insert(0, p1)
    score.insert(0, p2)
    score.insert(0, layout.StaffGroup([p1, p2], name="Piano", abbreviation="Pno.", symbol="brace", barTogether=True))
    old_author = defaults.author
    defaults.author = ""  # music21 would otherwise write "Music21" as the composer
    try:
        score.write("musicxml", fp=str(path))
    finally:
        defaults.author = old_author


def _guard_seconds(doc, tick: int, tempo: str, tick_sec: float) -> float:
    """BEND_GUARD (real seconds) expressed in the seconds of the file's constant-tempo timeline at `tick`."""
    beats = doc["beats"]
    if tempo == "constant" or len(beats) < 2:
        return BEND_GUARD
    b = min(max(tick // TICKS_PER_BEAT, 0), len(beats) - 2)
    real_tick = (beats[b + 1] - beats[b]) / TICKS_PER_BEAT
    return BEND_GUARD * tick_sec / real_tick


def _bend_notes(doc, tempo: str, tick_sec: float, bend_pool: int, report: Dict[str, Any]):
    """Plan the pitch bends of `write_midi(midi_cents="bend")`: returns {note index: (channel slot, bend value, start, end)}.

    Notes whose deviation (cents minus the document's tuning offset) is at least 10 cents in absolute value are candidates, taken in
    the order of the document. A slot of the pool is busy from the note's start until 0.05 s (real time) after its end; the first free
    slot is taken, and a candidate for which no slot is free is not bent (counted in `report["overflow"]`)."""
    from mt.score.cents import BEND_THRESHOLD, bend_value, deviation

    busy = [-1.0] * bend_pool
    plan = {}
    cand = overflow = 0
    for i, n in enumerate(doc["notes"]):
        dev = deviation(doc, n)
        if dev is None or abs(dev) < BEND_THRESHOLD:
            continue
        cand += 1
        start = n["onset_tick"] * tick_sec
        end = (n["onset_tick"] + n["dur_tick"]) * tick_sec
        slot = next((c for c in range(bend_pool) if busy[c] <= start + 1e-9), None)
        if slot is None:
            overflow += 1
            continue
        busy[slot] = end + _guard_seconds(doc, n["onset_tick"] + n["dur_tick"], tempo, tick_sec)
        plan[i] = (slot, bend_value(dev), start, end)
    report.update({"candidates": cand, "bent": len(plan), "overflow": overflow, "channels": len({v[0] for v in plan.values()})})
    return plan


def write_midi(doc: Dict[str, Any], path, velocities: Optional[Dict[int, int]] = None, tempo: str = "constant",
               midi_cents: str = "off", midi_report: Optional[Dict[str, Any]] = None, bend_pool: int = BEND_POOL) -> None:
    """Write the quantised score as MIDI. Every note is written with its own `dur_tick`; voices do not matter here.

    The time signature of the score is written, and the tempo is in quarter notes per minute (a beat is 1.5 quarters in
    a compound meter). `tempo="constant"`: one tempo from the median beat interval. `tempo="performed"`: a tempo event at
    every beat, so that beat k sounds at `doc["beats"][k] - doc["beats"][0]`; the note ticks (musical positions) are those
    of the constant file, only the tempo map differs.

    `midi_cents="bend"` (stage 10a): a note whose deviation (its `"cents"` minus `doc["tuning"]["offset_cents"]`) is at least 10 cents
    in absolute value is played with a pitch bend of that many cents (range +-2 semitones). Bent notes go to extra piano channels
    (a pool of `bend_pool` <= 12, never channel 10): a channel is busy from the note's start until 0.05 s after its end, the bend
    precedes the note-on and is reset to 0 shortly after the note (before the channel is free again); a note for which no channel
    is free is written without bend on its normal channel. Controller 64 is copied to every channel in use. `midi_report` receives
    the counts (candidates, bent, overflow, channels)."""
    import pretty_midi

    if tempo not in ("constant", "performed"):
        raise ValueError(f"unknown midi tempo {tempo!r}")
    if midi_cents not in ("off", "bend"):
        raise ValueError(f"unknown midi cents mode {midi_cents!r}")
    if not 0 <= bend_pool <= BEND_POOL:
        raise ValueError(f"bend_pool must be in 0..{BEND_POOL}, got {bend_pool!r}")
    validate_score(doc)
    interval = _median_interval(doc)
    qpb = 1.5 if is_compound(doc) else 1.0  # quarter notes per beat
    bpm = 60.0 / (interval / qpb)
    tick_sec = interval / TICKS_PER_BEAT
    pm = pretty_midi.PrettyMIDI(initial_tempo=bpm)
    pm.time_signature_changes.append(pretty_midi.TimeSignature(int(doc["time_signature"][0]), int(doc["time_signature"][1]), 0.0))
    right = pretty_midi.Instrument(program=0, name="Right")
    left = pretty_midi.Instrument(program=0, name="Left")
    plan = _bend_notes(doc, tempo, tick_sec, bend_pool, midi_report if midi_report is not None else {}) if midi_cents == "bend" else {}
    extra = [pretty_midi.Instrument(program=0, name=f"Bend {c + 1}") for c in range(bend_pool)]
    for i, n in enumerate(doc["notes"]):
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
        if i in plan:
            slot, value, start, end = plan[i]
            inst = extra[slot]
            inst.notes.append(pn)
            inst.pitch_bends.append(pretty_midi.PitchBend(value, start))
            reset = end + 0.8 * _guard_seconds(doc, n["onset_tick"] + n["dur_tick"], tempo, tick_sec)
            inst.pitch_bends.append(pretty_midi.PitchBend(0, reset))
            continue
        (right if n["staff"] == 1 else left).notes.append(pn)
    used = [inst for inst in extra if inst.notes]
    for inst in used:  # bend range +-2 semitones (RPN 0), then back to "no parameter selected"
        for number, value in ((101, 0), (100, 0), (6, 2), (38, 0), (101, 127), (100, 127)):
            inst.control_changes.append(pretty_midi.ControlChange(number=number, value=value, time=0.0))
    for inst in (right, left, *used):  # sustain pedal (stage 9a): controller 64 on every instrument, same tick-to-time mapping as the notes
        for on, off in doc.get("pedal", []):
            inst.control_changes.append(pretty_midi.ControlChange(number=64, value=127, time=on * tick_sec))
            inst.control_changes.append(pretty_midi.ControlChange(number=64, value=0, time=off * tick_sec))
    pm.instruments.append(right)
    pm.instruments.append(left)
    pm.instruments.extend(used)
    if tempo == "constant":
        pm.write(str(path))
        return
    _write_performed(pm, doc, path, qpb)


def _write_performed(pm, doc, path, qpb: float) -> None:
    """Write `pm` (made for the constant tempo) with a tempo event at every beat: replace the tempo map of the file."""
    import io

    import mido

    buf = io.BytesIO()
    pm.write(buf)
    buf.seek(0)
    mid = mido.MidiFile(file=buf)
    tpq = mid.ticks_per_beat
    beats = doc["beats"]
    track = mid.tracks[0]
    absolute, t = [], 0
    for msg in track:
        t += msg.time
        if not (msg.is_meta and msg.type in ("set_tempo", "end_of_track")):
            absolute.append((t, msg))
    end = t
    events = []
    for k in range(len(beats) - 1):
        us = int(round((beats[k + 1] - beats[k]) / qpb * 1e6))  # microseconds per quarter note
        events.append((int(round(k * qpb * tpq)), mido.MetaMessage("set_tempo", tempo=us)))
    merged = sorted([(t0, 1, m) for t0, m in absolute] + [(t0, 0, m) for t0, m in events], key=lambda x: (x[0], x[1]))
    out, prev = [], 0
    for t0, _, m in merged:
        out.append(m.copy(time=t0 - prev))
        prev = t0
    out.append(mido.MetaMessage("end_of_track", time=max(0, end - prev)))
    mid.tracks[0] = mido.MidiTrack(out)
    mid.save(str(path))

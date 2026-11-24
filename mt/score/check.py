"""Consistency checker for written MusicXML.

Independent of the writer: it shares no code with mt.score.write. It re-parses
the file with music21 and compares it with the score JSON (through
`to_events`, the specification of what must be written).
"""

import sys
from collections import Counter
from fractions import Fraction
from typing import Any, Dict, List

from mt.score.model import TICKS_PER_BEAT, bar_start_tick, is_compound, ticks_per_bar
from mt.score.voices import to_events


def _ticks(ql, what: str, problems: List[str], tpq: int = TICKS_PER_BEAT):
    """Quarter length -> integer ticks (`tpq` ticks per quarter: 12 for x/4, 8 for a compound x/8), or None
    (and a problem) if off the tick grid."""
    t = Fraction(ql).limit_denominator(10000) * tpq
    if t.denominator != 1:
        problems.append(f"{what}: {ql} quarter lengths is not a whole number of ticks")
        return None
    return int(t)


_STANDARD_TYPES = ("whole", "half", "quarter", "eighth", "16th")


def check_musescore_loads(path, timeout: float = 120.0, _detail: List[int] = None):
    """True if `mscore` converts the file (exit code 0), False if not, None when `mscore` is not on PATH."""
    import os
    import shutil
    import subprocess
    import tempfile

    exe = shutil.which("mscore")
    if exe is None:
        return None
    with tempfile.TemporaryDirectory() as tmp:
        out = os.path.join(tmp, "out.mscz")
        try:
            r = subprocess.run([exe, "-o", out, str(path)], stdout=subprocess.DEVNULL,
                               stderr=subprocess.DEVNULL, timeout=timeout)
            code = r.returncode
        except subprocess.TimeoutExpired:
            code = -1
    if _detail is not None:
        _detail.append(code)
    return code == 0


def _voice_containers(meas):
    """[(voice number, container)] of a measure: the measure itself as voice 1 when it has no Voice
    objects, otherwise its Voice objects numbered 1, 2, ... in the order of their ids (the writer puts
    voice 1 first; music21 numbers the <voice> elements of the two staves of one part consecutively,
    so the ids themselves are not staff-local)."""
    voices = list(meas.voices)
    if not voices:
        return [(1, meas)]

    def sort_key(iv):
        try:
            return (0, int(iv[1].id))
        except (TypeError, ValueError):
            return (1, iv[0])

    ordered = sorted(enumerate(voices), key=sort_key)
    return [(k, v) for k, (_, v) in enumerate(ordered, start=1)]


def _check_notation(parts, bar_beats: int, problems: List[str], compound: bool = False) -> None:
    """Rules 6 and 7: standard durations, 3:2 tuplets that are complete and inside a beat (no tuplet at all in a
    compound meter, where `bar_beats` is not used and one beat = 12 ticks = 1.5 quarters)."""
    from music21 import note, stream

    tpq = 8 if compound else TICKS_PER_BEAT

    for si, part in enumerate(parts, start=1):
        for meas in part.getElementsByClass(stream.Measure):
            for vi, v in _voice_containers(meas):
                items = sorted(v.getElementsByClass([note.GeneralNote]), key=lambda e: e.offset)
                where = f"staff {si} measure {meas.number} voice {vi}"
                run = []  # consecutive tuplet members: (onset ticks, duration ticks)
                runs = []
                for e in items:
                    d = e.duration
                    on = Fraction(e.offset).limit_denominator(10000) * tpq
                    dl = Fraction(e.quarterLength).limit_denominator(10000) * tpq
                    if d.type not in _STANDARD_TYPES:
                        problems.append(f"{where}: element at tick {float(on):g} has non-standard duration type "
                                        f"'{d.type}' ({float(e.quarterLength):g} quarters)")
                    if d.dots > 1:
                        problems.append(f"{where}: element at tick {float(on):g} has {d.dots} dots (at most 1 allowed)")
                    tups = d.tuplets
                    if tups and compound:
                        problems.append(f"{where}: element at tick {float(on):g} has a tuplet "
                                        f"{[f'{t.numberNotesActual}:{t.numberNotesNormal}' for t in tups]} in a compound meter")
                        continue
                    if tups and not (len(tups) == 1 and tups[0].numberNotesActual == 3
                                     and tups[0].numberNotesNormal == 2):
                        problems.append(f"{where}: element at tick {float(on):g} has tuplet "
                                        f"{[f'{t.numberNotesActual}:{t.numberNotesNormal}' for t in tups]}, only 3:2 is allowed")
                    if tups:
                        if on.denominator != 1 or dl.denominator != 1:
                            continue
                        if run and run[-1][0] + run[-1][1] != on:
                            runs.append(run)
                            run = []
                        run.append((int(on), int(dl)))
                    elif run:
                        runs.append(run)
                        run = []
                if run:
                    runs.append(run)
                for r in runs:
                    start = r[0][0]
                    acc = 0
                    group_start = start
                    ok = start % TICKS_PER_BEAT == 0
                    for (o, dd) in r:
                        acc += dd
                        if acc == TICKS_PER_BEAT:
                            acc = 0
                            group_start = o + dd
                        elif acc > TICKS_PER_BEAT:
                            ok = False
                            break
                    if not ok or acc != 0:
                        problems.append(f"{where}: tuplet starting at tick {start} is not made of complete "
                                        f"beat-contained groups")


def _check_pedal_marks(path, problems: List[str]) -> None:
    """Pedal marks of each part must alternate start, stop, start, stop (no nested or unclosed mark)."""
    import xml.etree.ElementTree as ET

    try:
        root = ET.parse(str(path)).getroot()
    except Exception:  # noqa: BLE001  (an unreadable file is reported by the parser check)
        return
    for pi, part in enumerate(root.iter("part"), 1):
        state = "up"
        for ped in part.iter("pedal"):
            t = ped.get("type")
            if t == "start" and state == "up":
                state = "down"
            elif t == "stop" and state == "down":
                state = "up"
            else:
                problems.append(f"part {pi}: pedal {t!r} while the pedal is {state} (marks must alternate start / stop)")
                return
        if state == "down":
            problems.append(f"part {pi}: pedal mark started and never stopped")


def _sounding_pitch(pitch):
    """Pitch of a music21 pitch as written: the MIDI number (int), or MIDI number + 0.5 for a quarter-tone alteration."""
    ps = float(pitch.ps)
    return int(ps) if ps == int(ps) else ps


def check_musicxml(path, doc: Dict[str, Any], musescore: bool = False, microtones: str = "off") -> List[str]:
    """Return a list of problems (empty list = file is consistent with doc).

    With musescore=True the file must also load in MuseScore (skipped if `mscore` is not installed).
    With microtones="quarter" (stage 10a) a note whose deviation is at least 25 cents is expected a quarter tone above / below its
    detected pitch (`mt.score.cents.quarter_steps`), every other note at its detected pitch; with "off" every note at its pitch."""
    from music21 import converter, chord, note, stream, meter, key

    problems: List[str] = []
    try:
        sc = converter.parse(str(path))
    except Exception as e:  # noqa: BLE001
        return [f"cannot parse {path}: {type(e).__name__}: {e}"]

    parts = list(sc.parts)
    if len(parts) != 2:
        problems.append(f"expected exactly 2 staves (parts), found {len(parts)}")
    n_written = sum(len(list(p.recurse().notes)) for p in parts)
    if doc["notes"] and n_written == 0:
        problems.append("file contains no notes but the score has notes")

    bar = ticks_per_bar(doc)
    compound = is_compound(doc)
    tpq = 8 if compound else TICKS_PER_BEAT  # ticks per quarter note (ticks are 12 per beat)

    # 2 + 3: bar sums and overlaps per voice
    for si, part in enumerate(parts, start=1):
        for meas in part.getElementsByClass(stream.Measure):
            for vi, v in _voice_containers(meas):
                items = sorted(
                    v.getElementsByClass([note.GeneralNote]),
                    key=lambda e: (e.offset, e.quarterLength),
                )
                total = 0
                prev_end = 0
                for e in items:
                    on = _ticks(e.offset, f"staff {si} measure {meas.number} offset", problems, tpq)
                    d = _ticks(e.quarterLength, f"staff {si} measure {meas.number} duration", problems, tpq)
                    if on is None or d is None:
                        continue
                    if on < prev_end:
                        problems.append(
                            f"staff {si} measure {meas.number} voice {vi}: element at tick {on} "
                            f"overlaps the previous one (ends at {prev_end})"
                        )
                    prev_end = max(prev_end, on + d)
                    total += d
                if total != bar:
                    problems.append(
                        f"staff {si} measure {meas.number} voice {vi}: durations sum to {total} ticks, "
                        f"bar length is {bar}"
                    )

    # 4: round trip (onsets, pitches, and also durations) after merging ties
    shift = (-bar_start_tick(doc)) % bar
    expected_on = Counter()
    expected_full = Counter()
    expected_voice2 = {}  # (staff, written measure index) of every voice-2 event piece
    if microtones == "quarter":
        from mt.score.cents import quarter_steps

        steps = quarter_steps(doc)
    else:
        steps = {}
    for (staff, voice), evs in to_events(doc).items():
        for ev in evs:
            for p0, sr in zip(ev["pitches"], ev["srcs"]):
                p = p0 + 0.5 * steps[sr] if sr in steps else p0
                expected_on[(staff, voice, p, ev["onset_tick"] + shift)] += 1
                expected_full[(staff, voice, p, ev["onset_tick"] + shift, ev["dur_tick"])] += 1
            if voice == 2:
                first_m = (ev["onset_tick"] + shift) // bar
                last_m = (ev["onset_tick"] + shift + ev["dur_tick"] - 1) // bar
                for m in range(first_m, last_m + 1):
                    expected_voice2[(staff, m)] = True
    got_on = Counter()
    got_full = Counter()
    for si, part in enumerate(parts, start=1):
        # merge ties ourselves (music21's stripTies drops some start->continue chains after a tuplet)
        found = []  # (offset ticks, voice, element)
        voice2_measures = set()
        for meas in part.getElementsByClass(stream.Measure):
            base = Fraction(meas.offset).limit_denominator(10000) * tpq
            for vi, v in _voice_containers(meas):
                for el in v.getElementsByClass([note.Note, chord.Chord]):
                    off = base + Fraction(el.offset).limit_denominator(10000) * tpq
                    found.append((off, vi, el))
                    if len(list(meas.voices)) == 2 and vi in (1, 2):
                        stems = {m_.stemDirection for m_ in (el.notes if isinstance(el, chord.Chord) else [el])}
                        want = "up" if vi == 1 else "down"
                        if want not in stems:  # a chord stores its stem on its first note only
                            problems.append(f"staff {si} measure {meas.number} voice {vi}: stem direction is "
                                            f"{sorted(stems)}, expected {want}")
                    if vi == 2:
                        voice2_measures.add(int(base // bar))
        for m in sorted(voice2_measures):
            if (si, m) not in expected_voice2:
                problems.append(f"staff {si} measure {m + 1}: voice 2 is written but the score has no voice-2 note there")
        for (sj, m) in sorted(expected_voice2):
            if sj == si and m not in voice2_measures:
                problems.append(f"staff {si} measure {m + 1}: voice 2 is missing (the score has a voice-2 note there)")
        open_chain = {}  # (voice, pitch) -> [onset, duration]
        for off, vi, el in sorted(found, key=lambda t: (t[0], t[1])):
            if off.denominator != 1:
                problems.append(f"staff {si} note offset: {float(off)} ticks is not a whole number of ticks")
                continue
            on = int(off)
            d = _ticks(el.quarterLength, f"staff {si} note duration", problems, tpq)
            if d is None:
                continue
            members = list(el.notes) if isinstance(el, chord.Chord) else [el]
            for n_ in members:
                pm = _sounding_pitch(n_.pitch)
                key_ = (vi, pm)
                tp = n_.tie.type if n_.tie is not None else None
                if tp in ("continue", "stop") and key_ in open_chain and open_chain[key_][0] + open_chain[key_][1] == on:
                    open_chain[key_][1] += d
                else:
                    if tp in ("continue", "stop"):
                        problems.append(f"staff {si} voice {vi}: tie {tp} at tick {on} pitch {pm} has no matching start")
                    open_chain[key_] = [on, d]
                if tp in (None, "stop"):
                    o, dd = open_chain.pop(key_)
                    got_on[(si, vi, pm, o)] += 1
                    got_full[(si, vi, pm, o, dd)] += 1
        for (vi, pm), (o, dd) in open_chain.items():
            problems.append(f"staff {si} voice {vi}: tie from tick {o} pitch {pm} is never closed")
    if got_on != expected_on:
        for k, c in sorted((expected_on - got_on).items()):
            problems.append(f"missing in file: staff {k[0]} voice {k[1]} pitch {k[2]} at tick {k[3]} (x{c})")
        for k, c in sorted((got_on - expected_on).items()):
            problems.append(f"unexpected in file: staff {k[0]} voice {k[1]} pitch {k[2]} at tick {k[3]} (x{c})")
    elif got_full != expected_full:
        for k, c in sorted((expected_full - got_full).items()):
            problems.append(f"wrong duration: expected staff {k[0]} voice {k[1]} pitch {k[2]} tick {k[3]} dur {k[4]} (x{c})")
        for k, c in sorted((got_full - expected_full).items()):
            problems.append(f"wrong duration: found staff {k[0]} voice {k[1]} pitch {k[2]} tick {k[3]} dur {k[4]} (x{c})")

    # 5: time and key signature
    want_ts = "{}/{}".format(*doc["time_signature"])
    for si, part in enumerate(parts, start=1):
        tss = list(part.recurse().getElementsByClass(meter.TimeSignature))
        if not tss:
            problems.append(f"staff {si}: no time signature written")
        elif any(t.ratioString != want_ts for t in tss):
            problems.append(f"staff {si}: time signature {[t.ratioString for t in tss]} != {want_ts}")
        kss = list(part.recurse().getElementsByClass(key.KeySignature))
        if not kss:
            problems.append(f"staff {si}: no key signature written")
        elif any(k.sharps != doc["key_fifths"] for k in kss):
            problems.append(f"staff {si}: key signature {[k.sharps for k in kss]} != {doc['key_fifths']}")

    _check_notation(parts, doc["time_signature"][0], problems, compound)
    _check_pedal_marks(path, problems)

    if musescore:
        detail: List[int] = []
        ok = check_musescore_loads(path, _detail=detail)
        if ok is False:
            problems.append(f"MuseScore cannot load the file (exit {detail[0]})")

    return problems


def main(argv=None) -> int:
    import argparse

    from mt.score.model import load_score

    ap = argparse.ArgumentParser(description="Check a MusicXML file against its score JSON")
    ap.add_argument("musicxml")
    ap.add_argument("score_json")
    ap.add_argument("--musescore", action="store_true", help="also require that MuseScore (mscore) loads the file")
    ap.add_argument("--microtones", choices=["off", "quarter"], default="off", help="expect quarter-tone accidentals (write --microtones quarter)")
    args = ap.parse_args(argv)
    problems = check_musicxml(args.musicxml, load_score(args.score_json), musescore=args.musescore, microtones=args.microtones)
    if problems:
        for p in problems:
            print(p)
        return 1
    print("check: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())

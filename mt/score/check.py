"""Consistency checker for written MusicXML.

Independent of the writer: it shares no code with mt.score.write. It re-parses
the file with music21 and compares it with the score JSON (through
`to_events`, the specification of what must be written).
"""

import sys
from collections import Counter
from fractions import Fraction
from typing import Any, Dict, List

from mt.score.model import TICKS_PER_BEAT, bar_start_tick, ticks_per_bar
from mt.score.voices import to_events


def _ticks(ql, what: str, problems: List[str]):
    """Quarter length -> integer ticks, or None (and a problem) if off the tick grid."""
    t = Fraction(ql).limit_denominator(10000) * TICKS_PER_BEAT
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


def _check_notation(parts, bar_beats: int, problems: List[str]) -> None:
    """Rules 6 and 7: standard durations, 3:2 tuplets that are complete and inside a beat."""
    from music21 import note, stream

    for si, part in enumerate(parts, start=1):
        for meas in part.getElementsByClass(stream.Measure):
            voices = list(meas.voices) or [meas]
            for vi, v in enumerate(voices):
                items = sorted(v.getElementsByClass([note.GeneralNote]), key=lambda e: e.offset)
                where = f"staff {si} measure {meas.number} voice {vi}"
                run = []  # consecutive tuplet members: (onset ticks, duration ticks)
                runs = []
                for e in items:
                    d = e.duration
                    on = Fraction(e.offset).limit_denominator(10000) * TICKS_PER_BEAT
                    dl = Fraction(e.quarterLength).limit_denominator(10000) * TICKS_PER_BEAT
                    if d.type not in _STANDARD_TYPES:
                        problems.append(f"{where}: element at tick {float(on):g} has non-standard duration type "
                                        f"'{d.type}' ({float(e.quarterLength):g} quarters)")
                    if d.dots > 1:
                        problems.append(f"{where}: element at tick {float(on):g} has {d.dots} dots (at most 1 allowed)")
                    tups = d.tuplets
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


def check_musicxml(path, doc: Dict[str, Any], musescore: bool = False) -> List[str]:
    """Return a list of problems (empty list = file is consistent with doc).

    With musescore=True the file must also load in MuseScore (skipped if `mscore` is not installed)."""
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

    # 2 + 3: bar sums and overlaps per voice
    for si, part in enumerate(parts, start=1):
        for meas in part.getElementsByClass(stream.Measure):
            voices = list(meas.voices) or [meas]
            for vi, v in enumerate(voices):
                items = sorted(
                    v.getElementsByClass([note.GeneralNote]),
                    key=lambda e: (e.offset, e.quarterLength),
                )
                total = 0
                prev_end = 0
                for e in items:
                    on = _ticks(e.offset, f"staff {si} measure {meas.number} offset", problems)
                    d = _ticks(e.quarterLength, f"staff {si} measure {meas.number} duration", problems)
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
    for staff, evs in to_events(doc).items():
        for ev in evs:
            for p in ev["pitches"]:
                expected_on[(staff, p, ev["onset_tick"] + shift)] += 1
                expected_full[(staff, p, ev["onset_tick"] + shift, ev["dur_tick"])] += 1
    got_on = Counter()
    got_full = Counter()
    for si, part in enumerate(parts, start=1):
        # merge ties ourselves (music21's stripTies drops some start->continue chains after a tuplet)
        flat = part.flatten()
        open_chain = {}  # pitch -> [onset, duration]
        for el in sorted(flat.notes, key=lambda e: e.offset):
            on = _ticks(el.offset, f"staff {si} note offset", problems)
            d = _ticks(el.quarterLength, f"staff {si} note duration", problems)
            if on is None or d is None:
                continue
            members = list(el.notes) if isinstance(el, chord.Chord) else [el]
            for n_ in members:
                pm = n_.pitch.midi
                tp = n_.tie.type if n_.tie is not None else None
                if tp in ("continue", "stop") and pm in open_chain and open_chain[pm][0] + open_chain[pm][1] == on:
                    open_chain[pm][1] += d
                else:
                    if tp in ("continue", "stop"):
                        problems.append(f"staff {si}: tie {tp} at tick {on} pitch {pm} has no matching start")
                    open_chain[pm] = [on, d]
                if tp in (None, "stop"):
                    o, dd = open_chain.pop(pm)
                    got_on[(si, pm, o)] += 1
                    got_full[(si, pm, o, dd)] += 1
        for pm, (o, dd) in open_chain.items():
            problems.append(f"staff {si}: tie from tick {o} pitch {pm} is never closed")
    if got_on != expected_on:
        for k, c in sorted((expected_on - got_on).items()):
            problems.append(f"missing in file: staff {k[0]} pitch {k[1]} at tick {k[2]} (x{c})")
        for k, c in sorted((got_on - expected_on).items()):
            problems.append(f"unexpected in file: staff {k[0]} pitch {k[1]} at tick {k[2]} (x{c})")
    elif got_full != expected_full:
        for k, c in sorted((expected_full - got_full).items()):
            problems.append(f"wrong duration: expected staff {k[0]} pitch {k[1]} tick {k[2]} dur {k[3]} (x{c})")
        for k, c in sorted((got_full - expected_full).items()):
            problems.append(f"wrong duration: found staff {k[0]} pitch {k[1]} tick {k[2]} dur {k[3]} (x{c})")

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

    _check_notation(parts, doc["time_signature"][0], problems)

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
    args = ap.parse_args(argv)
    problems = check_musicxml(args.musicxml, load_score(args.score_json), musescore=args.musescore)
    if problems:
        for p in problems:
            print(p)
        return 1
    print("check: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())

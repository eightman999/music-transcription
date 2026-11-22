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


def check_musicxml(path, doc: Dict[str, Any]) -> List[str]:
    """Return a list of problems (empty list = file is consistent with doc)."""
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
        try:
            flat = part.stripTies().flatten()
        except Exception as e:  # noqa: BLE001
            problems.append(f"staff {si}: stripTies failed: {type(e).__name__}: {e}")
            continue
        for el in flat.notes:
            on = _ticks(el.offset, f"staff {si} note offset", problems)
            d = _ticks(el.quarterLength, f"staff {si} note duration", problems)
            if on is None or d is None:
                continue
            pitches = [p.midi for p in el.pitches] if isinstance(el, chord.Chord) else [el.pitch.midi]
            for p in pitches:
                got_on[(si, p, on)] += 1
                got_full[(si, p, on, d)] += 1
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

    return problems


def main(argv=None) -> int:
    import argparse

    from mt.score.model import load_score

    ap = argparse.ArgumentParser(description="Check a MusicXML file against its score JSON")
    ap.add_argument("musicxml")
    ap.add_argument("score_json")
    args = ap.parse_args(argv)
    problems = check_musicxml(args.musicxml, load_score(args.score_json))
    if problems:
        for p in problems:
            print(p)
        return 1
    print("check: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())

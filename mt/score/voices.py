"""Voices of a staff: events per (staff, voice) and the optional voice assignment.

A note carries an optional integer key "voice" (1 or 2, absent = 1). Voice 1 is the
upper / main voice of its staff, voice 2 the second one. Notes of one voice starting on
the same tick form a chord whose duration is the longest member's, cut so that it ends no
later than the next onset of that voice. Individual note durations inside a chord are
therefore flattened to the chord duration.
"""

import copy
from typing import Any, Dict, List, Tuple

VOICE_METHODS = ("single", "sustain3", "sustain6")


def to_events(doc: Dict[str, Any]) -> Dict[Tuple[int, int], List[Dict[str, Any]]]:
    """Return {(staff, voice): [event, ...]} for the voices that have notes (always including
    (1, 1) and (2, 1), possibly empty). Events are {"onset_tick", "dur_tick", "pitches", "srcs"},
    sorted by onset and never overlapping within one voice; `dur_tick` is the duration as written."""
    keyed: Dict[Tuple[int, int], Dict[int, List[Dict[str, Any]]]] = {(1, 1): {}, (2, 1): {}}
    for n in doc["notes"]:
        keyed.setdefault((n["staff"], n.get("voice", 1)), {}).setdefault(n["onset_tick"], []).append(n)
    result: Dict[Tuple[int, int], List[Dict[str, Any]]] = {}
    for key in sorted(keyed):
        groups = keyed[key]
        onsets = sorted(groups)
        events = []
        for k, onset in enumerate(onsets):
            members = sorted(groups[onset], key=lambda n: (n["pitch"], n["src"]))
            dur = max(n["dur_tick"] for n in members)
            if k + 1 < len(onsets):
                dur = min(dur, onsets[k + 1] - onset)
            events.append(
                {
                    "onset_tick": onset,
                    "dur_tick": dur,
                    "pitches": [n["pitch"] for n in members],
                    "srcs": [n["src"] for n in members],
                }
            )
        result[key] = events
    return result


def _mean(notes) -> float:
    return sum(n["pitch"] for n in notes) / len(notes)


def _assign_staff(notes: List[Dict[str, Any]], horizon: int) -> Dict[int, int]:
    """Voice (1 or 2) for each note of one staff, keyed by id(note)."""
    import bisect

    notes = sorted(notes, key=lambda n: n["onset_tick"])
    all_onsets = [n["onset_tick"] for n in notes]
    groups: Dict[int, List[Dict[str, Any]]] = {}
    for n in notes:
        groups.setdefault(n["onset_tick"], []).append(n)
    onsets = sorted(groups)
    voice_of: Dict[int, int] = {}
    busy = {1: 0, 2: 0}
    for k, t in enumerate(onsets):
        g = groups[t]
        nxt = onsets[k + 1] if k + 1 < len(onsets) else None
        held = [] if nxt is None else [n for n in g if n["onset_tick"] + n["dur_tick"] >= nxt + horizon]
        held_ids = {id(n) for n in held}
        rest = [n for n in g if id(n) not in held_ids]
        busy_voices = [v for v in (1, 2) if busy[v] > t]
        place: Dict[int, List[Dict[str, Any]]] = {}
        if len(busy_voices) == 1:
            place[2 if busy_voices[0] == 1 else 1] = g
        elif len(busy_voices) == 0:
            if not held:
                place[1] = g
            elif rest:
                if _mean(held) >= _mean(rest):
                    place[1], place[2] = held, rest
                else:
                    place[2], place[1] = held, rest
            else:
                latest = max(n["onset_tick"] + n["dur_tick"] for n in g)
                later = notes[bisect.bisect_right(all_onsets, t):bisect.bisect_left(all_onsets, latest)]
                place[2 if later and _mean(later) > _mean(g) else 1] = g
        else:
            place[1 if busy[1] < busy[2] else 2] = g
        for v, members in place.items():
            held_here = [n for n in members if id(n) in held_ids]
            for n in members:
                voice_of[id(n)] = v
            busy[v] = max(n["onset_tick"] + n["dur_tick"] for n in held_here) if held_here else t
    return voice_of


def assign_voices(doc: Dict[str, Any], method: str) -> Dict[str, Any]:
    """Return a new doc in which every note has "voice" 1 or 2.

    "single": all voice 1. "sustain3" / "sustain6": per staff, a note is held when it still
    sounds at least H (3 / 6) ticks into the next onset group of its staff; held notes keep a
    voice busy and the following groups go to the other voice (see .rdsh/tasks/stage6b.md)."""
    if method not in VOICE_METHODS:
        raise ValueError(f"unknown voices method {method!r}")
    out = copy.deepcopy(doc)
    if method == "single":
        for n in out["notes"]:
            n["voice"] = 1
        return out
    horizon = int(method[len("sustain"):])
    for staff in (1, 2):
        notes = [n for n in out["notes"] if n["staff"] == staff]
        voice_of = _assign_staff(notes, horizon)
        for n in notes:
            n["voice"] = voice_of[id(n)]
    return out

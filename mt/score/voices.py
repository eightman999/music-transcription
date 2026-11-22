"""One voice per staff (Phase 1b scope).

Deliberate simplification: every staff is a single monophonic sequence of chord
events; there are no independent voices yet. Notes starting on the same tick of
a staff form one chord whose duration is the longest member's, cut so that it
ends no later than the next event of that staff. Individual note durations
inside a chord are therefore flattened to the chord duration.
"""

from typing import Any, Dict, List


def to_events(doc: Dict[str, Any]) -> Dict[int, List[Dict[str, Any]]]:
    """Return {1: [event, ...], 2: [...]} with events
    {"onset_tick", "dur_tick", "pitches", "srcs"} sorted by onset, never overlapping."""
    result: Dict[int, List[Dict[str, Any]]] = {1: [], 2: []}
    for staff in (1, 2):
        groups: Dict[int, List[Dict[str, Any]]] = {}
        for n in doc["notes"]:
            if n["staff"] == staff:
                groups.setdefault(n["onset_tick"], []).append(n)
        onsets = sorted(groups)
        for k, onset in enumerate(onsets):
            members = sorted(groups[onset], key=lambda n: (n["pitch"], n["src"]))
            dur = max(n["dur_tick"] for n in members)
            if k + 1 < len(onsets):
                dur = min(dur, onsets[k + 1] - onset)
            result[staff].append(
                {
                    "onset_tick": onset,
                    "dur_tick": dur,
                    "pitches": [n["pitch"] for n in members],
                    "srcs": [n["src"] for n in members],
                }
            )
    return result

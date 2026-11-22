"""Post-processing of a score JSON with staves assigned."""

import copy
from typing import Any, Dict

MAX_GAP = 3


def tidy(doc: Dict[str, Any]) -> Dict[str, Any]:
    """Per staff, lengthen a note that ends before the next onset on that staff when the gap is
    at most 3 ticks (the next onset is on the grid, so the new end is too). Never shortens a note,
    never changes an onset. Returns a new doc."""
    out = copy.deepcopy(doc)
    for staff in (1, 2):
        notes = [n for n in out["notes"] if n["staff"] == staff]
        onsets = sorted({n["onset_tick"] for n in notes})
        for n in notes:
            nxt = next((o for o in onsets if o > n["onset_tick"]), None)
            if nxt is None:
                continue
            end = n["onset_tick"] + n["dur_tick"]
            if 0 < nxt - end <= MAX_GAP:
                n["dur_tick"] = nxt - n["onset_tick"]
    return out

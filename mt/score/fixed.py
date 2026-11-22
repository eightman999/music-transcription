"""Baseline (i): the old fixed-BPM method expressed as a score JSON."""

import math
from typing import Any, Dict, List

from mt.score.model import TICKS_PER_BEAT


def fixed_bpm_score(notes: List[Dict[str, Any]], bpm: float = 120.0, hand_split_pitch: int = 60) -> Dict[str, Any]:
    """Quantise note events (onset/offset in seconds) to a fixed-BPM 16th grid.

    Onset and end are rounded to the nearest 16th (ticks 0, 3, 6, 9 of 12);
    dur_tick >= 3; staff 1 when pitch >= hand_split_pitch else staff 2.
    Two notes of the same pitch on the same onset tick: the first is kept.
    `src` indexes the input list sorted by (onset, pitch).
    """
    beat = 60.0 / bpm
    ordered = sorted(notes, key=lambda n: (n["onset"], n["pitch"]))
    out = []
    seen = set()
    for src, n in enumerate(ordered):
        on = max(0, 3 * round(n["onset"] / beat * TICKS_PER_BEAT / 3))
        end = 3 * round(n["offset"] / beat * TICKS_PER_BEAT / 3)
        dur = max(3, end - on)
        if (on, n["pitch"]) in seen:
            continue
        seen.add((on, n["pitch"]))
        out.append(
            {
                "src": src,
                "pitch": int(n["pitch"]),
                "onset_tick": on,
                "dur_tick": dur,
                "staff": 1 if n["pitch"] >= hand_split_pitch else 2,
            }
        )
    out.sort(key=lambda d: (d["onset_tick"], d["pitch"], d["src"]))
    last = max([d["onset_tick"] + d["dur_tick"] for d in out] or [0])
    n_beats = max(2, math.ceil(last / TICKS_PER_BEAT) + 1)
    return {
        "source": {"notes": "input note list", "method": "fixed_bpm"},
        "time_signature": [4, 4],
        "key_fifths": 0,
        "beats": [i * beat for i in range(n_beats)],
        "first_downbeat": 0,
        "notes": out,
    }

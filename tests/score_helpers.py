"""Shared helpers for the score tests."""

import random


def make_doc(notes, time_signature=(4, 4), key_fifths=0, first_downbeat=0, n_beats=None, method="test"):
    """Build a score JSON; notes are (pitch, onset_tick, dur_tick, staff) tuples."""
    notes = sorted(notes, key=lambda t: (t[1], t[0]))
    last = max([n[1] for n in notes] or [0])
    if n_beats is None:
        n_beats = last // 12 + 2
    return {
        "source": {"notes": "hand made", "method": method},
        "time_signature": list(time_signature),
        "key_fifths": key_fifths,
        "beats": [0.5 * i for i in range(n_beats)],
        "first_downbeat": first_downbeat,
        "notes": [
            {"src": i, "pitch": p, "onset_tick": o, "dur_tick": d, "staff": s}
            for i, (p, o, d, s) in enumerate(notes)
        ],
    }


def scale_doc():
    """C major scale in quarter notes (right hand)."""
    return make_doc([(60 + k, 12 * i, 12, 1) for i, k in enumerate([0, 2, 4, 5, 7, 9, 11, 12])])


GRID = [0, 3, 4, 6, 8, 9]


def random_doc(seed=1234, n=300):
    """n random valid notes (unique (onset, pitch)), both staves, 4/4."""
    rng = random.Random(seed)
    seen = set()
    notes = []
    while len(notes) < n:
        onset = rng.randrange(0, 40) * 12 + rng.choice(GRID)
        end = onset + rng.randrange(1, 4) * 12 + rng.choice(GRID) - onset % 12
        if end <= onset:
            continue
        staff = rng.choice([1, 2])
        pitch = rng.randrange(60, 84) if staff == 1 else rng.randrange(36, 60)
        if (onset, pitch) in seen:
            continue
        seen.add((onset, pitch))
        notes.append((pitch, onset, end - onset, staff))
    return make_doc(notes, first_downbeat=2)

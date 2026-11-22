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


def random_beat_contained_doc(seed, n_beats=24, time_signature=(4, 4), first_downbeat=0, p_triplet=1 / 3):
    """Random valid doc obeying the no-mixed-beat rule: per staff and beat either triplet
    boundaries (0, 4, 8) or 16th boundaries (0, 3, 6, 9); notes run between chosen boundaries."""
    rng = random.Random(seed)
    notes = []
    for staff in (1, 2):
        bounds = []
        for b in range(n_beats):
            pts = [0, 4, 8] if rng.random() < p_triplet else [0, 3, 6, 9]
            bounds += [b * 12 + p for p in pts if p == 0 or rng.random() < 0.6]
        bounds.append(n_beats * 12)
        i = 0
        while i < len(bounds) - 1:
            j = min(len(bounds) - 1, i + rng.choice([1, 1, 1, 2, 3, 5]))
            if rng.random() < 0.75:
                base = rng.randrange(60, 84) if staff == 1 else rng.randrange(36, 60)
                for p in {base, base + rng.choice([0, 3, 4, 7])}:
                    notes.append((p, bounds[i], bounds[j] - bounds[i], staff))
            i = j
    return make_doc(notes, time_signature=time_signature, first_downbeat=first_downbeat, n_beats=n_beats + 1)


def random_doc(seed=1234, n=300):
    """Exactly n random valid notes, both staves, 4/4, obeying the no-mixed-beat rule."""
    base = random_beat_contained_doc(seed, n_beats=150, first_downbeat=2)
    notes = [(x["pitch"], x["onset_tick"], x["dur_tick"], x["staff"]) for x in base["notes"]][:n]
    assert len(notes) == n
    return make_doc(notes, first_downbeat=2)

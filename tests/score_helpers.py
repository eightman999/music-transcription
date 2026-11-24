"""Shared helpers for the score tests."""

import random


def make_doc(notes, time_signature=(4, 4), key_fifths=0, first_downbeat=0, n_beats=None, method="test"):
    """Build a score JSON; notes are (pitch, onset_tick, dur_tick, staff[, voice]) tuples
    (the "voice" key is written only for tuples that give it)."""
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
            {"src": i, "pitch": t[0], "onset_tick": t[1], "dur_tick": t[2], "staff": t[3],
             **({"voice": t[4]} if len(t) > 4 else {})}
            for i, t in enumerate(notes)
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


def two_voice_doc(time_signature=(4, 4), n_bars=8):
    """Two voices per staff over n_bars bars (4/4 or 3/4).

    Staff 1: half-note melody (voice 1, every bar; in 4/4 two half notes, in 3/4 one dotted half)
    over eighth-note accompaniment (voice 2) in bars 1, 2 (second half only), 3 (last beat, tied
    into bar 4), 4 and 5 (a triplet beat and a quarter). Staff 2: quarter-note chords (voice 1,
    every bar) above a whole-bar bass note (voice 2) in bars 1, 3 and 5; a bass note in the second half of bar 6
    ties into bar 7."""
    num = time_signature[0]
    bar = 12 * num
    notes = []
    for b in range(n_bars):
        o = b * bar
        if num == 4:
            notes += [(76 + b % 3, o, 24, 1, 1), (77, o + 24, 24, 1, 1)]
        else:
            notes += [(76 + b % 3, o, 36, 1, 1)]
        for k in range(num):
            notes += [(52 + k, o + 12 * k, 12, 2, 1), (56 + k, o + 12 * k, 12, 2, 1)]
        if b % 2 == 0 and b != 6:
            notes.append((40, o, bar, 2, 2))
    notes += [(60 + k % 3, 1 * bar + 6 * k, 6, 1, 2) for k in range(2 * num)]
    notes += [(60 + k % 3, 2 * bar + 6 * k, 6, 1, 2) for k in range(2 * num // 2, 2 * num)]
    notes.append((62, 3 * bar + bar - 12, 24, 1, 2))  # crosses into bar 4
    notes += [(59, 5 * bar, 4, 1, 2), (60, 5 * bar + 4, 4, 1, 2), (61, 5 * bar + 8, 4, 1, 2), (62, 5 * bar + 12, 12, 1, 2)]
    notes.append((38, 5 * bar + bar // 2, bar // 2 + 12, 2, 2))  # second half of bar 6, ties into bar 7
    return make_doc(notes, time_signature=time_signature, n_beats=n_bars * num + 2)


COMPOUND_GRID = [0, 2, 4, 6, 8, 10]


def random_compound_doc(seed, n_beats=12, time_signature=(6, 8), first_downbeat=0):
    """Random valid compound doc: per staff the boundaries are random points of the six-step grid of every beat;
    notes (some chords) run between chosen boundaries, so they may be tied across beats and barlines."""
    rng = random.Random(seed)
    notes = []
    for staff in (1, 2):
        bounds = []
        for b in range(n_beats):
            bounds += [b * 12 + p for p in COMPOUND_GRID if p == 0 or rng.random() < 0.55]
        bounds.append(n_beats * 12)
        i = 0
        while i < len(bounds) - 1:
            j = min(len(bounds) - 1, i + rng.choice([1, 1, 1, 2, 3, 5, 7]))
            if rng.random() < 0.75:
                base = rng.randrange(60, 84) if staff == 1 else rng.randrange(36, 60)
                for p in {base, base + rng.choice([0, 3, 4, 7])}:
                    notes.append((p, bounds[i], bounds[j] - bounds[i], staff))
            i = j
    return make_doc(notes, time_signature=time_signature, first_downbeat=first_downbeat, n_beats=n_beats + 1)

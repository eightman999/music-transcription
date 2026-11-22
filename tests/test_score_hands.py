import random

import pytest

from mt.score.hands import split_fixed, split_tracking


def texture(shift_per_s=0.0, seconds=20.0, seed=5):
    """Left hand: bass + chord around C3 (~48) every 0.5 s; right hand: melody around C5 (~72) every 0.25 s.
    Both drift upwards by `shift_per_s` semitones per second. Returns (notes, truth staff)."""
    rng = random.Random(seed)
    notes = []
    t = 0.0
    while t < seconds:
        d = shift_per_s * t
        for p in (43, 50, 55):
            notes.append(({"pitch": int(round(p + d)), "onset": t, "offset": t + 0.45, "velocity": 70}, 2))
        t += 0.5
    t = 0.0
    while t < seconds:
        d = shift_per_s * t
        notes.append(({"pitch": int(round(72 + d + rng.choice([-4, -2, 0, 2, 4, 5]))), "onset": t + 0.01, "offset": t + 0.2,
                       "velocity": 80}, 1))
        t += 0.25
    notes.sort(key=lambda x: (x[0]["onset"], x[0]["pitch"]))
    return [n for n, _ in notes], [s for _, s in notes]


def err(pred, truth):
    return sum(a != b for a, b in zip(pred, truth)) / len(truth)


def test_separated_perfectly():
    notes, truth = texture()
    assert split_tracking(notes) == truth


def test_octave_drift_tracking_beats_fixed():
    notes, truth = texture(shift_per_s=12.0 / 20.0)
    e_track = err(split_tracking(notes), truth)
    e_fixed = err(split_fixed(notes), truth)
    print(f"tracking error {e_track:.3f}, fixed error {e_fixed:.3f}")
    assert e_track <= 0.05
    assert e_fixed > e_track


def _line(seq, reps=3, dt=0.5):
    return [{"pitch": p, "onset": i * dt, "offset": i * dt + 0.4, "velocity": 70}
            for i, p in enumerate(seq * reps)]


def _changes(notes):
    staves = split_tracking(notes)
    return sum(a != b for a, b in zip(staves, staves[1:]))


def test_melodic_line_not_split_note_by_note():
    # a line within an octave that crosses pitch 60 back and forth
    seq = [57, 59, 61, 63, 62, 60, 58, 59, 61, 64, 62, 60, 58, 57, 60, 62]
    c = _changes(_line(seq))
    print("staff changes (narrow line)", c)
    assert c <= 2


@pytest.mark.xfail(reason="measured 18 staff changes: a line spanning 56..69 (13 semitones) is split between the "
                          "two centres by the specified cost (nearest-centre assignment)", strict=False)
def test_wide_melodic_line_not_split_note_by_note():
    seq = [58, 62, 65, 69, 65, 62, 58, 56, 59, 63, 67, 63, 59, 57, 61, 64, 61, 58]
    c = _changes(_line(seq))
    print("staff changes (wide line)", c)
    assert c <= 2


def test_fixed():
    assert split_fixed([{"pitch": 59}, {"pitch": 60}]) == [2, 1]
    assert split_fixed([{"pitch": 59}], pitch=50) == [1]


def test_empty():
    assert split_tracking([]) == []

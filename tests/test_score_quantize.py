import random

import pytest

from mt.score.model import GRID_MODS
from mt.score.quantize import quantize

BEATS = [0.5 * i for i in range(40)]  # 120 BPM


def note(onset, offset, pitch=60):
    return {"pitch": pitch, "onset": onset, "offset": offset, "velocity": 80}


def test_exact_16ths_with_jitter():
    rng = random.Random(3)
    notes, expect = [], []
    for beat in range(2, 14):
        for s in range(4):
            t = 0.5 * beat + 0.125 * s + rng.uniform(-0.015, 0.015)
            notes.append(note(t, t + 0.1, 60 + s))
            expect.append((12 * beat + 3 * s, 60 + s))
    notes.sort(key=lambda n: (n["onset"], n["pitch"]))
    out = quantize(notes, BEATS)
    assert [(q["onset_tick"], q["pitch"]) for q in out] == sorted(expect)


def test_triplet_beat_next_to_straight_8ths():
    sp = 0.5
    rng = random.Random(1)
    notes = []
    for k, f in enumerate([0, 1 / 3, 2 / 3]):  # beat 4: triplet
        t = sp * (4 + f) + rng.uniform(-0.01, 0.01)
        notes.append(note(t, t + 0.1, 60 + k))
    for k, f in enumerate([0, 0.5]):  # beat 5: straight 8ths
        t = sp * (5 + f) + rng.uniform(-0.01, 0.01)
        notes.append(note(t, t + 0.1, 70 + k))
    notes.sort(key=lambda n: (n["onset"], n["pitch"]))
    out = quantize(notes, BEATS)
    assert [q["onset_tick"] for q in out] == [48, 52, 56, 60, 66]


def test_tempo_curve():
    # accelerando: intervals shrink from 0.6 to 0.4 s
    beats, t = [0.0], 0.0
    for i in range(30):
        t += 0.6 - 0.2 * i / 30
        beats.append(t)
    notes, expect = [], []
    for b in range(2, 25):
        for s, tick in ((0.0, 0), (0.5, 6)):
            on = beats[b] + s * (beats[b + 1] - beats[b])
            notes.append(note(on, on + 0.05, 60 + (b % 3)))
            expect.append((12 * b + tick, 60 + (b % 3)))
    notes.sort(key=lambda n: (n["onset"], n["pitch"]))
    out = quantize(notes, beats)
    assert sorted((q["onset_tick"], q["pitch"]) for q in out) == sorted(expect)


def test_duplicates_merged_keep_longest():
    notes = [note(1.0, 1.1), note(1.005, 1.4), note(1.0, 1.1, 64)]
    notes.sort(key=lambda n: (n["onset"], n["pitch"]))
    out = quantize(notes, BEATS)
    p60 = [q for q in out if q["pitch"] == 60]
    assert len(p60) == 1 and p60[0]["dur_tick"] == 9 or p60[0]["dur_tick"] == 8 or p60[0]["dur_tick"] > 6
    assert len(out) == 2


def test_late_fraction_goes_to_next_beat():
    out = quantize([note(0.5 * 3 - 0.01, 2.0)], BEATS)  # 0.98 beat -> next beat
    assert out[0]["onset_tick"] == 36


def test_min_duration_and_grid_rule():
    rng = random.Random(7)
    notes = []
    for _ in range(300):
        t = rng.uniform(1.0, 15.0)
        notes.append(note(t, t + rng.choice([0.001, 0.05, 0.2, 0.7, 1.9]), rng.randrange(40, 80)))
    notes.sort(key=lambda n: (n["onset"], n["pitch"]))
    out = quantize(notes, BEATS)
    assert out
    for q in out:
        assert q["dur_tick"] >= 1
        assert q["onset_tick"] % 12 in GRID_MODS
        assert (q["onset_tick"] + q["dur_tick"]) % 12 in GRID_MODS
    keys = [(q["onset_tick"], q["pitch"]) for q in out]
    assert len(keys) == len(set(keys))
    assert [(q["onset_tick"], q["pitch"]) for q in out] == sorted(keys)


def test_empty():
    assert quantize([], BEATS) == []

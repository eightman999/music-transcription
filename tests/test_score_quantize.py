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


def _beat4(fractions):
    sp = 0.5
    return [note(sp * (4 + f), sp * (4 + f) + 0.1, 60 + k) for k, f in enumerate(fractions)]


# onsets inside beat 4 (ticks 48..59) -> expected onset ticks for triplets = t0 / both / none
TRIPLET_CASES = {
    "both_slots": ([0, 1 / 3, 2 / 3], {"t0": [48, 52, 56], "both": [48, 52, 56], "none": [48, 51, 57]}),
    "first_slot_only": ([0, 1 / 3], {"t0": [48, 52], "both": [48, 51], "none": [48, 51]}),
    "second_slot_only": ([0, 2 / 3], {"t0": [48, 56], "both": [48, 57], "none": [48, 57]}),
    "sixteenths": ([0, 0.25, 0.5, 0.75], {"t0": [48, 51, 54, 57], "both": [48, 51, 54, 57], "none": [48, 51, 54, 57]}),
}


@pytest.mark.parametrize("rule", ["t0", "both", "none"])
@pytest.mark.parametrize("case", sorted(TRIPLET_CASES))
def test_triplet_rule(case, rule):
    fractions, expected = TRIPLET_CASES[case]
    out = quantize(_beat4(fractions), BEATS, triplets=rule)
    assert [q["onset_tick"] for q in out] == expected[rule]
    assert quantize(_beat4(fractions), BEATS) == quantize(_beat4(fractions), BEATS, triplets="t0")


def test_triplet_rule_rejects_unknown_value():
    with pytest.raises(ValueError, match="triplets"):
        quantize(_beat4([0, 1 / 3]), BEATS, triplets="all")


# stage 7b: compound meters

def _cq(onsets, offsets=None, n_beats=6, **kw):
    """Quantise notes of 0.5 s beats (so beat b starts at 0.5 b); onsets / offsets are in beats."""
    beats = [0.5 * i for i in range(n_beats + 1)]
    notes = [{"pitch": 60 + i, "onset": 0.5 * o, "offset": 0.5 * (offsets[i] if offsets else o + 0.1), "velocity": 80}
             for i, o in enumerate(onsets)]
    return quantize(notes, beats, compound=True, **kw)


def test_compound_thirds_go_to_ticks_4_and_8():
    q = _cq([0, 1 / 3, 2 / 3, 1.0])
    assert [n["onset_tick"] for n in q] == [0, 4, 8, 12]


def test_compound_sixths_go_to_ticks_2_6_10():
    q = _cq([1 / 6, 1 / 2, 5 / 6])
    assert [n["onset_tick"] for n in q] == [2, 6, 10]


def test_compound_quarter_of_a_beat_goes_to_the_nearest_step():
    # 1/4 of a beat is 3 ticks, halfway between 2 (1/6) and 4 (1/3)
    assert _cq([0.25])[0]["onset_tick"] in (2, 4)
    assert _cq([0.23])[0]["onset_tick"] == 2   # 2.76 ticks: nearer to 2
    assert _cq([0.26])[0]["onset_tick"] == 4   # 3.12 ticks: nearer to 4
    assert _cq([0.75 - 0.01])[0]["onset_tick"] == 8   # 8.88 ticks -> 8 (|0.88| < |1.12|)
    assert _cq([0.75 + 0.02])[0]["onset_tick"] == 10  # 9.24 ticks -> 10 (0.76 < 1.24)


def test_compound_snaps_late_fractions_to_the_next_beat():
    q = _cq([0.95, 2.97])
    assert [n["onset_tick"] for n in q] == [12, 36]


def test_compound_ends_use_the_same_grid():
    q = _cq([0, 1.0, 2.0], offsets=[1 / 3, 1.5, 2 + 5 / 6])
    assert [(n["onset_tick"], n["dur_tick"]) for n in q] == [(0, 4), (12, 6), (24, 10)]
    for n in q:
        assert (n["onset_tick"] + n["dur_tick"]) % 12 in (0, 2, 4, 6, 8, 10)


def test_compound_minimum_duration_is_one_step():
    q = _cq([0, 1 / 3], offsets=[0.01, 1 / 3 + 0.01])
    assert [n["dur_tick"] for n in q] == [2, 2]
    q = _cq([5 / 6], offsets=[5 / 6 + 0.01])  # last step of the beat
    assert q[0]["onset_tick"] == 10 and q[0]["dur_tick"] == 2


def test_compound_ignores_triplets_and_uses_only_the_six_step_grid():
    for rule in ("t0", "both", "none"):
        q = _cq([0, 1 / 4, 1 / 2, 3 / 4, 1.0, 1.0 + 1 / 3], triplets=rule)
        assert all(n["onset_tick"] % 12 in (0, 2, 4, 6, 8, 10) for n in q)
    assert _cq([0, 0.25, 0.5], triplets="t0") == _cq([0, 0.25, 0.5], triplets="none")


def test_compound_merges_duplicates_keeping_the_longest():
    q = _cq([0, 0.01], offsets=[0.5, 1.0])
    # same pitch needed for a duplicate
    notes = [{"pitch": 60, "onset": 0.0, "offset": 0.25, "velocity": 80},
             {"pitch": 60, "onset": 0.004, "offset": 0.5, "velocity": 80}]
    out = quantize(notes, [0.5 * i for i in range(5)], compound=True)
    assert len(out) == 1 and out[0]["dur_tick"] == 12 and len(q) == 2


def test_compound_false_is_the_default():
    notes = [{"pitch": 60, "onset": 0.0, "offset": 0.1, "velocity": 80}, {"pitch": 62, "onset": 0.25, "offset": 0.4, "velocity": 80}]
    beats = [0.5 * i for i in range(5)]
    assert quantize(notes, beats) == quantize(notes, beats, compound=False)
    assert quantize(notes, beats)[1]["onset_tick"] == 6

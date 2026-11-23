"""End-to-end test of make_score plus tidy and the CLI wiring."""

import copy
import random
from collections import Counter

import pytest

from mt.score import tidy as tidy_mod
from mt.score.check import check_musicxml
from mt.score.model import TICKS_PER_BEAT, tick_to_time, validate_score
from mt.score.pipeline import make_score
from mt.score.write import write_musicxml
from tests.score_helpers import make_doc

BPM = 100
SP = 60.0 / BPM
T0 = 1.0


def true_piece():
    """16 bars of 4/4: LH bass + chord, RH melody with 8ths, 16ths and a triplet beat."""
    notes = []
    mel = [72, 74, 76, 77, 79, 77, 76, 74]
    for bar in range(16):
        b0 = bar * 48
        base = 36 + (bar % 3) * 2
        notes.append((base, b0, 24, 2))
        notes.append((base + 12 + 4, b0 + 24, 24, 2))
        notes.append((base + 12 + 7, b0 + 24, 24, 2))
        for k in range(4):
            p = mel[(bar + k) % len(mel)]
            beat = b0 + 12 * k
            if k == 0:
                notes += [(p, beat, 6, 1), (p + 2, beat + 6, 6, 1)]
            elif k == 1:
                notes += [(p, beat, 3, 1), (p + 1, beat + 3, 3, 1), (p + 2, beat + 6, 3, 1), (p + 3, beat + 9, 3, 1)]
            elif k == 2:
                notes += [(p, beat, 4, 1), (p + 2, beat + 4, 4, 1), (p + 4, beat + 8, 4, 1)]
            else:
                notes += [(p, beat, 12, 1)]
    return make_doc(notes, n_beats=16 * 4 + 1)


def render(truth, jitter, seed=11):
    rng = random.Random(seed)
    notes = []
    for n in truth["notes"]:
        on = T0 + n["onset_tick"] / TICKS_PER_BEAT * SP + rng.uniform(-jitter, jitter)
        off = T0 + (n["onset_tick"] + n["dur_tick"]) / TICKS_PER_BEAT * SP * 0.92 + rng.uniform(-jitter, jitter) / 2
        off = max(off, on + 0.03)
        vel = 100 if n["pitch"] < 50 else 75
        notes.append({"pitch": n["pitch"], "onset": on, "offset": off, "velocity": vel})
    return notes


def test_end_to_end_true_beats_and_midi_beats(tmp_path):
    truth = true_piece()
    notes = render(truth, 0.012)
    # one lead-in beat before the first note so that jitter before beat 0 cannot shift the ticks
    true_beats = [T0 - SP + i * SP for i in range(16 * 4 + 2)]
    downs = true_beats[1::4]
    doc = make_score(notes, {"beats": true_beats, "downbeats": downs, "name": "true"})
    validate_score(doc)
    got = Counter((n["pitch"], n["onset_tick"], n["staff"]) for n in doc["notes"])
    want = Counter((n["pitch"], n["onset_tick"] + 12, n["staff"]) for n in truth["notes"])
    print("missing", sum((want - got).values()), "extra", sum((got - want).values()))
    assert got == want
    assert doc["time_signature"] == [4, 4] and doc["first_downbeat"] == 1
    p = tmp_path / "a.musicxml"
    write_musicxml(doc, str(p))
    assert check_musicxml(str(p), doc) == []

    doc2 = make_score(notes)  # midi_beats
    validate_score(doc2)
    order = sorted(notes, key=lambda n: (n["onset"], n["pitch"]))
    by_src = {n["src"]: n for n in doc2["notes"]}
    assert len(by_src) >= 0.9 * len(notes)
    # true position (ticks) of each performed note: the closest truth note of the same pitch
    hits = 0
    for src, q in by_src.items():
        t_true = (order[src]["onset"] - T0) / SP * TICKS_PER_BEAT
        cand = min((n for n in truth["notes"] if n["pitch"] == order[src]["pitch"]),
                   key=lambda n: abs(n["onset_tick"] - t_true))
        hits += q["onset_tick"] % 12 == cand["onset_tick"] % 12
    frac = hits / len(by_src)
    print(f"midi_beats onset_tick%12 correct: {frac:.3f} ({len(by_src)} notes); "
          f"time signature {doc2['time_signature']}, first_downbeat {doc2['first_downbeat']}")
    assert frac >= 0.9
    p2 = tmp_path / "b.musicxml"
    write_musicxml(doc2, str(p2))
    assert check_musicxml(str(p2), doc2) == []


def test_source_method_recorded():
    truth = true_piece()
    notes = render(truth, 0.0)
    beats = [T0 + i * SP for i in range(16 * 4 + 1)]
    doc = make_score(notes, {"beats": beats, "downbeats": beats[::4]}, hands="fixed", source="x")
    assert doc["source"] == {"notes": "x", "method": "beats=given;hands=fixed;meter=anchored"}


def test_cover_shifts_downbeat():
    # beats start after the first notes: the grid is extended backwards and first_downbeat shifted
    notes = [{"pitch": 60, "onset": 0.2 + 0.5 * i, "offset": 0.4 + 0.5 * i, "velocity": 80} for i in range(10)]
    beats = [0.7 + 0.5 * i for i in range(8)]
    doc = make_score(notes, {"beats": beats, "downbeats": beats[0::4]})
    assert doc["beats"][0] <= 0.2
    n_pre = round((0.7 - doc["beats"][0]) / 0.5)
    assert n_pre >= 1
    assert doc["first_downbeat"] == n_pre % 4


def test_tidy_closes_small_gaps_only():
    doc = make_doc([(60, 0, 9, 1), (62, 12, 12, 1), (64, 36, 6, 1), (50, 0, 6, 2), (52, 12, 12, 2)], n_beats=8)
    before = copy.deepcopy(doc)
    out = tidy_mod.tidy(doc)
    assert doc == before
    d = {(n["pitch"], n["onset_tick"]): n["dur_tick"] for n in out["notes"]}
    assert d[(60, 0)] == 12   # gap 3 closed
    assert d[(62, 12)] == 12  # next onset is 24 ticks away? no onset at 36: gap 12, unchanged
    assert d[(50, 0)] == 6    # gap 6, unchanged
    assert d[(64, 36)] == 6
    for n_old, n_new in zip(before["notes"], out["notes"]):
        assert n_new["onset_tick"] == n_old["onset_tick"] and n_new["dur_tick"] >= n_old["dur_tick"]
    validate_score(out)


@pytest.mark.parametrize("seed", range(30))
def test_make_score_never_mixes_beats(seed):
    """Random performances (arbitrary times, both hands): quantiser + tidy keep one grid per beat,
    so validate_score (which includes the no-mixed-beat rule) accepts the result."""
    rng = random.Random(seed)
    notes = []
    for _ in range(120):
        on = rng.uniform(0.0, 20.0)
        notes.append({"pitch": rng.randrange(30, 90), "onset": on, "offset": on + rng.uniform(0.03, 1.5),
                      "velocity": 80})
    for hands in ("tracking", "fixed"):
        doc = make_score(notes, {"beats": [0.5 * i for i in range(48)], "downbeats": []}, hands=hands)
        validate_score(doc)


def test_anchored_meter_option():
    notes = [{"pitch": 60, "onset": 0.5 * i, "offset": 0.5 * i + 0.25, "velocity": 80} for i in range(24)]
    beats = [0.5 * i for i in range(25)]
    doc = make_score(notes, {"beats": beats, "downbeats": beats[::4]}, meter="anchored")
    assert doc["source"]["method"].endswith("meter=anchored")
    assert doc["time_signature"] == [4, 4] and doc["first_downbeat"] == 0


@pytest.mark.parametrize("beat_fix", [None, "dedupe", "unify"])
def test_beat_fix_end_to_end(tmp_path, beat_fix):
    truth = true_piece()
    notes = render(truth, 0.012)
    true_beats = [T0 - SP + i * SP for i in range(16 * 4 + 2)]
    info = {"beats": true_beats, "downbeats": true_beats[1::4], "name": "true"}
    doc = make_score(notes, info, beat_fix=beat_fix)
    validate_score(doc)
    assert doc["source"]["method"].endswith("meter=anchored" + (f";beat_fix={beat_fix}" if beat_fix else ""))
    assert doc["time_signature"] == [4, 4] and doc["first_downbeat"] == 1
    p = tmp_path / "a.musicxml"
    write_musicxml(doc, str(p))
    assert check_musicxml(str(p), doc) == []


def test_beat_fix_rejects_unknown_value():
    with pytest.raises(ValueError):
        make_score([{"pitch": 60, "onset": 0.0, "offset": 0.4, "velocity": 80}],
                   {"beats": [0.0, 0.5], "downbeats": []}, beat_fix="bogus")

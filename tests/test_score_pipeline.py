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
    doc = make_score(notes, {"beats": beats, "downbeats": beats[::4]}, hands="fixed", source="x", compound=False)
    assert doc["source"]["notes"] == "x" and doc["source"]["method"] == "beats=given;hands=fixed;meter=global"
    assert make_score(notes, {"beats": beats, "downbeats": beats[::4]}, hands="fixed")["source"]["method"] == "beats=given;hands=fixed;meter=global;compound=auto@0.6:not_fired"
    assert set(doc["source"]) == {"notes", "method", "ternary_share"}  # stage 7c: S3 is stored in every mode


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
    doc = make_score(notes, {"beats": beats, "downbeats": beats[::4]}, meter="anchored", compound=False)
    assert doc["source"]["method"].endswith("meter=anchored")
    assert doc["time_signature"] == [4, 4] and doc["first_downbeat"] == 0


@pytest.mark.parametrize("beat_fix", [None, "dedupe", "unify"])
def test_beat_fix_end_to_end(tmp_path, beat_fix):
    truth = true_piece()
    notes = render(truth, 0.012)
    true_beats = [T0 - SP + i * SP for i in range(16 * 4 + 2)]
    info = {"beats": true_beats, "downbeats": true_beats[1::4], "name": "true"}
    doc = make_score(notes, info, beat_fix=beat_fix, compound=False)
    validate_score(doc)
    assert doc["source"]["method"].endswith("meter=global" + (f";beat_fix={beat_fix}" if beat_fix else ""))
    assert doc["time_signature"] == [4, 4] and doc["first_downbeat"] == 1
    p = tmp_path / "a.musicxml"
    write_musicxml(doc, str(p))
    assert check_musicxml(str(p), doc) == []


def test_beat_fix_rejects_unknown_value():
    with pytest.raises(ValueError):
        make_score([{"pitch": 60, "onset": 0.0, "offset": 0.4, "velocity": 80}],
                   {"beats": [0.0, 0.5], "downbeats": []}, beat_fix="bogus")


# ---- stage 6b candidates ----

import itertools


def test_defaults_are_the_stage_6c_choice():
    truth = true_piece()
    notes = render(truth, 0.012)
    beats = [T0 - SP + i * SP for i in range(16 * 4 + 2)]
    info = {"beats": beats, "downbeats": beats[1::4], "name": "true"}
    a = make_score(notes, info)
    assert a == make_score(notes, info, triplets="both", voices="single", max_gap=12)
    assert a["source"]["method"] == "beats=true;hands=tracking;meter=global;compound=auto@0.6:not_fired"  # stage 7c default
    assert {**a, "source": {**a["source"], "method": a["source"]["method"].split(";compound")[0]}} == make_score(notes, info, compound=False)
    # the stage 5 default is spelled out
    b = make_score(notes, info, triplets="t0", voices="single", max_gap=3, compound=False)
    assert b["source"]["method"] == "beats=true;hands=tracking;meter=global;triplets=t0;max_gap=3"


def test_stage5_defaults_do_not_change_the_document():
    truth = true_piece()
    notes = render(truth, 0.012)
    beats = [T0 - SP + i * SP for i in range(16 * 4 + 2)]
    info = {"beats": beats, "downbeats": beats[1::4], "name": "true"}
    a = make_score(notes, info, triplets="t0", max_gap=3, compound=False)
    assert a["source"]["method"] == "beats=true;hands=tracking;meter=global;triplets=t0;max_gap=3"
    assert all("voice" not in n for n in a["notes"])


def test_method_suffixes():
    truth = true_piece()
    notes = render(truth, 0.0)
    beats = [T0 + i * SP for i in range(16 * 4 + 1)]
    info = {"beats": beats, "downbeats": beats[::4]}
    doc = make_score(notes, info, triplets="both", voices="sustain3", max_gap=6, compound=False)
    assert doc["source"]["method"] == "beats=given;hands=tracking;meter=global;voices=sustain3;max_gap=6"
    assert make_score(notes, info, max_gap=3, compound=False)["source"]["method"].endswith(";max_gap=3")
    assert make_score(notes, info, triplets="none", compound=False)["source"]["method"].endswith(";triplets=none")


@pytest.mark.parametrize("kw", [{"triplets": "x"}, {"voices": "sustain9"}, {"max_gap": -1}])
def test_make_score_rejects_bad_options(kw):
    with pytest.raises(ValueError):
        make_score([{"pitch": 60, "onset": 0.0, "offset": 0.4, "velocity": 80}], {"beats": [0.0, 0.5], "downbeats": []}, **kw)


@pytest.mark.parametrize("triplets,voices,max_gap",
                         list(itertools.product(["t0", "both", "none"], ["single", "sustain3", "sustain6"], [3, 6, 12])))
def test_every_option_combination_validates_and_checks(tmp_path, triplets, voices, max_gap):
    truth = true_piece()
    notes = render(truth, 0.012)
    true_beats = [T0 - SP + i * SP for i in range(16 * 4 + 2)]
    doc = make_score(notes, {"beats": true_beats, "downbeats": true_beats[1::4], "name": "true"},
                     triplets=triplets, voices=voices, max_gap=max_gap)
    validate_score(doc)
    p = tmp_path / "o.musicxml"
    write_musicxml(doc, p)
    assert check_musicxml(p, doc) == []
    if voices == "single":
        assert all("voice" not in n for n in doc["notes"])
    else:
        assert {n["voice"] for n in doc["notes"]} <= {1, 2}


def test_voices_are_used_on_a_held_bass_piece(tmp_path):
    notes = []
    for bar in range(8):
        o = bar * 48
        notes.append((40, o, 48, 2))  # whole-note bass under quarter-note chords and a quarter-note melody
        for k in range(4):
            notes += [(52 + k, o + 12 * k, 12, 2), (56 + k, o + 12 * k, 12, 2), (72 + k, o + 12 * k, 12, 1)]
    truth = make_doc(notes, n_beats=8 * 4 + 1)
    raw = render(truth, 0.0)
    beats = [T0 - SP + i * SP for i in range(8 * 4 + 2)]
    info = {"beats": beats, "downbeats": beats[1::4], "name": "true"}
    doc = make_score(raw, info, voices="sustain3")
    bass = [n for n in doc["notes"] if n["pitch"] == 40]
    assert len(bass) == 8 and {n["voice"] for n in bass} == {2}
    assert {n["voice"] for n in doc["notes"] if n["pitch"] != 40} == {1}
    p = tmp_path / "o.musicxml"
    write_musicxml(doc, p)
    assert check_musicxml(p, doc) == []


@pytest.mark.parametrize("triplets,voices,max_gap", [("both", "sustain3", 6), ("none", "sustain6", 12)])
def test_musescore_loads_option_combinations(tmp_path, triplets, voices, max_gap):
    import shutil

    if shutil.which("mscore") is None:
        pytest.skip("mscore not installed")
    truth = true_piece()
    notes = render(truth, 0.012)
    true_beats = [T0 - SP + i * SP for i in range(16 * 4 + 2)]
    doc = make_score(notes, {"beats": true_beats, "downbeats": true_beats[1::4], "name": "true"},
                     triplets=triplets, voices=voices, max_gap=max_gap)
    p = tmp_path / "o.musicxml"
    write_musicxml(doc, p)
    assert check_musicxml(p, doc, musescore=True) == []


# ---- stage 8a: the tracked beat is an eighth of a compound meter (pulse_group=3) ----

def six_eight_piece(n_eighths=48, shift=0, pulse=0.3, t0=1.0, with_downbeats=True):
    """Eighth-level beats of a synthetic 6/8 piece: a chord on every third eighth, a bass note on every sixth.
    The beat grid starts `shift` eighths before the first chord; tracker downbeats on every chord."""
    notes, beats = [], [t0 + pulse * (i - shift) for i in range(n_eighths + shift)]
    for g in range(n_eighths // 3):
        t = t0 + pulse * 3 * g
        for p in (60, 64, 67):
            notes.append({"pitch": p, "onset": t, "offset": t + 0.5, "velocity": 70})
        if g % 2 == 0:
            notes.append({"pitch": 40, "onset": t, "offset": t + 1.2, "velocity": 70})
    downs = [t0 + pulse * 3 * g for g in range(n_eighths // 3)] if with_downbeats else []
    return notes, {"beats": beats, "downbeats": downs, "name": "synth"}


def test_pulse_group_writes_six_eight_from_eighth_beats():
    import shutil

    from mt.score.check import check_musicxml
    from mt.score.write import write_musicxml

    for shift in (0, 1, 2):
        notes, bi = six_eight_piece(shift=shift)
        doc = make_score(notes, bi, pulse_group=3, hands="fixed")
        validate_score(doc)
        assert doc["time_signature"] == [6, 8]
        assert doc["source"]["method"].endswith(";pulse_group=3x2") and "compound=" not in doc["source"]["method"]
        assert doc["source"]["pulse_group"]["phase"] == shift % 3
        assert doc["source"]["pulse_group"]["bar_phase"] == 0 and doc["first_downbeat"] == 0
        assert len(doc["source"]["pulse_group"]["salience"]) == 3
        assert doc["notes"][0]["onset_tick"] == 0
        ticks = sorted({n["onset_tick"] for n in doc["notes"]})
        assert set(t % 12 for t in ticks) == {0}  # chords sit on the dotted-quarter beats
        doc2 = make_score(notes, bi, pulse_group=3, hands="fixed")
        assert doc == doc2
        import tempfile, os

        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "x.musicxml")
            write_musicxml(doc, p)
            assert check_musicxml(p, doc, musescore=shutil.which("mscore") is not None) == []


def test_pulse_group_eighths_fall_on_ticks_0_4_8():
    notes, bi = six_eight_piece()
    notes += [{"pitch": 72, "onset": 1.0 + 0.3 * i, "offset": 1.0 + 0.3 * i + 0.2, "velocity": 60} for i in range(1, 24) if i % 3]
    doc = make_score(notes, bi, pulse_group=3, hands="fixed")
    assert {n["onset_tick"] % 12 for n in doc["notes"]} == {0, 4, 8}


def test_pulse_group_phase_without_downbeats_from_salience():
    for shift in (0, 1, 2):
        notes, bi = six_eight_piece(shift=shift, with_downbeats=False)
        doc = make_score(notes, bi, pulse_group=3, hands="fixed")
        assert doc["source"]["pulse_group"]["phase"] == shift % 3
        assert doc["notes"][0]["onset_tick"] == 0 and doc["first_downbeat"] == 0


@pytest.mark.parametrize("bar,ts", [(2, [6, 8]), (3, [9, 8]), (4, [12, 8])])
def test_pulse_group_compound_bar(bar, ts):
    notes, bi = six_eight_piece()
    doc = make_score(notes, bi, pulse_group=3, compound_bar=bar, hands="fixed")
    assert doc["time_signature"] == ts and doc["source"]["method"].endswith(f";pulse_group=3x{bar}")
    assert 0 <= doc["first_downbeat"] < bar


def test_pulse_group_1_leaves_outputs_identical():
    notes, bi = six_eight_piece()
    base = make_score(notes, bi, hands="fixed")
    assert make_score(notes, bi, hands="fixed", pulse_group=1, compound_bar=2) == base
    assert make_score(notes, bi, hands="fixed", pulse_group=1, compound_bar=4) == base
    assert "pulse_group" not in base["source"] and "regrid" not in base["source"]


def test_pulse_group_rejects_bad_values():
    notes, bi = six_eight_piece()
    for kw in ({"pulse_group": 2}, {"compound_bar": 5}, {"pulse_group": 3, "ternary": "subdivide"}, {"beat_fix": "nope"}):
        with pytest.raises(ValueError):
            make_score(notes, bi, **kw)


def test_make_score_regrid_stores_info():
    t = [0.32 * i for i in range(300)]
    notes = [{"pitch": 60 + i % 5, "onset": x, "offset": x + 0.2, "velocity": 64} for i, x in enumerate(t)]
    doc = make_score(notes, {"beats": t[:100] + t[100:200:2] + t[200:], "downbeats": []}, beat_fix="regrid", hands="fixed")
    assert doc["source"]["method"].count(";beat_fix=regrid") == 1
    assert len(doc["source"]["regrid"]["gaps"]) == 1
    import json

    json.dumps(doc["source"]["regrid"])

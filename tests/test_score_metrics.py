import pytest

from mt.score.metrics import beat_f1, evaluate_view, view_from_score
from tests.score_helpers import make_doc

# 4/4 reference, 20 beats at 0.5 s, bars at beats 0,4,8,..; notes on beats and eighths
REF_BEATS = [0.5 * i for i in range(20)]
REF = {"beats": REF_BEATS, "downbeats": REF_BEATS[::4], "time_signature": [4, 4], "beats_per_bar": 4, "key_fifths": 0}


def _inputs(n_bars=3):
    ins = []
    # one note per beat (tick 0) and one on the upbeat (tick 6); right hand
    for b in range(n_bars * 4):
        ins.append({"hand": 1, "score_beat": float(b), "onset": 0.5 * b, "pitch": 60})
        ins.append({"hand": 2, "score_beat": b + 0.5, "onset": 0.5 * b + 0.25, "pitch": 48})
    ins.sort(key=lambda d: (d["onset"], d["pitch"]))
    return ins


def _doc_from(inputs, beat_scale=1.0, shift_beats=0, swap=False, drop=()):
    tuples = []
    for s, n in enumerate(inputs):
        if s in drop:
            continue
        tick = round(n["score_beat"] * 12 * beat_scale) + shift_beats * 12
        staff = n["hand"] if not swap else 3 - n["hand"]
        tuples.append((n["pitch"], tick, 6, staff, s))
    notes = sorted(tuples, key=lambda t: (t[1], t[0]))
    doc = make_doc([(p, o, d, st) for p, o, d, st, _ in notes], n_beats=40)
    for dn, t in zip(doc["notes"], notes):
        dn["src"] = t[4]
    return doc


def test_perfect():
    ins = _inputs()
    doc = _doc_from(ins)
    r = evaluate_view(view_from_score(doc), REF, ins)
    assert r["beat_f1"] == 1.0 and r["downbeat_f1"] == 1.0
    assert r["ts_exact"] and r["key_exact"] and r["key_diff"] == 0
    assert r["hand_acc"] == 1.0 and r["hand_coverage"] == 1.0
    assert r["subbeat_acc"] == 1.0 and r["barpos_acc"] == 1.0 and r["pos_n"] == len(ins)


def test_double_tempo_beats_and_subbeat():
    ins = _inputs()
    view = view_from_score(_doc_from(ins))
    view["beats"] = [0.25 * i for i in range(40)]  # twice the tempo
    r = evaluate_view(view, REF, ins)
    assert r["beat_f1"] < 0.8  # precision 0.5
    doc2 = _doc_from(ins, beat_scale=2.0)  # positions in a 2x finer beat
    r2 = evaluate_view(view_from_score(doc2), REF, ins)
    assert r2["subbeat_acc"] < 1.0


def test_one_beat_shift_keeps_subbeat_loses_barpos():
    ins = _inputs()
    r = evaluate_view(view_from_score(_doc_from(ins, shift_beats=1)), REF, ins)
    assert r["subbeat_acc"] == 1.0
    assert r["barpos_acc"] == 0.0


def test_swapped_hands():
    ins = _inputs()
    r = evaluate_view(view_from_score(_doc_from(ins, swap=True)), REF, ins)
    assert r["hand_acc"] == 0.0


def test_offgrid_excluded_and_counted():
    ins = _inputs()
    ins.append({"hand": 1, "score_beat": 2.2, "onset": 1.1, "pitch": 70})  # 12*0.2 = 2.4 ticks: off grid
    ins.sort(key=lambda d: (d["onset"], d["pitch"]))
    doc = _doc_from(ins)
    r = evaluate_view(view_from_score(doc), REF, ins)
    assert r["offgrid_n"] == 1 and r["pos_n"] == len(ins) - 1


def test_dropped_notes_wrong():
    ins = _inputs()
    r = evaluate_view(view_from_score(_doc_from(ins, drop={0, 1, 2, 3})), REF, ins)
    assert r["pos_n"] == len(ins)
    assert r["subbeat_acc"] == pytest.approx((len(ins) - 4) / len(ins))
    assert r["hand_coverage"] == pytest.approx((len(ins) - 4) / len(ins))


def test_beat_f1_restricts_estimate():
    ref = [1.0, 1.5, 2.0, 2.5]
    est = [0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5]  # extra beats outside the reference range are ignored
    assert beat_f1(ref, est) == 1.0


def test_align_view_recovers_src_and_axis():
    from mt.score.metrics import align_view

    # input played at 0.4 s per quarter starting at 1.0 s; the "MuseScore view" counts quarters from 0
    inputs = [{"hand": None, "score_beat": None, "onset": 1.0 + 0.4 * i, "pitch": 60 + i % 3} for i in range(12)]
    view = {
        "time_signature": [4, 4], "key_fifths": 0, "beats": [0.5 * i for i in range(14)],
        "downbeats": [0.0, 2.0], "downbeats_q": [0.0, 4.0], "first_downbeat": 0,
        "notes": [{"pitch": 60 + i % 3, "staff": 1, "onset_beats": float(i)} for i in range(12)][::-1],
    }
    a = align_view(view, inputs)
    assert sorted(n["src"] for n in a["notes"]) == list(range(12))
    assert all(inputs[n["src"]]["pitch"] == n["pitch"] and inputs[n["src"]]["onset"] == pytest.approx(1.0 + 0.4 * n["onset_beats"]) for n in a["notes"])
    assert a["beats"][0] == pytest.approx(1.0) and a["beats"][3] == pytest.approx(2.2)
    assert a["downbeats"][1] == pytest.approx(2.6)

"""Stage 7c: ternary share S3, compound="auto", subdivide3, ternary="subdivide", relaxed bar position."""

import random

import pytest

from mt.score.beats import subdivide3
from mt.score.check import check_musicxml
from mt.score.meter import ternary_share
from mt.score.metrics import barpos_equiv, evaluate_view
from mt.score.model import validate_score
from mt.score.pipeline import make_score
from mt.score.write import write_musicxml

BEATS = [0.5 * i for i in range(41)]


def onsets_at(fracs, n_beats=30):
    return [0.5 * (b + f) for b in range(n_beats) for f in fracs]


def test_ternary_share_of_a_6_8_like_and_a_2_4_like_pattern():
    assert ternary_share(onsets_at([0, 1 / 3, 2 / 3]), BEATS) == 1.0
    assert ternary_share(onsets_at([0, 1 / 4, 1 / 2, 3 / 4]), BEATS) == 0.0
    s = ternary_share(onsets_at([1 / 3, 2 / 3]) + onsets_at([1 / 4, 3 / 4])[:20], BEATS)
    assert abs(s - 60 / 80) < 1e-12


def test_ternary_share_needs_twenty_onsets_of_the_four_bins():
    assert ternary_share(onsets_at([1 / 3, 2 / 3], n_beats=9), BEATS) == 0.0     # 18 onsets
    assert ternary_share(onsets_at([1 / 3, 2 / 3], n_beats=10), BEATS) == 1.0    # 20 onsets
    assert ternary_share([], BEATS) == 0.0
    assert ternary_share([0.0, 0.1], [0.0]) == 0.0


def test_ternary_share_uses_distinct_onsets_rounded_to_a_millisecond():
    on = onsets_at([1 / 3, 2 / 3], n_beats=10)
    assert ternary_share(on + [x + 0.0001 for x in on], BEATS) == 1.0
    assert ternary_share(on + on, BEATS) == 1.0


def piece(fracs, n_beats=24):
    notes = []
    for b in range(n_beats):
        for i, f in enumerate(fracs):
            t = 0.5 * (b + f)
            notes.append({"pitch": 60 + (b + i) % 7, "onset": t, "offset": t + 0.5 * (1 / (len(fracs))) * 0.9, "velocity": 80})
    beats = [0.5 * i for i in range(n_beats + 1)]
    return notes, {"beats": beats, "downbeats": beats[::2], "name": "t"}


def test_auto_fires_on_a_ternary_piece_and_not_on_a_binary_one(tmp_path):
    notes, info = piece([0, 1 / 3, 2 / 3])
    doc = make_score(notes, info, compound="auto")
    validate_score(doc)
    assert doc["time_signature"] == [6, 8] and doc["source"]["ternary_share"] == 1.0
    assert doc["source"]["method"].endswith(";compound=auto@0.6:fired")
    p = tmp_path / "a.musicxml"
    write_musicxml(doc, p)
    assert check_musicxml(p, doc) == []
    notes, info = piece([0, 1 / 4, 1 / 2, 3 / 4])
    doc2 = make_score(notes, info, compound="auto")
    off = make_score(notes, info, compound=False)
    assert doc2["time_signature"] == [2, 4] and doc2["source"]["method"].endswith(";compound=auto@0.6:not_fired")
    assert doc2["notes"] == off["notes"] and doc2["beats"] == off["beats"]
    assert off["source"]["ternary_share"] == 0.0 and ";compound" not in off["source"]["method"]


def test_auto_threshold_is_inclusive_and_configurable():
    notes, info = piece([0, 1 / 3, 2 / 3])
    assert make_score(notes, info, compound="auto", compound_threshold=1.0)["time_signature"][1] == 8
    notes2, info2 = piece([0, 1 / 3, 2 / 3, 1 / 4][:3])
    mixed = notes2 + [{"pitch": 70, "onset": 0.5 * (b + 0.25), "offset": 0.5 * (b + 0.3), "velocity": 80} for b in range(24)]
    s3 = make_score(mixed, info2)["source"]["ternary_share"]
    assert 0.6 < s3 < 0.8
    assert make_score(mixed, info2, compound="auto", compound_threshold=s3)["time_signature"][1] == 8
    assert make_score(mixed, info2, compound="auto", compound_threshold=s3 + 0.01)["time_signature"][1] == 4


def test_compound_true_and_false_keep_their_7b_behaviour():
    notes, info = piece([0, 1 / 3, 2 / 3])
    on = make_score(notes, info, compound=True)
    assert on["time_signature"] == [6, 8] and on["source"]["method"].endswith(";compound")
    assert make_score(notes, info, compound=False)["time_signature"] == [2, 4]
    for bad in ("on", 2, None):
        with pytest.raises(ValueError):
            make_score(notes, info, compound=bad)
    with pytest.raises(ValueError):
        make_score(notes, info, ternary="x")


def test_subdivide3():
    b, d = subdivide3([0.0, 3.0, 6.0], [0.0, 6.0])
    assert b == [0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0] and d == [0.0, 3.0, 6.0]
    assert subdivide3([0.0, 1.0], [])[0] == [0.0, 1 / 3, 2 / 3, 1.0]


def test_ternary_subdivide_keeps_a_simple_meter_with_three_beats_per_bar(tmp_path):
    notes, info = piece([0, 1 / 3, 2 / 3])
    doc = make_score(notes, info, compound="auto", ternary="subdivide")
    validate_score(doc)
    assert doc["time_signature"] == [3, 4] and len(doc["beats"]) >= 3 * 24
    assert doc["source"]["method"].endswith(";compound=auto@0.6:fired;ternary=subdivide")
    p = tmp_path / "s.musicxml"
    write_musicxml(doc, p)
    assert check_musicxml(p, doc) == []
    notes, info = piece([0, 1 / 4, 1 / 2, 3 / 4])
    assert make_score(notes, info, compound="auto", ternary="subdivide")["notes"] == make_score(notes, info)["notes"]


# ---- relaxed bar position ----

def ref_of(ts, bpb, n_beats=24):
    beats = [0.5 * i for i in range(n_beats)]
    return {"beats": beats, "downbeats": beats[::bpb], "time_signature": ts, "beats_per_bar": bpb, "key_fifths": 0}


def inputs_of(positions):
    ins = [{"hand": 1, "score_beat": sb, "onset": 0.5 * sb, "pitch": 60 + i % 12} for i, sb in enumerate(positions)]
    return ins


def view_of(ts, notes, fd=0):
    """notes = [(src, onset_beats)]"""
    return {"time_signature": ts, "key_fifths": 0, "beats": [0.5 * i for i in range(80)], "downbeats": [], "first_downbeat": fd,
            "notes": [{"pitch": 60, "staff": 1, "onset_beats": ob, "src": s} for s, ob in notes]}


def test_equiv_3_4_reference_against_a_6_8_estimate_whose_beats_are_the_reference_bars():
    pos = [3 * bar + k / 2 for bar in range(6) for k in range(6)]  # every eighth of 3/4 bars (score_beat counts quarters)
    ins = inputs_of(pos)
    ref = ref_of([3, 4], 3)
    # estimate beat index = reference bar, tick = position in the bar / 3 * 12
    notes = [(i, bar + (k / 2 / 3)) for i, (bar, k) in enumerate((b, k) for b in range(6) for k in range(6))]
    r = evaluate_view(view_of([6, 8], notes), ref, ins)
    assert r["barpos_equiv"] == 1.0 and r["barpos_equiv_scale"] == 0.5 and r["barpos_equiv_ratio"] == 2.0
    assert r["barpos_acc"] < 0.5


def test_equiv_6_8_reference_against_a_3_4_estimate_whose_beats_are_the_reference_eighths():
    pos = [beat + j / 3 for beat in range(12) for j in range(3)]
    ins = inputs_of(pos)
    ref = ref_of([6, 8], 2)
    notes = [(i, 3 * beat + j) for i, (beat, j) in enumerate((b, j) for b in range(12) for j in range(3))]
    r = evaluate_view(view_of([3, 4], notes), ref, ins)
    assert r["barpos_equiv"] == 1.0 and r["barpos_equiv_scale"] == 2.0 and r["barpos_equiv_ratio"] == 0.5
    assert r["barpos_acc"] < 1.0


def test_equiv_12_8_reference_against_a_6_8_estimate_with_half_bars():
    pos = [beat + j / 3 for beat in range(16) for j in range(3)]
    ins = inputs_of(pos)
    ref = ref_of([12, 8], 4)
    notes = [(i, beat + j / 3) for i, (beat, j) in enumerate((b, j) for b in range(16) for j in range(3))]
    r = evaluate_view(view_of([6, 8], notes), ref, ins)
    assert r["barpos_equiv"] == 1.0 and r["barpos_equiv_scale"] == 1.0 and r["barpos_equiv_ratio"] == 0.5
    assert r["barpos_acc"] < 1.0  # notes in the second half of a 12/8 bar are at bar position >= 24 ticks


def test_equiv_stays_low_for_an_unrelated_estimate():
    rng = random.Random(3)
    pos = [3 * bar + k / 2 for bar in range(6) for k in range(6)]
    ins = inputs_of(pos)
    ref = ref_of([3, 4], 3)
    notes = [(i, rng.choice([0, 0.25, 0.5, 0.75]) + rng.randrange(0, 20)) for i in range(len(pos))]
    r = evaluate_view(view_of([4, 4], notes), ref, ins)
    assert r["barpos_equiv"] < 0.5 and r["barpos_equiv"] >= r["barpos_acc"]
    dropped = evaluate_view(view_of([3, 4], []), ref, ins)
    assert dropped["barpos_equiv"] == 0.0


@pytest.mark.parametrize("seed", range(40))
def test_equiv_is_never_below_the_strict_accuracy(seed):
    rng = random.Random(seed)
    rts = rng.choice([([2, 4], 2), ([3, 4], 3), ([4, 4], 4), ([6, 8], 2), ([9, 8], 3), ([12, 8], 4), ([3, 8], 3)])
    ets = rng.choice([[2, 4], [3, 4], [4, 4], [6, 8], [9, 8], [12, 8]])
    grid = [0, 4, 6, 8] if rts[0][1] == 8 and rts[0][0] > 3 else [0, 3, 6, 9]
    pos = sorted({b + g / 12 for b in range(30) for g in grid if rng.random() < 0.5})
    ins = inputs_of(pos)
    ref = ref_of(rts[0], rts[1], n_beats=40)
    est_grid = [0, 2, 4, 6, 8, 10] if ets[1] == 8 else [0, 3, 4, 6, 8, 9]
    notes = [(i, rng.randrange(0, 30) + rng.choice(est_grid) / 12) for i in range(len(pos)) if rng.random() < 0.9]
    r = evaluate_view(view_of(ets, notes, fd=rng.randrange(0, 2)), ref, ins)
    assert r["barpos_equiv"] >= r["barpos_acc"] - 1e-12


def test_equiv_equals_strict_for_a_perfect_simple_piece():
    from tests.test_score_metrics import REF, _doc_from, _inputs
    from mt.score.metrics import view_from_score

    ins = _inputs()
    r = evaluate_view(view_from_score(_doc_from(ins)), REF, ins)
    assert r["barpos_acc"] == 1.0 == r["barpos_equiv"] and r["barpos_equiv_ratio"] == 1.0

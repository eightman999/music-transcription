import copy
import json

import pytest

from mt.score.model import (
    bar_start_tick, load_score, save_score, tick_to_time, ticks_per_bar, validate_score,
)
from mt.score.voices import to_events
from tests.score_helpers import make_doc, scale_doc


def good():
    return make_doc([(60, 0, 12, 1), (64, 12, 6, 1), (40, 12, 12, 2)], first_downbeat=1)


def bad(mutate, match):
    doc = good()
    mutate(doc)
    with pytest.raises(ValueError, match=match):
        validate_score(doc)


def test_valid_passes():
    validate_score(good())
    validate_score(scale_doc())


def test_missing_key():
    doc = good()
    del doc["beats"]
    with pytest.raises(ValueError, match="missing required keys"):
        validate_score(doc)


def test_time_signature_numerator():
    bad(lambda d: d.update(time_signature=[6, 4]), "unsupported time_signature")


def test_time_signature_denominator():
    bad(lambda d: d.update(time_signature=[4, 8]), "unsupported time_signature")


def test_key_fifths_range():
    bad(lambda d: d.update(key_fifths=8), "key_fifths must be in -7..7")


def test_beats_strictly_increasing():
    bad(lambda d: d.update(beats=[0.0, 0.5, 0.5, 1.0, 1.5]), "strictly increasing")


def test_beats_empty():
    bad(lambda d: d.update(beats=[]), "beats must be a non-empty list")


def test_first_downbeat_range():
    bad(lambda d: d.update(first_downbeat=4), "first_downbeat")
    bad(lambda d: d.update(first_downbeat=-1), "first_downbeat")


def test_onset_off_grid():
    def m(d):
        d["notes"][0]["onset_tick"] = 1
    bad(m, "onset_tick=1 is off the grid")


def test_end_off_grid():
    def m(d):
        d["notes"][0]["dur_tick"] = 5
    bad(m, "end tick 5")


def test_dur_tick_positive():
    def m(d):
        d["notes"][0]["dur_tick"] = 0
    bad(m, "dur_tick must be >= 1")


def test_staff_values():
    def m(d):
        d["notes"][0]["staff"] = 3
    bad(m, "staff must be 1 or 2")


def test_notes_sorted():
    def m(d):
        d["notes"][0], d["notes"][1] = d["notes"][1], d["notes"][0]
    bad(m, "sorted by")


def test_src_unique():
    def m(d):
        d["notes"][1]["src"] = d["notes"][0]["src"]
    bad(m, "duplicate src")


def test_note_after_last_beat():
    def m(d):
        d["beats"] = d["beats"][:1]
        d["notes"] = d["notes"][:1]
        d["notes"][0]["onset_tick"] = 12
    bad(m, "after the last beat")


def test_negative_onset():
    def m(d):
        d["notes"][0]["onset_tick"] = -12
    bad(m, "onset_tick must be >= 0")


def test_non_integer_field():
    def m(d):
        d["notes"][0]["pitch"] = 60.5
    bad(m, "must be integers")


def test_all_violations_reported():
    doc = good()
    doc["key_fifths"] = 9
    doc["notes"][0]["staff"] = 0
    with pytest.raises(ValueError) as e:
        validate_score(doc)
    assert "key_fifths" in str(e.value) and "staff" in str(e.value)


def test_helpers():
    doc = good()
    assert ticks_per_bar(doc) == 48
    assert bar_start_tick(doc) == 12
    doc["time_signature"] = [3, 4]
    assert ticks_per_bar(doc) == 36


def test_tick_to_time():
    doc = {"beats": [1.0, 1.5, 2.5]}
    assert tick_to_time(doc, 0) == pytest.approx(1.0)
    assert tick_to_time(doc, 6) == pytest.approx(1.25)
    assert tick_to_time(doc, 12) == pytest.approx(1.5)
    assert tick_to_time(doc, 18) == pytest.approx(2.0)
    assert tick_to_time(doc, 24) == pytest.approx(2.5)
    # extrapolation with the last / first interval
    assert tick_to_time(doc, 36) == pytest.approx(3.5)
    assert tick_to_time(doc, 30) == pytest.approx(3.0)
    assert tick_to_time(doc, -12) == pytest.approx(0.5)


def test_save_load_roundtrip(tmp_path):
    doc = good()
    p = tmp_path / "s.json"
    save_score(doc, p)
    assert load_score(p) == doc
    broken = copy.deepcopy(doc)
    broken["key_fifths"] = 99
    p.write_text(json.dumps(broken))
    with pytest.raises(ValueError):
        load_score(p)
    with pytest.raises(ValueError):
        save_score(broken, p)


def test_to_events_chords_and_cut():
    doc = make_doc([
        (60, 0, 24, 1), (64, 0, 12, 1),   # chord at 0, longest 24, cut to 12 by next event
        (67, 12, 24, 1),                  # next event
        (40, 0, 12, 2),
    ])
    ev = to_events(doc)
    assert sorted(ev) == [(1, 1), (2, 1)]
    assert ev[(1, 1)][0]["onset_tick"] == 0 and ev[(1, 1)][0]["dur_tick"] == 12
    assert ev[(1, 1)][0]["pitches"] == [60, 64]
    assert ev[(1, 1)][1]["dur_tick"] == 24
    assert ev[(2, 1)] == [{"onset_tick": 0, "dur_tick": 12, "pitches": [40], "srcs": [0]}]
    for evs in ev.values():
        for a, b in zip(evs, evs[1:]):
            assert a["onset_tick"] + a["dur_tick"] <= b["onset_tick"]


def test_mixed_beat_is_rejected():
    from tests.score_helpers import make_doc

    doc = make_doc([(60, 0, 4, 1), (62, 4, 5, 1)])  # boundaries 4 (triplet) and 9 (16th) in beat 0
    with pytest.raises(ValueError, match="staff 1 beat 0.*mixes triplet"):
        validate_score(doc)
    ok = make_doc([(60, 0, 4, 1), (62, 4, 4, 1), (64, 8, 4, 1)])
    validate_score(ok)
    # the same positions on different staves are fine
    validate_score(make_doc([(60, 0, 4, 1), (62, 4, 8, 1), (40, 0, 3, 2), (41, 3, 9, 2)]))


def test_to_events_voices_are_independent():
    doc = make_doc([
        (76, 0, 24, 1, 1),                    # voice 1: held across the voice-2 onsets
        (60, 0, 6, 1, 2), (62, 6, 6, 1, 2), (64, 12, 12, 1, 2),
        (40, 0, 12, 2),                       # staff 2 without voice keys
    ])
    ev = to_events(doc)
    assert sorted(ev) == [(1, 1), (1, 2), (2, 1)]
    assert [(e["onset_tick"], e["dur_tick"]) for e in ev[(1, 1)]] == [(0, 24)]
    assert [(e["onset_tick"], e["dur_tick"]) for e in ev[(1, 2)]] == [(0, 6), (6, 6), (12, 12)]
    assert (2, 2) not in to_events(make_doc([(60, 0, 12, 1)]))
    assert sorted(to_events(make_doc([]))) == [(1, 1), (2, 1)]


def test_voice_key_validation():
    validate_score(make_doc([(60, 0, 12, 1, 1), (62, 0, 12, 1, 2)]))
    for bad in (0, 3, 1.0, True, "1", None):
        doc = make_doc([(60, 0, 12, 1)])
        doc["notes"][0]["voice"] = bad
        with pytest.raises(ValueError, match="voice"):
            validate_score(doc)


def test_mixed_beat_rule_stays_per_staff_across_voices():
    doc = make_doc([(60, 0, 12, 1, 1), (62, 0, 4, 1, 2), (64, 4, 4, 1, 2), (65, 8, 4, 1, 2)])
    validate_score(doc)  # voice 2 alone has triplet boundaries: fine
    doc = make_doc([(60, 0, 3, 1, 1), (61, 3, 9, 1, 1), (62, 0, 4, 1, 2), (64, 4, 8, 1, 2)])
    with pytest.raises(ValueError, match="staff 1 beat 0.*mixes triplet"):
        validate_score(doc)


# stage 7b: compound meters

def cdoc(ts=(6, 8), notes=None, **kw):
    return make_doc(notes if notes is not None else [(60, 0, 12, 1), (62, 12, 4, 1), (64, 16, 2, 1), (65, 18, 6, 1)],
                    time_signature=ts, **kw)


@pytest.mark.parametrize("ts,bpb", [((6, 8), 2), ((9, 8), 3), ((12, 8), 4)])
def test_compound_documents_are_valid(ts, bpb):
    from mt.score.model import beats_per_bar, is_compound

    doc = cdoc(ts)
    validate_score(doc)
    assert is_compound(doc) and beats_per_bar(doc) == bpb and ticks_per_bar(doc) == 12 * bpb
    validate_score(cdoc(ts, first_downbeat=bpb - 1))


@pytest.mark.parametrize("ts,bpb", [((2, 4), 2), ((3, 4), 3), ((4, 4), 4)])
def test_simple_helpers_are_unchanged(ts, bpb):
    from mt.score.model import beats_per_bar, is_compound

    doc = make_doc([(60, 0, 12, 1)], time_signature=ts)
    assert not is_compound(doc) and beats_per_bar(doc) == bpb and ticks_per_bar(doc) == 12 * bpb


@pytest.mark.parametrize("ts", [[6, 4], [3, 8], [5, 8], [7, 8], [12, 4], [4, 8], [2, 8], [24, 8], [6, 16], [0, 8]])
def test_unsupported_numerator_denominator_combinations(ts):
    doc = cdoc((6, 8))
    doc["time_signature"] = ts
    with pytest.raises(ValueError, match="unsupported time_signature"):
        validate_score(doc)


@pytest.mark.parametrize("tick", [1, 3, 5, 7, 9, 11])
def test_compound_rejects_the_simple_only_and_odd_grid_ticks(tick):
    with pytest.raises(ValueError, match="off the grid"):
        validate_score(cdoc(notes=[(60, tick, 12, 1)]))  # onset
    with pytest.raises(ValueError, match="end tick .* off the grid"):
        validate_score(cdoc(notes=[(60, 0, tick, 1)]))  # end


@pytest.mark.parametrize("tick", [2, 10])
def test_the_16th_grid_ticks_2_and_10_are_valid_only_in_compound_meters(tick):
    validate_score(cdoc(notes=[(60, tick, 2, 1), (62, 12, 12, 1)]))
    with pytest.raises(ValueError, match="off the grid"):
        validate_score(make_doc([(60, tick, 12, 1)], time_signature=(4, 4)))
    with pytest.raises(ValueError, match="off the grid"):
        validate_score(make_doc([(60, 0, tick, 1), (62, 12, 12, 1)], time_signature=(4, 4)))


@pytest.mark.parametrize("ts,bpb", [((6, 8), 2), ((9, 8), 3), ((12, 8), 4)])
def test_compound_first_downbeat_is_below_beats_per_bar(ts, bpb):
    with pytest.raises(ValueError, match=f"first_downbeat must satisfy 0 <= first_downbeat < {bpb}"):
        validate_score(cdoc(ts, first_downbeat=bpb))
    with pytest.raises(ValueError, match="first_downbeat"):
        validate_score(cdoc(ts, first_downbeat=-1))


def test_compound_has_no_mixed_beat_rule_and_allows_ticks_4_and_8_with_2_6_10():
    # simple meters: ticks 4 / 8 (triplet) may not share a beat with 3 / 6 / 9; compound: 4, 8 are eighths
    validate_score(cdoc(notes=[(60, 0, 2, 1), (62, 2, 2, 1), (64, 4, 4, 1), (65, 8, 2, 1), (67, 10, 2, 1)]))


def test_compound_requires_integer_time_signature_entries():
    doc = cdoc()
    doc["time_signature"] = [6.0, 8]
    with pytest.raises(ValueError, match="two integers"):
        validate_score(doc)


def test_compound_save_load_round_trip(tmp_path):
    doc = cdoc((9, 8))
    save_score(doc, tmp_path / "c.json")
    assert load_score(tmp_path / "c.json") == doc

"""Stage 9a: sustain pedal (spans, sounding note ends, score JSON key, MIDI controller 64)."""

import copy
import importlib.util
import shutil
import subprocess
from pathlib import Path

import numpy as np
import pretty_midi
import pytest

from mt.score.model import tick_to_time, validate_score
from mt.score.pedal import apply_offsets, clean_spans, outer_indices, sounding_offsets, spans_to_ticks
from mt.score.pipeline import make_score
from mt.score.write import write_midi
from tests.score_helpers import make_doc


def N(pitch, on, off):
    return {"pitch": pitch, "onset": on, "offset": off}


# ---- clean_spans ----

def test_clean_spans_sorts_merges_and_drops_empty():
    raw = [{"onset": 5.0, "offset": 6.0}, {"onset": 1.0, "offset": 2.0}, {"onset": 1.5, "offset": 3.0},
           {"onset": 3.0, "offset": 3.5}, {"onset": 4.0, "offset": 4.0}, {"onset": 4.5, "offset": 4.2}]
    assert clean_spans(raw) == [(1.0, 3.5), (5.0, 6.0)]
    assert clean_spans([(2.0, 3.0), (0.0, 1.0)]) == [(0.0, 1.0), (2.0, 3.0)]
    assert clean_spans(None) == [] and clean_spans([]) == []


# ---- sounding_offsets ----

def test_sounding_offset_released_inside_a_span_goes_to_its_end():
    assert sounding_offsets([N(60, 0.0, 0.5)], [{"onset": 0.2, "offset": 2.0}]) == [2.0]


def test_sounding_offset_released_outside_every_span_keeps_key_up():
    notes = [N(60, 0.0, 0.1), N(62, 3.0, 3.5)]
    assert sounding_offsets(notes, [{"onset": 0.2, "offset": 2.0}]) == [0.1, 3.5]
    # the span's end is exclusive, its start inclusive
    assert sounding_offsets([N(60, 0.0, 2.0)], [{"onset": 0.2, "offset": 2.0}]) == [2.0]
    assert sounding_offsets([N(60, 0.0, 0.2)], [{"onset": 0.2, "offset": 2.0}]) == [2.0]


def test_sounding_offset_stops_at_the_next_onset_of_the_same_pitch():
    notes = [N(60, 0.0, 0.5), N(60, 1.0, 1.2), N(62, 0.5, 0.7)]
    out = sounding_offsets(notes, [{"onset": 0.2, "offset": 2.0}])
    assert out[0] == 1.0          # re-struck pitch inside the span
    assert out[1] == 2.0          # the last one runs to the span end
    assert out[2] == 2.0          # another pitch is not affected by the C
    # an onset equal to the note's own onset is not "strictly later"
    assert sounding_offsets([N(60, 0.0, 0.5), N(60, 0.0, 0.6)], [{"onset": 0.2, "offset": 2.0}]) == [2.0, 2.0]


def test_sounding_offset_never_earlier_than_key_up_and_key_held_past_the_span():
    # the key is held past the span: released outside every span, unchanged
    assert sounding_offsets([N(60, 0.0, 3.0)], [{"onset": 0.2, "offset": 2.0}]) == [3.0]
    # the same pitch is struck again before the key-up of the first (overlap): not earlier than key-up
    assert sounding_offsets([N(60, 0.0, 1.5), N(60, 1.0, 1.6)], [{"onset": 0.2, "offset": 2.0}])[0] == 1.5
    assert sounding_offsets([N(60, 0.0, 0.5)], []) == [0.5]


def test_apply_offsets_modes():
    notes = [N(72, 0.0, 0.3), N(64, 0.0, 0.3), N(40, 0.0, 0.3), N(47, 0.0, 0.3)]
    staves = [1, 1, 2, 2]
    ped = [{"onset": 0.1, "offset": 2.0}]
    assert outer_indices(notes, staves) == {0, 2}
    assert [n["offset"] for n in apply_offsets(notes, ped, "key", staves)] == [0.3] * 4
    assert [n["offset"] for n in apply_offsets(notes, ped, "pedal", staves)] == [2.0] * 4
    assert [n["offset"] for n in apply_offsets(notes, ped, "pedal_outer", staves)] == [2.0, 0.3, 2.0, 0.3]
    assert [n["offset"] for n in apply_offsets(notes, [], "pedal", staves)] == [0.3] * 4
    with pytest.raises(ValueError):
        apply_offsets(notes, ped, "nope", staves)


# ---- make_score: offsets ----

def _piece():
    """Melody over an inner chord (staff 1) and a bass under a chord (staff 2), then a second onset group; fixed hands."""
    notes = [N(76, 0.0, 0.25), N(64, 0.0, 0.25), N(67, 0.0, 0.25), N(40, 0.0, 0.25), N(47, 0.0, 0.25), N(52, 0.0, 0.25),
             N(72, 3.0, 3.25), N(45, 3.0, 3.25)]
    beat_info = {"beats": [0.5 * i for i in range(9)], "downbeats": [0.0, 2.0], "name": "t"}
    return notes, beat_info


def _durs(doc):
    return {n["pitch"]: n["dur_tick"] for n in doc["notes"] if n["onset_tick"] == 0}


def test_make_score_pedal_outer_lengthens_only_the_outer_lines():
    notes, bi = _piece()
    ped = [{"onset": 0.05, "offset": 2.0}]
    key = make_score(notes, bi, hands="fixed", pedal=ped)
    outer = make_score(notes, bi, hands="fixed", pedal=ped, offsets="pedal_outer")
    allp = make_score(notes, bi, hands="fixed", pedal=ped, offsets="pedal")
    k, o, a = _durs(key), _durs(outer), _durs(allp)
    assert all(v <= 6 for v in k.values())
    assert o[76] > 24 and o[40] > 24                              # melody top and bass bottom: sounding length
    assert all(o[p] == k[p] for p in (64, 67, 47, 52))            # the inner notes keep the key-up time
    assert all(a[p] > 24 for p in a)
    for d in (key, outer, allp):
        assert [n["onset_tick"] for n in d["notes"]] == [n["onset_tick"] for n in key["notes"]]
    assert "offsets=pedal_outer" in outer["source"]["method"] and "offsets=pedal" in allp["source"]["method"]
    assert "offsets" not in key["source"]["method"]
    assert key["pedal"] == outer["pedal"] == allp["pedal"] == [[1, 48]]


def test_make_score_without_spans_all_modes_are_identical_and_without_pedal_key():
    notes, bi = _piece()
    base = make_score(notes, bi, hands="fixed")
    for mode in ("key", "pedal", "pedal_outer"):
        for ped in (None, [], [{"onset": 1.0, "offset": 1.0}]):
            d = make_score(notes, bi, hands="fixed", pedal=ped, offsets=mode)
            assert "pedal" not in d
            e = copy.deepcopy(d)
            e["source"]["method"] = base["source"]["method"]
            assert e == base


def test_make_score_key_offsets_do_not_change_the_notes_beyond_the_pedal_key():
    notes, bi = _piece()
    base = make_score(notes, bi, hands="fixed")
    d = make_score(notes, bi, hands="fixed", pedal=[{"onset": 0.05, "offset": 2.0}], offsets="key")
    ped = d.pop("pedal")
    assert d == base and ped


def test_make_score_rejects_unknown_offsets():
    notes, bi = _piece()
    with pytest.raises(ValueError):
        make_score(notes, bi, offsets="nope")


def test_spans_to_ticks_clamps_drops_and_merges():
    beats = [0.5 * i for i in range(5)]  # 0 .. 2.0 s
    assert spans_to_ticks([(0.5, 1.0)], beats) == [[12, 24]]
    assert spans_to_ticks([(-1.0, 0.5), (1.5, 9.0)], beats) == [[0, 12], [36, 48]]
    assert spans_to_ticks([(0.5, 0.5001)], beats) == []
    assert spans_to_ticks([(0.0, 0.5), (0.5002, 1.0)], beats) == [[0, 24]]  # touching after rounding: merged
    assert spans_to_ticks([], beats) == []


# ---- score JSON: pedal key ----

def _with(doc, pedal):
    d = copy.deepcopy(doc)
    d["pedal"] = pedal
    return d


def test_pedal_key_round_trip_and_validation():
    doc = make_doc([(60, 0, 12, 1), (62, 12, 12, 1)])
    validate_score(_with(doc, [[0, 6], [10, 30]]))
    validate_score(_with(doc, [[0, 6], [6, 30]]))  # touching is not overlapping
    validate_score(_with(doc, []))
    validate_score(doc)
    for bad in ([[5, 5]], [[6, 5]], [[-1, 5]], [[0, 10], [5, 20]], [[10, 20], [0, 5]], [[0.5, 3]], [[0, 3, 4]], [0, 3], "x", [[True, 3]]):
        with pytest.raises(ValueError):
            validate_score(_with(doc, bad))


def test_make_score_stores_integer_ticks_that_validate():
    notes, bi = _piece()
    d = make_score(notes, bi, hands="fixed", pedal=[{"onset": 0.5, "offset": 1.0}, {"onset": 1.5, "offset": 2.5}])
    assert d["pedal"] == [[12, 24], [36, 60]]
    validate_score(d)


# ---- MIDI ----

def _cc(pm):
    return [[(c.time, c.value) for c in inst.control_changes if c.number == 64] for inst in pm.instruments]


@pytest.mark.parametrize("tempo", ["constant", "performed"])
def test_midi_holds_the_controller_events_at_the_expected_times(tmp_path, tempo):
    ibi = 0.5 * (1 + 0.3 * np.sin(np.arange(30) / 4.0))
    beats = [2.0 + float(x) for x in np.concatenate([[0.0], np.cumsum(ibi)])]
    doc = make_doc([(60 + k % 12, 12 * k, 6, 1 + k % 2) for k in range(len(beats) - 1)], n_beats=len(beats))
    doc["beats"] = beats
    spans = [[5, 29], [40, 100], [200, 215]]
    doc["pedal"] = spans
    p = tmp_path / "p.mid"
    write_midi(doc, p, tempo=tempo)
    pm = pretty_midi.PrettyMIDI(str(p))
    cc = _cc(pm)
    assert cc[0] == cc[1] and len(cc[0]) == 6
    if tempo == "constant":
        interval = float(np.median(np.diff(beats)))
        want = lambda t: t * interval / 12
    else:
        want = lambda t: tick_to_time(doc, t) - beats[0]
    for (time, value), (tick, v) in zip(cc[0], [(t, 127 if i % 2 == 0 else 0) for i, t in enumerate(x for s in spans for x in s)]):
        assert value == v
        assert time == pytest.approx(want(tick), abs=0.005)


def test_midi_without_pedal_is_byte_identical_to_the_writer_before_stage_9a(tmp_path):
    root = Path(__file__).resolve().parent.parent
    try:
        src = subprocess.run(["git", "show", "6d00c69:mt/score/write.py"], cwd=root, capture_output=True, text=True, check=True).stdout
    except Exception:
        pytest.skip("git history not available")
    spec = importlib.util.spec_from_loader("write_before_9a", loader=None)
    old = importlib.util.module_from_spec(spec)
    exec(compile(src, "write_before_9a.py", "exec"), old.__dict__)
    doc = make_doc([(60, 0, 12, 1), (64, 6, 6, 1), (40, 12, 24, 2), (43, 36, 9, 2)], n_beats=10)
    doc["beats"] = [0.5 + 0.47 * i + 0.01 * (i % 2) for i in range(10)]
    for tempo in ("constant", "performed"):
        a, b = tmp_path / f"a_{tempo}.mid", tmp_path / f"b_{tempo}.mid"
        write_midi(doc, a, velocities={0: 100}, tempo=tempo)
        old.write_midi(doc, b, velocities={0: 100}, tempo=tempo)
        assert a.read_bytes() == b.read_bytes()


# ---- stage 9b: pedal marks in the MusicXML ----

import re
import xml.etree.ElementTree as ET

from mt.score.check import check_musicxml
from mt.score.write import anchor_pedal, write_musicxml


def _marks(path):
    return re.findall(r'<pedal [^>]*type="(start|stop)"', Path(path).read_text())


def _doc(spans, ts=(4, 4), notes=None, n_beats=14):
    notes = notes or [(60, 0, 12, 1), (64, 12, 12, 1), (67, 60, 12, 1), (40, 0, 24, 2), (43, 24, 12, 2), (45, 48, 24, 2)]
    d = make_doc(notes, time_signature=ts, n_beats=n_beats)
    d["pedal"] = spans
    return d


def test_anchor_pedal_rules():
    # stage 9c: first element = start nearest the pedal-down tick, last element = END nearest the pedal-up tick
    els = [(0, 12), (12, 24), (24, 36), (36, 48)]
    assert anchor_pedal([(14, 30)], els) == ([(1, 2, 14, 30)], 0, 0, 0)       # end tie (24 / 36): the later one
    assert anchor_pedal([(2, 14), (16, 30)], els)[0] == [(0, 0, 2, 14), (1, 2, 16, 30)]
    assert anchor_pedal([(0, 12), (12, 24)], els) == ([(0, 0, 0, 12), (1, 1, 12, 24)], 0, 0, 1)  # touching marks stay two
    assert anchor_pedal([(13, 40)], els)[0][0][:2] == (1, 2)
    assert anchor_pedal([(5, 6)], els)[0][0][:2] == (0, 0)                      # shorter than the element: that element
    assert anchor_pedal([(6, 12)], els)[0][0][:2] == (0, 0)                     # start tie (0 / 12): the earlier one
    assert anchor_pedal([(5, 6)], [])[1:3] == (0, 1)


def test_anchor_pedal_second_span_in_the_same_element_moves_on_and_a_third_is_absorbed():
    els = [(0, 12), (12, 24), (24, 36), (36, 48)]
    marks, absorbed, dropped, touching = anchor_pedal([(14, 16), (17, 34), (20, 26)], els)
    assert marks == [(1, 1, 14, 16), (2, 2, 17, 34)] and absorbed == 1 and dropped == 0 and touching == 1


def test_anchor_pedal_up_in_the_middle_of_a_long_element_goes_to_the_nearer_end():
    els = [(0, 12), (12, 60), (60, 72)]
    assert anchor_pedal([(0, 30)], els)[0][0][:2] == (0, 0)   # 30 is nearer the end 12 than 60
    assert anchor_pedal([(0, 40)], els)[0][0][:2] == (0, 1)   # 40 is nearer the end 60 than 12


@pytest.mark.parametrize("ts,spans", [((4, 4), [[6, 30], [40, 70]]), ((6, 8), [[2, 14], [20, 40]]), ((3, 4), [[0, 18]])])
def test_pedal_marks_simple_and_compound_pass_the_checks(tmp_path, ts, spans):
    notes = [(60, 0, 12, 1), (64, 12, 12, 1), (40, 0, 24, 2), (43, 24, 12, 2), (45, 36, 24, 2)]
    d = _doc(spans, ts, notes)
    p = tmp_path / "p.musicxml"
    rep = {}
    write_musicxml(d, p, pedal_marks=True, pedal_report=rep)
    assert _marks(p) == ["start", "stop"] * rep["marks"] and rep["marks"] >= 1
    assert check_musicxml(p, d, musescore=True) == []
    assert check_musicxml(p, d) == []


def test_pedal_span_across_a_barline_and_touching_spans(tmp_path):
    d = _doc([[40, 60]])  # bar 1 ends at tick 48
    p = tmp_path / "a.musicxml"
    rep = {}
    write_musicxml(d, p, pedal_marks=True, pedal_report=rep)
    assert rep["marks"] == 1 and check_musicxml(p, d) == []
    d = _doc([[2, 20], [20, 40]])  # touching in the document: two marks (stage 9c)
    rep = {}
    write_musicxml(d, tmp_path / "b.musicxml", pedal_marks=True, pedal_report=rep)
    assert rep["spans"] == 2 and rep["marks"] == 2 and rep["touching"] == 1 and rep["absorbed"] == 0
    assert len(rep["written_starts"]) == 2 and len(rep["start_errors"]) == 2
    assert check_musicxml(tmp_path / "b.musicxml", d) == []


def test_pedal_span_in_a_bar_where_the_lower_staff_has_only_a_rest(tmp_path):
    d = _doc([[52, 70]], notes=[(60, 0, 12, 1), (64, 60, 12, 1), (40, 0, 24, 2), (43, 84, 12, 2)], n_beats=16)
    p = tmp_path / "r.musicxml"
    write_musicxml(d, p, pedal_marks=True)
    assert _marks(p) == ["start", "stop"] and check_musicxml(p, d, musescore=True) == []


def test_pedal_without_marks_flag_is_byte_identical(tmp_path):
    d = _doc([[6, 30]])
    plain = {k: v for k, v in d.items() if k != "pedal"}
    a, b, c = tmp_path / "a.musicxml", tmp_path / "b.musicxml", tmp_path / "c.musicxml"
    write_musicxml(d, a)
    write_musicxml(plain, b)
    write_musicxml(d, c, pedal_marks=False)
    norm = lambda q: re.sub(r'P[0-9a-f]{32}', "Pid", q.read_text())  # music21 writes random part ids on every write
    assert norm(a) == norm(b) == norm(c)
    assert _marks(a) == []
    write_musicxml(plain, tmp_path / "d.musicxml", pedal_marks=True)  # no pedal key: nothing written
    assert norm(tmp_path / "d.musicxml") == norm(b)


def test_checker_flags_unbalanced_pedal_marks(tmp_path):
    d = _doc([[6, 30]])
    p = tmp_path / "p.musicxml"
    write_musicxml(d, p, pedal_marks=True)
    txt = p.read_text()
    bad = tmp_path / "bad.musicxml"
    bad.write_text(txt.replace('type="stop"', 'type="start"', 1))
    assert any("pedal" in m for m in check_musicxml(bad, d))
    bad.write_text(txt.replace('<pedal number="1" sign="yes" type="stop" />', "", 1))
    assert any("pedal" in m for m in check_musicxml(bad, d))


@pytest.mark.skipif(shutil.which("mscore") is None, reason="MuseScore not installed")
def test_pedal_marks_round_trip_through_musescore(tmp_path):
    d = _doc([[6, 30], [40, 70]])
    p = tmp_path / "p.musicxml"
    rep = {}
    write_musicxml(d, p, pedal_marks=True, pedal_report=rep)
    out = tmp_path / "p.mid"
    subprocess.run(["mscore", "-o", str(out), str(p)], check=True, capture_output=True, timeout=180)
    pm = pretty_midi.PrettyMIDI(str(out))
    vals = sorted((c.time, c.value) for i in pm.instruments for c in i.control_changes if c.number == 64)
    assert [v for _, v in vals] == [127, 0] * rep["marks"] and rep["marks"] == 2


@pytest.mark.skipif(shutil.which("mscore") is None, reason="MuseScore not installed")
def test_made_up_six_eight_file_three_marks_come_back_as_three_pedal_changes(tmp_path):
    # 6/8, eighths of 0.5 s (one beat = three eighths = 1.5 s); marks over notes 0-2, 3-5 and 7-11 (eighth k starts at tick 4k)
    notes = [(40 + k, 4 * k, 4, 2) for k in range(12)]
    d = make_doc(notes + [(72, 0, 4, 1)], time_signature=(6, 8), n_beats=8)
    d["beats"] = [1.5 * i for i in range(8)]
    d["pedal"] = [[0, 12], [12, 24], [28, 48]]
    p = tmp_path / "m.musicxml"
    rep = {}
    write_musicxml(d, p, pedal_marks=True, pedal_report=rep)
    assert rep["marks"] == 3 and rep["absorbed"] == 0 and rep["dropped"] == 0 and rep["touching"] == 1
    out = tmp_path / "m.mid"
    subprocess.run(["mscore", "-o", str(out), str(p)], check=True, capture_output=True, timeout=180)
    pm = pretty_midi.PrettyMIDI(str(out))
    ev = sorted((c.time, c.value) for i in pm.instruments for c in i.control_changes if c.number == 64)
    assert [v for _, v in ev] == [127, 0, 127, 0, 127, 0]
    assert 0 <= ev[2][0] - ev[1][0] <= 0.010

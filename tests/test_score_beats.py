"""Tests for mt.score.beats (cover, beat_position, midi_beats, load_beat_json)."""

import json

import mir_eval
import numpy as np
import pytest

from mt.score.beats import beat_position, cover, load_beat_json, midi_beats
from mt.score.meter import infer_meter

GRID = [0.0, 0.5, 1.0, 1.6, 2.2]


def test_cover_extends_both_sides():
    b, n_pre = cover(GRID, -0.3, 3.0)
    assert n_pre == 1
    assert b[0] == pytest.approx(-0.5)
    assert b[1:6] == pytest.approx(GRID)
    assert b[-1] == pytest.approx(2.2 + 0.6 * 2)  # last interval 0.6
    assert b[-1] >= 3.0 and b[-2] < 3.0


def test_cover_noop_and_exact():
    b, n_pre = cover(GRID, 0.0, 2.2)
    assert n_pre == 0 and b == GRID


def test_cover_prepend_many():
    b, n_pre = cover(GRID, -1.2, 2.0)
    assert n_pre == 3
    assert b[0] == pytest.approx(-1.5)
    assert b[n_pre] == pytest.approx(0.0)


def test_beat_position_exact():
    assert beat_position(GRID, 0.0) == pytest.approx(0.0)
    assert beat_position(GRID, 0.25) == pytest.approx(0.5)
    assert beat_position(GRID, 1.3) == pytest.approx(2.5)
    assert beat_position(GRID, 2.2) == pytest.approx(4.0)
    # before the first beat: first interval 0.5; after the last: last interval 0.6
    assert beat_position(GRID, -0.25) == pytest.approx(-0.5)
    assert beat_position(GRID, 2.8) == pytest.approx(5.0)


def test_beat_position_vectorised():
    p = beat_position(GRID, np.array([-0.25, 0.25, 1.3, 2.8]))
    assert p == pytest.approx([-0.5, 0.5, 2.5, 5.0])


def _pattern(bpm, bars, num=4, t0=0.7):
    """Bass on every downbeat, chords on the other beats, 8ths on the off-beats of the last beat."""
    sp = 60.0 / bpm
    notes, beats, downs = [], [], []
    for bar in range(bars):
        for k in range(num):
            t = t0 + (bar * num + k) * sp
            beats.append(t)
            if k == 0:
                downs.append(t)
                notes.append({"pitch": 40, "onset": t, "offset": t + sp * 0.9, "velocity": 100})
                notes.append({"pitch": 64, "onset": t, "offset": t + sp * 0.9, "velocity": 70})
            else:
                for p in (60, 64, 67):
                    notes.append({"pitch": p, "onset": t, "offset": t + sp * 0.9, "velocity": 70})
            if k == num - 1:
                notes.append({"pitch": 72, "onset": t + sp / 2, "offset": t + sp * 0.9, "velocity": 50})
    notes.sort(key=lambda n: (n["onset"], n["pitch"]))
    return notes, beats, downs


@pytest.mark.parametrize("bpm", [90, 132])
def test_midi_beats_44(bpm):
    notes, beats, downs = _pattern(bpm, bars=16)
    res = midi_beats(notes)
    fb = mir_eval.beat.f_measure(np.array(beats), np.array(res["beats"]))
    fd = mir_eval.beat.f_measure(np.array(downs), np.array(res["downbeats"]))
    print(f"bpm={bpm} beat F={fb:.3f} downbeat F={fd:.3f}")
    assert fb >= 0.95
    assert fd >= 0.9


def test_midi_beats_waltz():
    notes, beats, downs = _pattern(120, bars=16, num=3)
    res = midi_beats(notes)
    num, _ = infer_meter(res["beats"], res["downbeats"])
    assert num == 3


def test_midi_beats_too_short():
    assert midi_beats([]) == {"beats": [], "downbeats": []}


def test_load_beat_json(tmp_path):
    p = tmp_path / "b.json"
    p.write_text(json.dumps({"beats": [0, 0.5, 1], "downbeats": [0], "meta": {"x": 1}}))
    d = load_beat_json(p)
    assert d["beats"] == [0.0, 0.5, 1.0] and d["downbeats"] == [0.0] and d["meta"] == {"x": 1}

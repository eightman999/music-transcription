import shutil

import pytest

from mt.score.from_musicxml import bar_sum_problems, read_musicxml
from mt.score.write import write_musicxml
from tests.score_helpers import make_doc


def test_roundtrip(tmp_path):
    doc = make_doc(
        [(60, 0, 12, 1), (64, 0, 12, 1), (67, 12, 24, 1), (36, 0, 24, 2), (43, 24, 12, 2), (62, 48, 6, 1)],
        time_signature=(3, 4), key_fifths=-2, n_beats=12,
    )
    p = tmp_path / "x.musicxml"
    write_musicxml(doc, p)
    v = read_musicxml(p, seconds_per_quarter=0.5)
    assert v["time_signature"] == [3, 4] and v["key_fifths"] == -2
    got = sorted((n["pitch"], n["staff"], round(n["onset_beats"], 4)) for n in v["notes"])
    want = sorted((n["pitch"], n["staff"], n["onset_tick"] / 12) for n in doc["notes"])
    assert got == want
    assert v["downbeats"][0] == 0.0 and v["downbeats"][1] == pytest.approx(1.5)
    assert v["beats"][1] == 0.5
    assert bar_sum_problems(p) == 0


def test_tied_notes_merged(tmp_path):
    # a note held across a barline is written as tied notes: counted once
    doc = make_doc([(60, 36, 24, 1)], n_beats=12)
    p = tmp_path / "t.musicxml"
    write_musicxml(doc, p)
    v = read_musicxml(p)
    assert [(n["pitch"], n["onset_beats"]) for n in v["notes"]] == [(60, 3.0)]

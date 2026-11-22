import xml.etree.ElementTree as ET

import pretty_midi
import pytest

from mt.score.check import check_musicxml
from mt.score.write import spell, write_midi, write_musicxml
from tests.score_helpers import make_doc, random_doc, scale_doc


def roundtrip(doc, tmp_path, name="o.musicxml"):
    p = tmp_path / name
    write_musicxml(doc, p)
    problems = check_musicxml(p, doc)
    assert problems == []
    root = ET.parse(p).getroot()
    n_notes = [n for n in root.iter("note") if n.find("rest") is None]
    assert len(n_notes) > 0
    return p, root, n_notes


def test_scale(tmp_path):
    _, root, notes = roundtrip(scale_doc(), tmp_path)
    assert len(notes) == 8
    # music21 writes a StaffGroup of two PartStaffs as ONE piano <part> with two staves
    assert len(root.findall("part")) == 1
    assert root.find(".//staves").text == "2"
    assert [(c.get("number"), c.findtext("sign")) for c in root.iter("clef")] == [("1", "G"), ("2", "F")]


def test_barline_crossing_tie(tmp_path):
    doc = make_doc([(60, 36, 24, 1)])  # starts on beat 4 of bar 1, ends in bar 2
    _, root, notes = roundtrip(doc, tmp_path)
    ties = [t.get("type") for n in notes for t in n.findall("tie")]
    assert sorted(ties) == ["start", "stop"]


def test_triplet(tmp_path):
    doc = make_doc([(60, 0, 4, 1), (62, 4, 4, 1), (64, 8, 4, 1), (65, 12, 12, 1)])
    _, root, _ = roundtrip(doc, tmp_path)
    assert root.find(".//time-modification") is not None


def test_pickup(tmp_path):
    doc = make_doc([(60, 0, 12, 1), (62, 12, 12, 1), (64, 24, 12, 1), (65, 36, 12, 1), (67, 48, 12, 1)],
                   first_downbeat=3)
    p, root, notes = roundtrip(doc, tmp_path)
    first = root.find("part").find("measure")
    # first measure: one beat of rest ahead of the three pickup beats
    assert first.find("note").find("rest") is not None
    assert first.find("note").findtext("duration") == str(first.find("attributes").findtext("divisions"))
    assert len(root.find("part").findall("measure")) == 2


def test_chords_both_staves(tmp_path):
    doc = make_doc([(48, 0, 24, 2), (55, 0, 24, 2), (64, 0, 12, 1), (67, 0, 12, 1), (72, 0, 12, 1),
                    (64, 12, 12, 1), (50, 24, 12, 2), (57, 24, 12, 2)])
    roundtrip(doc, tmp_path)


@pytest.mark.parametrize("ts", [(3, 4), (2, 4)])
def test_other_meters(tmp_path, ts):
    doc = make_doc([(60 + i, 12 * i, 12 + 6 * (i % 2), 1) for i in range(9)] + [(40, 5 * 12, 30, 2)],
                   time_signature=ts)
    roundtrip(doc, tmp_path)


def test_key_spelling(tmp_path):
    assert spell(63, -3)[:2] == ("E", -1)
    assert spell(63, 4)[:2] == ("D", 1)
    assert spell(71, -6) == ("C", -1, 5)   # Cb5
    assert spell(65, 6) == ("E", 1, 4)     # E#4
    assert spell(64, -7) == ("F", -1, 4)   # Fb4
    for kf, step, alter in [(-3, "E", "-1"), (4, "D", "1")]:
        doc = make_doc([(63, 0, 12, 1)], key_fifths=kf)
        _, root, notes = roundtrip(doc, tmp_path, f"k{kf}.musicxml")
        p = notes[0].find("pitch")
        assert p.findtext("step") == step and p.findtext("alter") == alter
        assert root.find(".//key/fifths").text == str(kf)


@pytest.mark.parametrize("kf", [-7, -6, 6, 7])
def test_extreme_keys_all_pitch_classes(tmp_path, kf):
    doc = make_doc([(60 + i, 12 * i, 12, 1) for i in range(12)], key_fifths=kf)
    roundtrip(doc, tmp_path)


def test_random_300(tmp_path):
    doc = random_doc()
    assert len(doc["notes"]) == 300
    roundtrip(doc, tmp_path)


def test_empty_score(tmp_path):
    doc = make_doc([])
    p = tmp_path / "e.musicxml"
    write_musicxml(doc, p)
    assert check_musicxml(p, doc) == []


def test_midi(tmp_path):
    doc = make_doc([(60, 0, 12, 1), (40, 12, 24, 2)])
    doc["beats"] = [0.5 * i for i in range(4)]
    p = tmp_path / "o.mid"
    write_midi(doc, p, velocities={0: 100})
    pm = pretty_midi.PrettyMIDI(str(p))
    assert [i.name for i in pm.instruments] == ["Right", "Left"]
    right, left = pm.instruments
    assert right.notes[0].pitch == 60 and right.notes[0].velocity == 100
    assert left.notes[0].velocity == 80
    assert right.notes[0].end == pytest.approx(0.5, abs=1e-3)
    assert left.notes[0].start == pytest.approx(0.5, abs=1e-3) and left.notes[0].end == pytest.approx(1.5, abs=1e-3)
    assert pm.estimate_tempi()[0].size >= 0
    assert pm.get_tempo_changes()[1][0] == pytest.approx(120.0, abs=0.1)

from fractions import Fraction

import json
import subprocess
import sys
import xml.etree.ElementTree as ET

from mt.score.check import check_musicxml
from mt.score.model import save_score
from mt.score.write import write_musicxml
from tests.score_helpers import make_doc, scale_doc


def written(tmp_path):
    doc = scale_doc()
    p = tmp_path / "ok.musicxml"
    write_musicxml(doc, p)
    assert check_musicxml(p, doc) == []
    return doc, p


def mutate(p, fn):
    tree = ET.parse(p)
    fn(tree.getroot())
    out = p.with_name("broken.musicxml")
    tree.write(out, encoding="utf-8", xml_declaration=True)
    return out


def pitched(root):
    return [n for n in root.iter("note") if n.find("pitch") is not None]


def test_detects_deleted_note(tmp_path):
    doc, p = written(tmp_path)

    def f(root):  # turn one note into a rest: bar sums stay valid, only the round trip can notice
        n = pitched(root)[3]
        n.remove(n.find("pitch"))
        ET.SubElement(n, "rest")
        n.insert(0, n.find("rest"))
    probs = check_musicxml(mutate(p, f), doc)
    assert any("missing in file" in s for s in probs), probs


def test_detects_changed_pitch(tmp_path):
    doc, p = written(tmp_path)

    def f(root):
        s = pitched(root)[2].find("pitch").find("step")
        s.text = "A" if s.text != "A" else "B"
    probs = check_musicxml(mutate(p, f), doc)
    assert any("missing in file" in s for s in probs) and any("unexpected in file" in s for s in probs), probs


def test_detects_time_signature_change_in_json(tmp_path):
    doc, p = written(tmp_path)
    doc["time_signature"] = [3, 4]
    probs = check_musicxml(p, doc)
    assert any("time signature" in s for s in probs), probs


def test_detects_key_change_in_json(tmp_path):
    doc, p = written(tmp_path)
    doc["key_fifths"] = 2
    assert any("key signature" in s for s in check_musicxml(p, doc))


def test_detects_changed_duration(tmp_path):
    doc, p = written(tmp_path)

    doc2 = json.loads(json.dumps(doc))
    doc2["notes"][0]["dur_tick"] = 6  # file has 12
    probs = check_musicxml(p, doc2)
    assert any("wrong duration" in s for s in probs), probs


def test_unparsable_file(tmp_path):
    p = tmp_path / "x.musicxml"
    p.write_text("not xml")
    assert any("cannot parse" in s for s in check_musicxml(p, scale_doc()))


def test_cli_exit_codes(tmp_path):
    doc, p = written(tmp_path)
    j = tmp_path / "s.json"
    save_score(doc, j)
    r = subprocess.run([sys.executable, "-m", "mt.score.check", str(p), str(j)], capture_output=True, text=True)
    assert r.returncode == 0 and "check: OK" in r.stdout
    doc["key_fifths"] = 3
    save_score(doc, j)
    r = subprocess.run([sys.executable, "-m", "mt.score.check", str(p), str(j)], capture_output=True, text=True)
    assert r.returncode == 1 and "key signature" in r.stdout


def _bad_file(tmp_path, build):
    """MusicXML whose first measure is made by build(measure); returns (path, doc)."""


    from music21 import duration, meter, note, stream

    m = stream.Measure(number=1)
    m.insert(0, meter.TimeSignature("4/4"))
    build(m, note, duration)
    part = stream.Part()
    part.append(m)
    sc = stream.Score()
    sc.insert(0, part)
    p = tmp_path / "bad.musicxml"
    sc.write("musicxml", fp=str(p))
    return p, scale_doc()


def test_detects_incomplete_triplet(tmp_path):
    doc = make_doc([(60, 0, 4, 1), (62, 4, 4, 1), (64, 8, 4, 1), (65, 12, 36, 1)])
    p = tmp_path / "t.musicxml"
    write_musicxml(doc, p)
    assert check_musicxml(p, doc) == []

    def f(root):  # drop the middle member of the triplet
        part = root.find("part")
        m1 = part.find("measure")
        notes = [n for n in m1.findall("note") if n.find("time-modification") is not None and n.findtext("staff") == "1"]
        m1.remove(notes[1])
    probs = check_musicxml(mutate(p, f), doc)
    assert any("complete beat-contained" in s for s in probs), probs


def test_detects_triplet_crossing_beat(tmp_path):
    doc = make_doc([(60, 0, 4, 1), (62, 4, 4, 1), (64, 8, 4, 1), (65, 12, 36, 1)])
    p = tmp_path / "t.musicxml"
    write_musicxml(doc, p)

    def f(root):  # the last member lasts 2/3 quarter: the group is 4/3 beats long and leaves its beat
        m1 = root.find("part").find("measure")
        staff1 = [n for n in m1.findall("note") if n.findtext("staff") == "1"]
        trip = [n for n in staff1 if n.find("time-modification") is not None]
        d = trip[2].find("duration")
        d.text = str(int(d.text) * 2)
    probs = check_musicxml(mutate(p, f), doc)
    assert any("complete beat-contained" in s for s in probs), probs


def test_detects_double_dot(tmp_path):
    def build(m, note, duration):
        m.insert(0, note.Note(60, quarterLength=1.75))
        m.insert(1.75, note.Rest(quarterLength=2.25))

    p, doc = _bad_file(tmp_path, build)
    assert any("dots" in s for s in check_musicxml(p, doc))


def test_detects_quintuplet(tmp_path):
    def build(m, note, duration):
        for i in range(5):
            n = note.Note(60, quarterLength=Fraction(1, 5))
            m.insert(i / 5, n)
        m.insert(1, note.Rest(quarterLength=3))

    p, doc = _bad_file(tmp_path, build)
    assert any("only 3:2 is allowed" in s for s in check_musicxml(p, doc))


def test_detects_complex_duration(tmp_path):
    doc, p = written(tmp_path)

    def f(root):  # first note 1.25 quarters long, without a <type> (music21 then calls it complex)
        note_el = root.find(".//note")
        d = note_el.find("duration")
        d.text = str(int(d.text) * 5 // 4)
        note_el.remove(note_el.find("type"))
    probs = check_musicxml(mutate(p, f), doc)
    assert any("non-standard duration" in s for s in probs), probs


def test_musescore_rule_is_opt_in(tmp_path, monkeypatch):
    from mt.score import check as chk

    doc, p = written(tmp_path)
    monkeypatch.setattr(chk, "check_musescore_loads", lambda path, **kw: (kw["_detail"].append(40), False)[1])
    assert check_musicxml(p, doc) == []
    assert check_musicxml(p, doc, musescore=True) == ["MuseScore cannot load the file (exit 40)"]
    monkeypatch.setattr(chk, "check_musescore_loads", lambda path, **kw: None)
    assert check_musicxml(p, doc, musescore=True) == []

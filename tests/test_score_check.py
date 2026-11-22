import json
import subprocess
import sys
import xml.etree.ElementTree as ET

from mt.score.check import check_musicxml
from mt.score.model import save_score
from mt.score.write import write_musicxml
from tests.score_helpers import scale_doc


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

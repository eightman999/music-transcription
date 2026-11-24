import os
import sys
import textwrap

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
from add_score_labels import build_labels, match_xml_midi, read_xml_notes


def xml(measures, parts=1, divisions=2, time=(4, 4)):
    ps = ""
    for p in range(parts):
        ms = ""
        for i, body in enumerate(measures[p] if parts > 1 else measures, 1):
            attrs = (f"<attributes><divisions>{divisions}</divisions><time><beats>{time[0]}</beats>"
                     f"<beat-type>{time[1]}</beat-type></time></attributes>") if i == 1 else ""
            ms += f'<measure number="{i}">{attrs}{body}</measure>'
        ps += f'<part id="P{p + 1}">{ms}</part>'
    return f'<?xml version="1.0"?><score-partwise version="3.1">{ps}</score-partwise>'


def note(step="C", octave=4, dur=2, voice=None, staff=None, chord=False, tie=(), grace=False, alter=None, extra=""):
    s = "<note>" + ("<grace/>" if grace else "") + ("<chord/>" if chord else "")
    s += f"<pitch><step>{step}</step>" + (f"<alter>{alter}</alter>" if alter is not None else "") + f"<octave>{octave}</octave></pitch>"
    if not grace:
        s += f"<duration>{dur}</duration>"
    s += "".join(f'<tie type="{t}"/>' for t in tie)
    if voice:
        s += f"<voice>{voice}</voice>"
    if staff:
        s += f"<staff>{staff}</staff>"
    return s + extra + "</note>"


def write(tmp_path, text):
    p = tmp_path / "s.musicxml"
    p.write_text(text)
    return p


def test_two_voices_with_backup(tmp_path):
    m = note("C", 5, 8, "1", 1) + "<backup><duration>8</duration></backup>" + note("C", 3, 4, "5", 2) + note("G", 3, 4, "5", 2)
    ns = read_xml_notes(write(tmp_path, xml([m])))
    assert [(n["onset_q"], n["pitch"], n["dur_q"], n["score_voice"]) for n in ns] == [
        (0.0, 48, 2.0, "2:5"), (0.0, 72, 4.0, "1:1"), (2.0, 55, 2.0, "2:5")]


def test_chord_shares_onset_and_grace_skipped(tmp_path):
    m = note("C", 4, 2, "1") + note("E", 4, 2, "1", chord=True) + note("D", 4, grace=True, voice="1") + note("G", 4, 2, "1", alter=1)
    ns = read_xml_notes(write(tmp_path, xml([m])))
    assert [(n["onset_q"], n["pitch"]) for n in ns] == [(0.0, 60), (0.0, 64), (1.0, 68)]
    assert all(n["dur_q"] == 1.0 for n in ns)


def test_tie_across_barline_is_one_note(tmp_path):
    m1 = note("D", 4, 4, "1") + note("C", 4, 4, "1", tie=("start",))
    m2 = note("C", 4, 4, "1", tie=("stop",)) + note("E", 4, 4, "1")
    ns = read_xml_notes(write(tmp_path, xml([m1, m2])))
    c = [n for n in ns if n["pitch"] == 60]
    assert len(c) == 1 and c[0]["onset_q"] == 2.0 and c[0]["dur_q"] == 4.0
    assert [(n["pitch"], n["onset_q"]) for n in ns if n["pitch"] != 60] == [(62, 0.0), (64, 6.0)]


def test_tie_chain_and_measure_offset(tmp_path):
    m1 = note("C", 4, 8, "1", tie=("start",))
    m2 = note("C", 4, 8, "1", tie=("stop", "start"))
    m3 = note("C", 4, 4, "1", tie=("stop",))
    ns = read_xml_notes(write(tmp_path, xml([m1, m2, m3])))
    assert len(ns) == 1 and ns[0]["dur_q"] == 10.0


def test_missing_voice_and_staff_default(tmp_path):
    ns = read_xml_notes(write(tmp_path, xml([note("C", 4, 8)])))
    assert ns[0]["score_voice"] == "1:1" and ns[0]["staff"] == 1


def test_two_parts_staff_is_part_number(tmp_path):
    ns = read_xml_notes(write(tmp_path, xml([[note("C", 5, 8)], [note("C", 3, 8)]], parts=2)))
    assert sorted((n["staff"], n["score_voice"]) for n in ns) == [(1, "1:1"), (2, "2:1")]


def test_rest_and_unpitched_advance_time(tmp_path):
    m = "<note><rest/><duration>4</duration></note>" + note("C", 4, 4)
    ns = read_xml_notes(write(tmp_path, xml([m])))
    assert [n["onset_q"] for n in ns] == [2.0]


def test_match_and_labels(tmp_path):
    xs = [{"onset_q": 0.0, "dur_q": 2.0, "pitch": 60, "staff": 1, "voice": "1", "score_voice": "1:1"},
          {"onset_q": 1.0, "dur_q": 1.0, "pitch": 62, "staff": 2, "voice": "5", "score_voice": "2:5"}]
    ms = [(0, 0, 60, 0.005), (1, 0, 62, 1.0), (1, 1, 70, 3.0)]
    mt = match_xml_midi(xs, ms)
    assert mt == {(0, 0): 0, (1, 0): 1}
    labs = build_labels(None, [(0, 0), None, (1, 1), (1, 0)], xs, mt)
    assert labs[0] == {"score_dur_q": 2.0, "score_voice": "1:1", "score_staff": 1}
    assert labs[1] == {"score_dur_q": None, "score_voice": None, "score_staff": None} == labs[2]
    assert labs[3]["score_voice"] == "2:5"

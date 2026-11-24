import pytest

from mt.score import readability as R
from mt.score.readability import evaluate_readability, transfer_labels, xml_stats

REF = {"beats": [float(i) for i in range(40)], "downbeats": [float(i) for i in range(0, 40, 4)],
       "time_signature": [4, 4], "beats_per_bar": 4}


def mk_doc(rows):
    """rows: (src, tick, dur) -> doc on staff 1."""
    return {"notes": [{"src": s, "pitch": 60 + s, "onset_tick": t, "dur_tick": d, "staff": 1} for s, t, d in rows]}


def mk_inputs(beats):
    return [{"score_beat": b, "onset": 0.0, "pitch": 60 + i} for i, b in enumerate(beats)]


def test_triplet_beats():
    # beat 0: triplet in score and written; beat 1: written triplet, score has an eighth; beat 2: written triplet on a
    # correct note, one off-grid reference note (not a reference triplet beat), one dropped note;
    # beat 3: triplet in score, written as sixteenths
    inputs = mk_inputs([0.0, 1 / 3, 2 / 3, 1.0, 1.5, 2.0, 2 + 1 / 3, 2.45, 3.0, 3 + 1 / 3, 3 + 2 / 3])
    doc = mk_doc([(0, 0, 4), (1, 4, 4), (2, 8, 4), (3, 12, 4), (4, 16, 8), (5, 24, 4), (6, 28, 4),
                  (8, 36, 6), (9, 42, 3), (10, 45, 3)])
    r = R.triplet_beats(doc, REF, inputs)
    assert (r["triplet_est_n"], r["triplet_est_correct"]) == (3, 2)
    assert (r["triplet_ref_n"], r["triplet_ref_found"]) == (2, 1)
    assert r["triplet_precision"] == pytest.approx(2 / 3) and r["triplet_recall"] == 0.5
    assert r["triplet_f1"] == pytest.approx(2 * (2 / 3) * 0.5 / (2 / 3 + 0.5))


def test_triplet_beat_without_reference_is_not_counted_and_none_when_empty():
    inputs = mk_inputs([None, None])
    r = R.triplet_beats(mk_doc([(0, 0, 4), (1, 4, 4)]), REF, inputs)
    assert r["triplet_est_n"] == 0 and r["triplet_precision"] is None and r["triplet_recall"] is None
    assert r["triplet_f1"] is None


def test_note_values():
    doc = mk_doc([(0, 0, 12), (1, 12, 6), (2, 24, 12), (3, 36, 12), (5, 48, 12)])
    q = [1.0, 1.0, 0.5, 1.0, 2.0, 0.125, None]
    labels = [{"score_dur_q": x, "score_voice": "1:1", "score_staff": 1} for x in q[:6]] + [
        {"score_dur_q": None, "score_voice": None, "score_staff": None}]
    r = R.note_values(doc, labels)
    assert r["dur_n"] == 5 and r["dur_excluded_n"] == 1 and r["dur_dropped_n"] == 1
    assert r["notevalue_acc"] == pytest.approx(2 / 5)
    assert r["notevalue_short"] == pytest.approx(1 / 5) and r["notevalue_long"] == pytest.approx(1 / 5)
    assert r["notevalue_acc_long_n"] == 4 and r["notevalue_acc_long"] == pytest.approx(2 / 4)


def test_voice_links_with_two_event_lists(monkeypatch):
    inputs = mk_inputs([0.0, 1.0, 2.0, 0.0, 6.0, 2.0])
    labels = [{"score_dur_q": 1.0, "score_voice": v, "score_staff": 1} for v in ("1:1", "1:1", "1:1", "1:2", "1:2", "1:1")]

    def ev(t, srcs):
        return {"onset_tick": t, "dur_tick": 12, "pitches": [60] * len(srcs), "srcs": srcs}

    lists = {(1, 1): [ev(0, [0]), ev(12, [1]), ev(24, [2, 5])], (1, 2): [ev(0, [4]), ev(12, [0]), ev(100, [3])]}
    monkeypatch.setattr(R, "to_events", lambda doc: lists)
    doc = mk_doc([(i, 0, 12) for i in range(6)])
    r = R.voice_links(doc, inputs, labels)
    assert r["voice_link_ref_n"] == 3  # (0,1) (1,2) (1,5); voice 1:2 notes are 6 beats apart
    assert r["voice_link_est_n"] == 4 and r["voice_link_correct"] == 3  # (4,0) is wrong, 88 ticks apart is no link
    assert r["voice_link_p"] == 0.75 and r["voice_link_r"] == 1.0


def test_evaluate_skips_other_denominators_and_runs_all():
    assert evaluate_readability({"notes": []}, {**REF, "time_signature": [6, 8]}, [], []) == {"in_scope": False}
    inputs = mk_inputs([0.0, 1.0])
    labels = [{"score_dur_q": 1.0, "score_voice": "1:1", "score_staff": 1}] * 2
    r = evaluate_readability(mk_doc([(0, 0, 12), (1, 12, 12)]), REF, inputs, labels)
    assert r["in_scope"] and r["notevalue_acc"] == 1.0 and r["voice_link_f1"] == 1.0
    assert r["triplet_est_n"] == 0 and r["triplet_ref_n"] == 0


def test_transfer_labels_uses_match_notes():
    gt = [{"onset": 1.0, "offset": 1.5, "pitch": 60}, {"onset": 2.0, "offset": 2.5, "pitch": 62}]
    det = [{"onset": 1.02, "offset": 1.4, "pitch": 60}, {"onset": 2.2, "offset": 2.5, "pitch": 62}, {"onset": 3, "offset": 3.5, "pitch": 40}]
    gl = [{"score_dur_q": 1.0, "score_voice": "1:1", "score_staff": 1}, {"score_dur_q": 2.0, "score_voice": "2:5", "score_staff": 2}]
    out = transfer_labels(det, gt, gl)
    assert out[0] == gl[0]
    assert out[1] == {"score_dur_q": None, "score_voice": None, "score_staff": None} == out[2]


def test_xml_stats(tmp_path):
    x = """<score-partwise><part id="P1">
    <measure number="1">
      <note><pitch><step>C</step><octave>4</octave></pitch><duration>2</duration><tie type="start"/><voice>1</voice><staff>1</staff>
        <notations><tuplet type="start"/></notations></note>
      <note><chord/><pitch><step>E</step><octave>4</octave></pitch><duration>2</duration><voice>1</voice><staff>1</staff></note>
      <note><rest/><duration>2</duration><voice>1</voice><staff>1</staff></note>
      <note><rest/><duration>4</duration><voice>2</voice><staff>1</staff></note>
    </measure>
    <measure number="2">
      <note><pitch><step>C</step><octave>4</octave></pitch><duration>2</duration><tie type="stop"/><voice>1</voice><staff>1</staff></note>
      <note><rest measure="yes"/><duration>8</duration><voice>1</voice><staff>2</staff></note>
    </measure></part></score-partwise>"""
    p = tmp_path / "a.musicxml"
    p.write_text(x)
    assert xml_stats(p) == {"notes": 2, "rests": 2, "rests_measure": 1, "tie_starts": 1, "tuplet_starts": 1,
                            "measures": 2, "measures_multi_voice": 1}

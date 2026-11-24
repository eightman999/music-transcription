"""Stage 7b: compound meters (6/8, 9/8, 12/8) in the writer, the checker, the pipeline, the metrics and the readability metrics."""

import shutil
import xml.etree.ElementTree as ET
from fractions import Fraction

import pytest

from mt.score.check import check_musescore_loads, check_musicxml
from mt.score.metrics import evaluate_view, view_from_score
from mt.score.model import save_score, validate_score
from mt.score.pipeline import make_score
from mt.score.write import _decompose_compound, write_midi, write_musicxml
from tests.score_helpers import COMPOUND_GRID, make_doc, random_compound_doc

HAVE_MSCORE = shutil.which("mscore") is not None
TS = [(6, 8), (9, 8), (12, 8)]
IDS = ["6/8", "9/8", "12/8"]


def write_and_check(doc, tmp_path, name="c.musicxml", musescore=True):
    p = tmp_path / name
    write_musicxml(doc, p)
    assert check_musicxml(p, doc, musescore=musescore and HAVE_MSCORE) == []
    return p


def cases(bpb):
    """Hand made notes (pitch, onset, dur, staff[, voice]) for a compound meter with `bpb` beats per bar (2 bars)."""
    bar = 12 * bpb
    c = {
        "eighth_runs": [(60 + i % 7, 4 * i, 4, 1) for i in range(2 * bar // 4)],
        "quarter_plus_eighth": [(60 + b % 3, 12 * b + off, ln, 1) for b in range(2 * bpb) for off, ln in ((0, 8), (8, 4))],
        "eighth_plus_quarter": [(60 + b % 3, 12 * b + off, ln, 1) for b in range(2 * bpb) for off, ln in ((0, 4), (4, 8))],
        "dotted_quarters": [(60 + b % 5, 12 * b, 12, 1) for b in range(2 * bpb)],
        "dotted_half_over_two_beats": [(60, 0, 24, 1), (62, 24, 12, 1)] + ([(64, 36, 24, 1)] if bpb >= 3 else []),
        "whole_bars": [(60, 0, bar, 1), (62, bar, bar, 1)],
        "tie_across_barline": [(60, bar - 12, 24, 1), (48, bar - 4, 16, 2), (52, bar - 24, 36, 2)],
        "sixteenths": [(60 + i % 7, 2 * i, 2, 1) for i in range(2 * bar // 2)],
        "dotted_eighth_sixteenth": [(60, 12 * b, 6, 1) if k == 0 else (62, 12 * b + 6, 2, 1) if k == 1 else (64, 12 * b + 8, 4, 1)
                                    for b in range(2 * bpb) for k in range(3)],
        "rests_at_each_position": [(60, 2, 2, 1), (62, 12 + 6, 4, 1), (64, 24 + 10, 2, 1), (65, 36 + 4, 8, 1) if bpb >= 4 else (65, 3 * 12 // bpb + 4, 4, 1),
                                   (50, 6, 2, 2), (52, 12 + 8, 4, 2)],
        "chords": [(p, 12 * b, 12, 1) for b in range(2 * bpb) for p in (60, 64, 67)] + [(p, 12 * b + 6, 6, 2) for b in range(bpb) for p in (40, 47)],
        "two_voices_one_staff": ([(72 + b % 3, 12 * b, 12, 1, 1) for b in range(2 * bpb)]
                                 + [(60 + k % 3, 4 * k, 4, 1, 2) for k in range(2 * bar // 4)]),
        "syncopation_and_long_offbeat": [(60, 2, 8, 1), (62, 12 + 6, 30, 1), (64, 4 + 2 * bar, 20, 1)],
    }
    return c


def ids(bpb):
    return sorted(cases(bpb))


@pytest.mark.parametrize("ts", TS, ids=IDS)
@pytest.mark.parametrize("name", ids(2))
def test_writer_checker_round_trip(tmp_path, ts, name):
    notes = cases(ts[0] // 3)[name]
    doc = make_doc(notes, time_signature=ts, n_beats=2 * (ts[0] // 3) + 8)
    validate_score(doc)
    write_and_check(doc, tmp_path)


@pytest.mark.parametrize("ts", TS, ids=IDS)
@pytest.mark.parametrize("fd", [0, 1])
def test_pickup_beats_in_compound_meters(tmp_path, ts, fd):
    doc = make_doc(cases(ts[0] // 3)["eighth_runs"], time_signature=ts, first_downbeat=fd, n_beats=12)
    write_and_check(doc, tmp_path)


@pytest.mark.parametrize("ts", TS, ids=IDS)
def test_random_compound_pieces_pass_the_checker(tmp_path, ts):
    for seed in range(20):
        doc = random_compound_doc(seed + 100 * ts[0], n_beats=10, time_signature=ts, first_downbeat=seed % (ts[0] // 3))
        validate_score(doc)
        p = tmp_path / f"r{seed}.musicxml"
        write_musicxml(doc, p)
        assert check_musicxml(p, doc) == [], f"{ts} seed {seed}"


@pytest.mark.skipif(not HAVE_MSCORE, reason="mscore not installed")
@pytest.mark.parametrize("ts", TS, ids=IDS)
def test_random_compound_pieces_load_in_musescore(tmp_path, ts):
    for seed in range(20):
        doc = random_compound_doc(seed + 7 * ts[0], n_beats=10, time_signature=ts, first_downbeat=seed % (ts[0] // 3))
        p = tmp_path / f"m{seed}.musicxml"
        write_musicxml(doc, p)
        assert check_musicxml(p, doc, musescore=True) == [], f"{ts} seed {seed}"


def test_a_twenty_piece_compound_batch_has_all_three_meters():
    # 20 random compound pieces as the simple-meter random test does: both staves, chords and ties are present
    n_chords = n_ties = 0
    for seed in range(20):
        ts = TS[seed % 3]
        doc = random_compound_doc(seed, n_beats=10, time_signature=ts)
        validate_score(doc)
        n_chords += len(doc["notes"]) - len({(n["staff"], n["onset_tick"]) for n in doc["notes"]})
        n_ties += sum(1 for n in doc["notes"] if (n["onset_tick"] % (12 * (ts[0] // 3))) + n["dur_tick"] > 12 * (ts[0] // 3))
    assert n_chords > 0 and n_ties > 0


# ---- how the writer notates ----

def staff1_notes(path):
    """[(type, dots, tie types, <duration> text)] of the pitched notes of the first staff in file order."""
    root = ET.parse(path).getroot()
    out = []
    for n in root.find("part").iter("note"):
        if n.find("pitch") is None or n.findtext("staff") not in (None, "1"):
            continue
        out.append((n.findtext("type"), len(n.findall("dot")), [t.get("type") for t in n.findall("tie")]))
    return out


def one_note(ts, onset, dur, tmp_path):
    doc = make_doc([(60, onset, dur, 1)], time_signature=ts, n_beats=12)
    return staff1_notes(write_and_check(doc, tmp_path, musescore=False))


def test_whole_beats_are_written_as_one_dotted_value(tmp_path):
    assert one_note((6, 8), 0, 12, tmp_path) == [("quarter", 1, [])]
    assert one_note((6, 8), 0, 24, tmp_path) == [("half", 1, [])]
    assert one_note((12, 8), 0, 48, tmp_path) == [("whole", 1, [])]
    assert one_note((9, 8), 12, 24, tmp_path) == [("half", 1, [])]


def test_three_beats_are_a_dotted_half_tied_to_a_dotted_quarter(tmp_path):
    assert one_note((9, 8), 0, 36, tmp_path) == [("half", 1, ["start"]), ("quarter", 1, ["stop"])]


def test_a_span_is_cut_at_beat_boundaries_unless_it_covers_whole_beats(tmp_path):
    # tick 4 .. 24: quarter (4..12) + dotted quarter (12..24 is a whole beat) -- not written across the middle of a beat
    assert one_note((6, 8), 4, 20, tmp_path) == [("quarter", 0, ["start"]), ("quarter", 1, ["stop"])]
    # tick 0 .. 30: dotted half of two beats + dotted eighth
    assert one_note((12, 8), 0, 30, tmp_path) == [("half", 1, ["start"]), ("eighth", 1, ["stop"])]


def test_inside_a_beat_only_standard_aligned_values(tmp_path):
    assert one_note((6, 8), 0, 6, tmp_path) == [("eighth", 1, [])]          # dotted eighth from the start of the beat
    assert one_note((6, 8), 6, 6, tmp_path) == [("eighth", 0, ["start"]), ("16th", 0, ["stop"])]  # not from tick 6
    assert one_note((6, 8), 0, 8, tmp_path) == [("quarter", 0, [])]
    assert one_note((6, 8), 4, 8, tmp_path) == [("quarter", 0, [])]          # quarter from tick 4 as well
    assert one_note((6, 8), 2, 8, tmp_path)[0][0] != "quarter"               # but not from tick 2
    assert one_note((6, 8), 0, 2, tmp_path) == [("16th", 0, [])]
    assert one_note((6, 8), 0, 4, tmp_path) == [("eighth", 0, [])]


def test_a_note_tied_across_the_barline_is_cut_at_it(tmp_path):
    assert one_note((6, 8), 12, 24, tmp_path) == [("quarter", 1, ["start"]), ("quarter", 1, ["stop"])]


@pytest.mark.parametrize("a,b", [(s, e) for s in range(0, 48, 2) for e in range(s + 2, 50, 2)])
def test_decompose_compound_rules(a, b):
    pieces = _decompose_compound(a, b)
    assert pieces[0][0] == a and pieces[-1][1] == b
    assert all(x[1] == y[0] for x, y in zip(pieces, pieces[1:]))
    for s, e in pieces:
        r, ln = s % 12, e - s
        if ln >= 12:  # whole beats: starts on a beat, 1, 2 or 4 beats
            assert r == 0 and ln in (12, 24, 48)
        else:  # inside one beat
            assert s // 12 == (e - 1) // 12 and ln in (2, 4, 6, 8)
            assert ln != 6 or r == 0
            assert ln != 8 or r in (0, 4)


def test_rests_follow_the_same_rules(tmp_path):
    # staff 2 is silent: a whole-bar rest per measure; staff 1 note leaves rests at 0..2, 4..12 and after tick 24 ...
    for ts, bar_value in (((6, 8), ("half", 1)), ((9, 8), ("half", 1)), ((12, 8), ("whole", 1))):
        doc = make_doc([(60, 2, 2, 1)], time_signature=ts, n_beats=14)
        p = write_and_check(doc, tmp_path, musescore=False)
        root = ET.parse(p).getroot()
        rests = [(n.findtext("type"), len(n.findall("dot"))) for n in root.find("part").iter("note")
                 if n.find("rest") is not None and n.findtext("staff") in (None, "1")]
        assert ("16th", 0) in rests and ("eighth", 1) not in rests
        assert all(t in ("whole", "half", "quarter", "eighth", "16th") and d <= 1 for t, d in rests if t is not None)
        # the rest at 4..12 is a quarter from tick 4 (aligned); the remaining rest of the bar is whole beats
        assert ("quarter", 0) in rests


def test_no_tuplets_are_written_in_compound_meters(tmp_path):
    for ts in TS:
        doc = make_doc([(60, 4, 4, 1), (62, 8, 4, 1), (64, 16, 8, 1)], time_signature=ts, n_beats=12)
        p = write_and_check(doc, tmp_path, musescore=False)
        assert not list(ET.parse(p).getroot().iter("time-modification"))


def test_tempo_mark_is_per_dotted_quarter_in_compound_meters(tmp_path):
    p = write_and_check(make_doc([(60, 0, 12, 1)], time_signature=(6, 8), n_beats=6), tmp_path, musescore=False)
    root = ET.parse(p).getroot()
    assert root.find(".//metronome/beat-unit").text == "quarter" and root.find(".//metronome/beat-unit-dot") is not None
    assert root.find(".//time/beats").text == "6" and root.find(".//time/beat-type").text == "8"


# ---- beams ----

def beam_groups(path):
    """For every measure / voice of the file the runs of notes joined by a level-1 beam: lists of quarter offsets."""
    from music21 import converter, stream

    sc = converter.parse(str(path))
    groups = []
    for part in sc.parts:
        for meas in part.getElementsByClass(stream.Measure):
            conts = list(meas.voices) or [meas]
            for c in conts:
                run = None
                for el in sorted(c.notes, key=lambda e: e.offset):
                    types = [b.type for b in el.beams.beamsList if b.number == 1]
                    if "start" in types:
                        run = [float(el.offset)]
                    elif run is not None:
                        run.append(float(el.offset))
                    if "stop" in types and run is not None:
                        groups.append(run)
                        run = None
                assert run is None, f"beam never closed in measure {meas.number}"
    return groups


@pytest.mark.parametrize("ts", TS, ids=IDS)
def test_beams_stay_inside_one_beat(tmp_path, ts):
    n_beamed = 0
    for seed in range(20):
        doc = random_compound_doc(seed + 31, n_beats=10, time_signature=ts, first_downbeat=seed % (ts[0] // 3))
        p = tmp_path / f"b{seed}.musicxml"
        write_musicxml(doc, p)
        for run in beam_groups(p):
            n_beamed += 1
            beats = {int(Fraction(o).limit_denominator(100) // Fraction(3, 2)) for o in run}
            assert len(beats) == 1, f"{ts} seed {seed}: beam over offsets {run} crosses a beat"
    assert n_beamed > 20  # the test does look at beams


def test_three_eighths_are_beamed_together_in_6_8(tmp_path):
    doc = make_doc([(60, 0, 4, 1), (62, 4, 4, 1), (64, 8, 4, 1), (65, 12, 4, 1), (67, 16, 4, 1), (69, 20, 4, 1)],
                   time_signature=(6, 8), n_beats=6)
    p = write_and_check(doc, tmp_path, musescore=False)
    assert beam_groups(p) == [[0.0, 0.5, 1.0], [1.5, 2.0, 2.5]]


# ---- MIDI ----

def test_midi_ticks_are_relative_to_the_beat(tmp_path):
    import pretty_midi

    doc = make_doc([(60, 0, 12, 1), (62, 12, 4, 1), (64, 16, 2, 1)], time_signature=(6, 8), n_beats=6)  # beats 0.5 s
    write_midi(doc, tmp_path / "c.mid")
    notes = sorted(pretty_midi.PrettyMIDI(str(tmp_path / "c.mid")).instruments[0].notes, key=lambda n: n.start)
    assert [round(n.start, 2) for n in notes] == [0.0, 0.5, round(0.5 + 4 * 0.5 / 12, 2)]
    assert round(notes[0].end, 2) == 0.5


# ---- checker: one failing case for every compound-specific check ----

@pytest.fixture
def base(tmp_path):
    doc = make_doc([(60, 0, 12, 1), (62, 12, 12, 1), (48, 0, 24, 2)], time_signature=(6, 8), n_beats=6)
    return doc, write_and_check(doc, tmp_path, musescore=False)


def mutate_xml(p, fn):
    tree = ET.parse(p)
    fn(tree.getroot())
    out = p.with_name("broken.musicxml")
    tree.write(out, encoding="utf-8", xml_declaration=True)
    return out


def rewrite_with_music21(p, fn):
    from music21 import converter

    sc = converter.parse(str(p))
    fn(sc)
    out = p.with_name("broken21.musicxml")
    sc.write("musicxml", fp=str(out))
    return out


def test_detects_a_wrong_time_signature_in_the_file(base, tmp_path):
    doc, p = base
    other = dict(doc, time_signature=[12, 8])
    probs = check_musicxml(p, other)
    assert any("time signature" in s and "12/8" in s for s in probs), probs
    probs = check_musicxml(p, dict(doc, time_signature=[3, 4]))
    assert any("time signature" in s for s in probs), probs


def test_detects_a_wrong_bar_length(base):
    doc, p = base

    def f(root):  # the first note of staff 1 becomes one eighth longer than its bar position allows
        n = [n for n in root.iter("note") if n.find("pitch") is not None][0]
        d = n.find("duration")
        d.text = str(int(d.text) * 3 // 2)
        n.remove(n.find("type"))
        n.remove(n.find("dot")) if n.find("dot") is not None else None
    probs = check_musicxml(mutate_xml(p, f), doc)
    assert any("durations sum" in s or "overlaps" in s for s in probs), probs


def test_detects_a_missing_note(base):
    doc, p = base

    def f(root):
        m = root.find("part").find("measure")
        m.remove([n for n in m.findall("note") if n.find("pitch") is not None][0])
    probs = check_musicxml(mutate_xml(p, f), doc)
    assert any("missing in file" in s for s in probs), probs


def test_detects_a_wrong_pitch(base):
    doc, p = base

    def f(root):
        n = [n for n in root.iter("note") if n.find("pitch") is not None][0]
        n.find("pitch/step").text = "D" if n.find("pitch/step").text != "D" else "E"
    probs = check_musicxml(mutate_xml(p, f), doc)
    assert any("missing in file" in s for s in probs) and any("unexpected in file" in s for s in probs), probs


def test_detects_a_wrong_written_duration(tmp_path):
    # the document says: a dotted quarter at 0; the file holds an eighth + rest instead (bars still sum up)
    doc = make_doc([(60, 0, 12, 1), (62, 12, 12, 1)], time_signature=(6, 8), n_beats=6)
    p = write_and_check(doc, tmp_path, musescore=False)
    other = make_doc([(60, 0, 4, 1), (62, 12, 12, 1)], time_signature=(6, 8), n_beats=6)
    probs = check_musicxml(p, other)
    assert any("wrong duration" in s for s in probs), probs


def test_detects_a_tuplet_in_a_compound_score(base, tmp_path):
    doc, p = base
    from music21 import duration, note

    def f(sc):
        m = sc.parts[0].getElementsByClass("Measure")[0]
        for el in list(m.notesAndRests):
            m.remove(el)
        for i in range(3):
            d = duration.Duration(0.5)
            d.appendTuplet(duration.Tuplet(3, 2))
            m.insert(i * float(d.quarterLength), note.Note(60, duration=d))
        m.insert(1.0, note.Rest(quarterLength=2.0))
    probs = check_musicxml(rewrite_with_music21(p, f), doc)
    assert any("tuplet" in s and "compound meter" in s for s in probs), probs


def test_detects_a_double_dotted_note_in_a_compound_score(base):
    doc, p = base
    from music21 import note

    def f(sc):
        m = sc.parts[0].getElementsByClass("Measure")[0]
        for el in list(m.notesAndRests):
            m.remove(el)
        m.insert(0, note.Note(60, quarterLength=1.75))
        m.insert(1.75, note.Rest(quarterLength=1.25))
    probs = check_musicxml(rewrite_with_music21(p, f), doc)
    assert any("dots" in s for s in probs), probs


def test_detects_a_non_standard_duration_type_in_a_compound_score(base):
    doc, p = base

    def f(root):  # first note 1.25 quarters long (a dotted quarter is 1.5), without <type> and <dot>: music21 calls it complex
        n = [n for n in root.iter("note") if n.find("pitch") is not None][0]
        d = n.find("duration")
        d.text = str(int(d.text) * 5 // 6)
        n.remove(n.find("type"))
        for dot in n.findall("dot"):
            n.remove(dot)
    probs = check_musicxml(mutate_xml(p, f), doc)
    assert any("non-standard duration" in s for s in probs), probs


def test_detects_a_position_off_the_eighth_quarter_grid(base):
    doc, p = base
    from music21 import note

    def f(sc):
        m = sc.parts[0].getElementsByClass("Measure")[0]
        for el in list(m.notesAndRests):
            m.remove(el)
        m.insert(0, note.Note(60, quarterLength=0.3))
        m.insert(0.3, note.Rest(quarterLength=2.7))
    probs = check_musicxml(rewrite_with_music21(p, f), doc)
    assert any("not a whole number of ticks" in s for s in probs), probs


def test_a_quarter_note_position_is_8_ticks_not_12(tmp_path):
    # in a compound score one quarter = 8 ticks: the document "dotted quarter + dotted quarter" must not pass for a file
    # written as quarter + quarter + eighth rest (every bar still sums to 3 quarters)
    doc = make_doc([(60, 0, 12, 1), (62, 12, 12, 1)], time_signature=(6, 8), n_beats=6)
    p = write_and_check(doc, tmp_path, musescore=False)
    swapped = make_doc([(60, 0, 8, 1), (62, 12, 12, 1)], time_signature=(6, 8), n_beats=6)
    assert check_musicxml(p, swapped) != []


def test_musescore_rule_applies_to_compound_files(base, monkeypatch):
    from mt.score import check as chk

    doc, p = base
    monkeypatch.setattr(chk, "check_musescore_loads", lambda path, **kw: (kw["_detail"].append(40), False)[1])
    assert check_musicxml(p, doc) == []
    assert check_musicxml(p, doc, musescore=True) == ["MuseScore cannot load the file (exit 40)"]


@pytest.mark.skipif(not HAVE_MSCORE, reason="mscore not installed")
@pytest.mark.parametrize("ts", TS, ids=IDS)
def test_two_voices_load_in_musescore(tmp_path, ts):
    doc = make_doc(cases(ts[0] // 3)["two_voices_one_staff"], time_signature=ts, n_beats=ts[0] // 3 * 2 + 4)
    p = tmp_path / "v.musicxml"
    write_musicxml(doc, p)
    assert check_musicxml(p, doc, musescore=True) == []
    # voice 2 is really in the file
    assert len({n.findtext("voice") for n in ET.parse(p).getroot().iter("note") if n.findtext("staff") == "1"}) == 2


# ---- pipeline ----

SP = 0.5
T0 = 1.0


def truth_compound(bpb, n_bars=8):
    """n_bars bars of a compound meter: eighth runs, a dotted quarter, quarter + eighth, sixteenths."""
    notes = []
    for bar in range(n_bars):
        b0 = bar * 12 * bpb
        for k in range(bpb):
            beat = b0 + 12 * k
            kind = (bar + k) % 4
            p = 60 + (3 * k + bar) % 9
            if kind == 0:
                notes += [(p, beat, 4, 1), (p + 2, beat + 4, 4, 1), (p + 4, beat + 8, 4, 1)]
            elif kind == 1:
                notes += [(p, beat, 12, 1)]
            elif kind == 2:
                notes += [(p, beat, 8, 1), (p + 2, beat + 8, 4, 1)]
            else:
                notes += [(p, beat + 2 * i, 2, 1) for i in range(6)]
        notes.append((36 + bar % 5, b0, 12 * bpb, 2))
    return make_doc(notes, time_signature=(3 * bpb, 8), n_beats=n_bars * bpb + 1)


def render(truth, jitter=0.01):
    import random

    rng = random.Random(5)
    out = []
    for n in truth["notes"]:
        on = T0 + n["onset_tick"] / 12 * SP + rng.uniform(-jitter, jitter)
        off = max(on + 0.02, T0 + (n["onset_tick"] + n["dur_tick"]) / 12 * SP * 0.95)
        out.append({"pitch": n["pitch"], "onset": on, "offset": off, "velocity": 80})
    return out


@pytest.mark.parametrize("bpb", [2, 3, 4])
def test_make_score_compound_on_a_synthetic_piece(tmp_path, bpb):
    truth = truth_compound(bpb)
    notes = render(truth)
    n_beats = 8 * bpb + 2
    beats = [T0 - SP + i * SP for i in range(n_beats)]  # one lead-in beat
    beat_info = {"beats": beats, "downbeats": beats[1::bpb], "name": "true"}
    doc = make_score(notes, beat_info, compound=True)
    validate_score(doc)
    assert doc["time_signature"] == [3 * bpb, 8] and doc["first_downbeat"] == 1
    assert doc["source"]["method"].endswith(";compound")
    got = {(n["pitch"], n["onset_tick"], n["staff"]) for n in doc["notes"]}
    want = {(n["pitch"], n["onset_tick"] + 12, n["staff"]) for n in truth["notes"]}
    assert got == want
    save_score(doc, tmp_path / "s.json")
    p = tmp_path / "s.musicxml"
    write_musicxml(doc, p)
    assert check_musicxml(p, doc, musescore=HAVE_MSCORE) == []


def test_make_score_compound_off_is_unchanged_and_the_default_is_auto():
    from mt.score.pipeline import DEFAULT_COMPOUND, DEFAULT_COMPOUND_THRESHOLD

    truth = truth_compound(2)
    notes = render(truth)
    beats = [T0 - SP + i * SP for i in range(8 * 2 + 2)]
    info = {"beats": beats, "downbeats": beats[1::2], "name": "true"}
    plain = make_score(notes, info, compound=False)
    assert plain["time_signature"] == [2, 4] and ";compound" not in plain["source"]["method"]
    assert (DEFAULT_COMPOUND, DEFAULT_COMPOUND_THRESHOLD) == ("auto", 0.6)  # stage 7c choice (results/meter_choice.json)
    assert make_score(notes, info) == make_score(notes, info, compound="auto", compound_threshold=0.6)


def test_make_score_compound_on_midi_beats_validates():
    notes = render(truth_compound(2))
    doc = make_score(notes, compound=True)
    validate_score(doc)
    assert doc["time_signature"][1] == 8 and all(n["onset_tick"] % 12 in COMPOUND_GRID for n in doc["notes"])


def test_cli_rejects_compound_with_the_fixed_baseline(tmp_path):
    import argparse

    from mt import cli

    args = argparse.Namespace(input_wav="x.wav", backend="naive", bpm=120.0, output=str(tmp_path), hand_split=60, beats="fixed",
                              compound="on", compound_threshold=0.6)
    with pytest.raises(SystemExit, match="--compound"):
        cli.transcribe(args)


def test_cli_has_a_compound_flag_defaulting_to_off(monkeypatch):
    import sys

    from mt import cli

    seen = {}
    monkeypatch.setattr(cli, "transcribe", lambda a: seen.update(compound=a.compound))
    monkeypatch.setattr(sys, "argv", ["mt", "transcribe", "x.wav", "-o", "out"])
    cli.main()
    assert seen == {"compound": None}  # None = the default of make_score (resolved in transcribe)
    monkeypatch.setattr(sys, "argv", ["mt", "transcribe", "x.wav", "-o", "out", "--beats", "midi", "--compound"])
    cli.main()
    assert seen == {"compound": "on"}
    monkeypatch.setattr(sys, "argv", ["mt", "transcribe", "x.wav", "-o", "out", "--compound", "auto"])
    cli.main()
    assert seen == {"compound": "auto"}


# ---- metrics ----

def compound_reference(n_bars=4):
    beats = [0.5 * i for i in range(2 * n_bars + 2)]
    return {"beats": beats, "downbeats": beats[::2], "time_signature": [6, 8], "beats_per_bar": 2, "key_fifths": 0}


def compound_inputs(n_bars=4):
    """One note on every sixteenth of every bar of a 6/8 piece: score_beat counts dotted quarters."""
    ins = []
    for beat in range(2 * n_bars):
        for k in range(6):
            sb = beat + k / 6
            ins.append({"hand": 1 if k % 2 == 0 else 2, "score_beat": sb, "onset": 0.5 * sb, "pitch": 60 + k})
    ins.sort(key=lambda d: (d["onset"], d["pitch"]))
    return ins


def compound_doc(ins, ts=(6, 8), shift_beats=0, wrong_tick=None):
    notes = []
    for s, n in enumerate(ins):
        tick = round(n["score_beat"] * 12) + 12 * shift_beats
        if wrong_tick is not None and s % 6 == 0:
            tick = tick - tick % 12 + wrong_tick
        notes.append((n["pitch"], tick, 2, n["hand"], s))
    notes.sort(key=lambda t: (t[1], t[0]))
    doc = make_doc([(p, o, d, st) for p, o, d, st, _ in notes], time_signature=ts, n_beats=2 * 4 + 4)
    for dn, t in zip(doc["notes"], notes):
        dn["src"] = t[4]
    return doc


def test_compound_view_against_a_compound_reference():
    ref, ins = compound_reference(), compound_inputs()
    view = view_from_score(compound_doc(ins))
    assert view["downbeats"] == view["beats"][0::2]  # beats per bar, not the numerator
    r = evaluate_view(view, ref, ins)
    assert r["beat_f1"] == 1.0 and r["downbeat_f1"] == 1.0
    assert r["ts_exact"] and r["ts_equiv"]
    assert r["offgrid_n"] == 0 and r["pos_n"] == len(ins)  # ticks 2 and 10 are on the grid of a compound reference
    assert r["subbeat_acc"] == 1.0 and r["barpos_acc"] == 1.0


def test_compound_bar_position_uses_dotted_quarter_beats():
    ref, ins = compound_reference(), compound_inputs()
    r = evaluate_view(view_from_score(compound_doc(ins, shift_beats=1)), ref, ins)  # one beat later: the other half of the bar
    assert r["subbeat_acc"] == 1.0 and r["barpos_acc"] == 0.0
    r2 = evaluate_view(view_from_score(compound_doc(ins, wrong_tick=4)), ref, ins)
    n_wrong = len([s for s in range(len(ins)) if s % 6 == 0 and round(ins[s]["score_beat"] * 12) % 12 != 4])
    assert r2["pos_n"] == len(ins) and abs(r2["subbeat_acc"] - (1 - n_wrong / len(ins))) < 1e-12


def test_scope_x4_keeps_the_legacy_grid_for_a_compound_reference():
    ref, ins = compound_reference(), compound_inputs()
    view = view_from_score(compound_doc(ins))
    new, old = evaluate_view(view, ref, ins, scope="all"), evaluate_view(view, ref, ins, scope="x4")
    # legacy grid 0, 3, 4, 6, 8, 9: of the six steps 0, 2, 4, 6, 8, 10 only 0, 4, 6, 8 are on it
    assert old["pos_n"] == len(ins) * 4 // 6 and old["offgrid_n"] == len(ins) * 2 // 6
    assert new["pos_n"] == len(ins)
    with pytest.raises(ValueError):
        evaluate_view(view, ref, ins, scope="x5")


def test_ts_equiv_cases():
    ins = compound_inputs()
    base = compound_doc(ins)

    def equiv(view_ts, ref_ts, bpb):
        doc = dict(base, time_signature=list(view_ts), first_downbeat=0)
        if view_ts[1] == 4:
            doc["notes"] = []  # 2/4, 3/4 documents are irrelevant for this key: only the time signature counts
        ref = dict(compound_reference(), time_signature=list(ref_ts), beats_per_bar=bpb)
        return evaluate_view(view_from_score(doc), ref, ins)

    r = equiv((6, 8), (6, 8), 2)
    assert r["ts_exact"] and r["ts_equiv"]
    r = equiv((9, 8), (6, 8), 2)
    assert not r["ts_exact"] and not r["ts_equiv"]          # 3 beats per bar vs 2
    r = equiv((2, 4), (6, 8), 2)
    assert not r["ts_exact"] and not r["ts_equiv"]          # same beats per bar, different kind
    r = equiv((3, 4), (3, 8), 3)                            # 3/8 is simple with 3 beats per bar
    assert not r["ts_exact"] and r["ts_equiv"]
    r = equiv((6, 8), (3, 8), 3)
    assert not r["ts_equiv"]
    r = equiv((3, 4), (3, 4), 3)
    assert r["ts_exact"] and r["ts_equiv"]
    r = equiv((2, 4), (3, 4), 3)
    assert not r["ts_equiv"]


def test_a_simple_reference_still_gives_todays_numbers():
    from tests.test_score_metrics import REF, _doc_from, _inputs

    ins = _inputs()
    doc = _doc_from(ins)
    a = evaluate_view(view_from_score(doc), REF, ins)
    b = evaluate_view(view_from_score(doc), REF, ins, scope="x4")
    assert a == b
    assert a["subbeat_acc"] == 1.0 and a["barpos_acc"] == 1.0 and a["ts_equiv"] and a["ts_exact"]


# ---- readability ----

def test_readability_note_values_use_the_references_beat_unit():
    from mt.score.readability import beats_per_quarter, evaluate_readability, in_scope, note_values

    assert beats_per_quarter([4, 4]) == 1 and beats_per_quarter([3, 8]) == 2 and beats_per_quarter([6, 8]) == 2 / 3
    ref = compound_reference()
    ins = compound_inputs()
    # dotted quarter (1.5 quarters) = 12 ticks, eighth (0.5) = 4 ticks, sixteenth (0.25) = 2 ticks
    doc = make_doc([(60, 0, 12, 1), (62, 12, 4, 1), (64, 16, 2, 1)], time_signature=(6, 8), n_beats=6)
    labels = [{"score_dur_q": 1.5}, {"score_dur_q": 0.5}, {"score_dur_q": 0.25}]
    nv = note_values(doc, labels, beats_per_quarter([6, 8]))
    assert nv["dur_n"] == 3 and nv["notevalue_acc"] == 1.0 and nv["dur_excluded_n"] == 0
    assert note_values(doc, labels)["notevalue_acc"] != 1.0  # with the x/4 unit (12 ticks per quarter) they do not match
    # 3/8: an eighth beat; a quarter = 2 beats = 24 ticks
    doc38 = make_doc([(60, 0, 24, 1), (62, 24, 12, 1)], time_signature=(3, 4), n_beats=6)
    assert note_values(doc38, [{"score_dur_q": 1.0}, {"score_dur_q": 0.5}], 2)["notevalue_acc"] == 1.0
    # scope handling
    assert not in_scope(ref, "x4") and in_scope(ref, "all") and in_scope({"time_signature": [3, 4]}, "x4")
    inputs = [{**i} for i in ins[:3]]
    assert evaluate_readability(doc, ref, inputs, labels) == {"in_scope": False}
    res = evaluate_readability(doc, ref, inputs, labels, scope="all")
    assert res["in_scope"] and res["triplet_f1"] is None and res["triplet_est_n"] is None and res["notevalue_acc"] == 1.0


def test_readability_triplets_exist_for_a_simple_x8_reference():
    from mt.score.readability import evaluate_readability

    ref = {"beats": [0.5 * i for i in range(8)], "downbeats": [0.0], "time_signature": [3, 8], "beats_per_bar": 3, "key_fifths": 0}
    ins = [{"hand": 1, "score_beat": 0.0, "onset": 0.0, "pitch": 60}, {"hand": 1, "score_beat": 1 / 3, "onset": 1 / 6, "pitch": 62},
           {"hand": 1, "score_beat": 2 / 3, "onset": 1 / 3, "pitch": 64}]
    doc = make_doc([(60, 0, 4, 1), (62, 4, 4, 1), (64, 8, 4, 1)], time_signature=(3, 4), n_beats=8)
    res = evaluate_readability(doc, ref, ins, [{"score_dur_q": 1 / 6}] * 3, scope="all")
    assert res["triplet_ref_n"] == 1 and res["triplet_f1"] == 1.0
